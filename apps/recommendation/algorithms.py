import json
from django.conf import settings
from apps.products.models import Product
from django.db import models
from apps.recommendation.models import UserBehaviorLog
from apps.common.utils import get_redis_client

# 尝试导入GRU4Rec预测器
try:
    from ml_models.gru4rec.predict import get_predictor
    GRU_PREDICTOR_AVAILABLE = True
except ImportError:
    GRU_PREDICTOR_AVAILABLE = False
    get_predictor = None


class RecommendationService:
    """推荐服务类"""
    
    def __init__(self):
        self.config = settings.RECOMMENDATION_CONFIG
        self.redis_client = get_redis_client()
        self.gru_predictor = None
        
        # 尝试加载GRU4Rec预测器
        if GRU_PREDICTOR_AVAILABLE and get_predictor:
            try:
                self.gru_predictor = get_predictor()
            except Exception as e:
                print(f"GRU4Rec模型加载失败: {e}")
    
    def get_recommendations(self, user_id, top_k=None):
        """
        获取推荐商品
        
        推荐逻辑：
        1. 优先从 Redis 缓存读取推荐结果
        2. 如果缓存不存在，调用 GRU4Rec 模型生成推荐
        3. 如果模型不可用，使用备选推荐策略（协同过滤 + 热门商品）
        4. 将推荐结果写入 Redis 缓存（TTL 60秒）
        """
        top_k = top_k or self.config['TOP_K']
        cache_key = f"rec_result:{user_id}"
        
        # 1. 检查 Redis 缓存
        # Key: rec_result:{user_id} -> JSON 序列化的商品ID列表
        if self.redis_client:
            cached_result = self.redis_client.get(cache_key)
            if cached_result:
                try:
                    product_ids = json.loads(cached_result)
                    # 批量查询商品对象
                    products = Product.objects.filter(id__in=product_ids)
                    product_dict = {p.id: p for p in products}
                    # 返回缓存的推荐结果（保持原有顺序）
                    return [(product_dict[pid], 1.0) for pid in product_ids if pid in product_dict]
                except Exception as e:
                    print(f"读取推荐缓存失败: {e}")
        
        # 2. 缓存不存在，生成新的推荐结果
        recommendations = None

        # 2.1 优先从 Redis 用户行为序列生成简单推荐（不调用模型，快速返回）
        if self.redis_client:
            try:
                behavior_key = f"user_behavior_{user_id}"
                behavior_ids = self.redis_client.lrange(behavior_key, 0, -1)
                if behavior_ids:
                    # 去重且保留顺序，最多 top_k 个
                    unique_ids = []
                    seen = set()
                    for pid in behavior_ids:
                        try:
                            pid_int = int(pid)
                        except (TypeError, ValueError):
                            continue
                        if pid_int in seen:
                            continue
                        seen.add(pid_int)
                        unique_ids.append(pid_int)
                        if len(unique_ids) >= top_k:
                            break

                    if unique_ids:
                        products = Product.objects.filter(id__in=unique_ids)
                        product_dict = {p.id: p for p in products}
                        recommendations = [
                            (product_dict[pid], 1.0)
                            for pid in unique_ids
                            if pid in product_dict
                        ]
                        if recommendations:
                            # 写入缓存，TTL 60秒
                            if self.redis_client:
                                try:
                                    self.redis_client.setex(
                                        cache_key,
                                        60,
                                        json.dumps(unique_ids)
                                    )
                                except Exception as e:
                                    print(f"写入推荐缓存失败: {e}")
                            return recommendations
            except Exception as e:
                print(f"基于用户行为生成推荐失败: {e}")
        
        # 2.1 优先使用 GRU4Rec 模型预测
        if self.gru_predictor and self.gru_predictor.model is not None:
            recommendations = self._get_gru_recommendations(user_id, top_k)
        
        # 2.2 如果 GRU 模型不可用，使用备选推荐策略
        if not recommendations:
            recommendations = self._get_fallback_recommendations(user_id, top_k)
        
        # 3. 将推荐结果写入 Redis 缓存
        if recommendations and self.redis_client:
            try:
                # 提取商品ID列表
                product_ids = [pid for pid, _ in recommendations]
                # 写入缓存，TTL 60秒
                self.redis_client.setex(
                    cache_key,
                    60,  # TTL 60秒
                    json.dumps(product_ids)
                )
            except Exception as e:
                print(f"写入推荐缓存失败: {e}")
        
        return recommendations or []
    
    def _get_gru_recommendations(self, user_id, top_k):
        """使用GRU4Rec模型获取推荐"""
        try:
            predictions = self.gru_predictor.predict(user_id, top_k=top_k)
            if not predictions:
                return None
            
            # 批量查询 Product 对象
            product_ids = [pid for pid, _ in predictions]
            products = Product.objects.filter(id__in=product_ids)
            product_dict = {p.id: p for p in products}
            
            # 转换为(Product, score)格式
            recommendations = []
            for product_id, score in predictions:
                product = product_dict.get(product_id)
                if product:
                    recommendations.append((product, score))
            
            return recommendations[:top_k]
        except Exception as e:
            print(f"GRU4Rec预测失败: {e}")
            return None
    
    def _get_fallback_recommendations(self, user_id, top_k):
        """备选推荐策略（协同过滤 + 热门商品）"""
        recommendations = []
        
        # 策略1：基于物品的协同过滤
        user_behaviors = UserBehaviorLog.objects.filter(user_id=user_id).values_list('product_id', flat=True)
        if user_behaviors:
            # 找到浏览过相同商品的其他用户
            similar_users = UserBehaviorLog.objects.filter(
                product_id__in=user_behaviors
            ).exclude(user_id=user_id).values_list('user_id', flat=True).distinct()
            
            # 获取这些用户浏览的商品
            recommended_products = UserBehaviorLog.objects.filter(
                user_id__in=similar_users
            ).exclude(product_id__in=user_behaviors).values('product_id').annotate(
                count=models.Count('product_id')
            ).order_by('-count')[:top_k]
            
            # 批量查询 Product 对象
            product_ids = [item['product_id'] for item in recommended_products]
            products = Product.objects.filter(id__in=product_ids)
            product_dict = {p.id: p for p in products}
            
            for item in recommended_products:
                product = product_dict.get(item['product_id'])
                if product:
                    recommendations.append((product, 0.8))
        
        # 策略2：热门商品（如果推荐数量不足）
        if len(recommendations) < top_k:
            popular_products = Product.objects.order_by('-view_count', '-favorite_count')[:top_k - len(recommendations)]
            for product in popular_products:
                if product not in [p for p, _ in recommendations]:
                    recommendations.append((product, 0.5))
        
        return recommendations[:top_k]

