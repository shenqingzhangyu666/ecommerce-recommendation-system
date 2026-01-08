"""
GRU4Rec模型预测模块
"""
import os
from django.conf import settings


class GRU4RecPredictor:
    """GRU4Rec模型预测器"""
    
    def __init__(self):
        self.model = None
        self.data_processor = None
        self._load_model()
    
    def _load_model(self):
        """加载模型和数据处理器"""
        try:
            model_path = settings.RECOMMENDATION_CONFIG['MODEL_PATH']
            processor_path = settings.RECOMMENDATION_CONFIG['DATA_PROCESSOR_PATH']
            
            if not os.path.exists(model_path) or not os.path.exists(processor_path):
                print("模型文件不存在，使用备选推荐策略")
                return
            
            # 尝试加载TensorFlow模型
            try:
                import tensorflow as tf
                self.model = tf.keras.models.load_model(model_path)
                
                # 加载数据处理器
                import pickle
                with open(processor_path, 'rb') as f:
                    self.data_processor = pickle.load(f)
                
                print("GRU4Rec模型加载成功")
            except ImportError:
                print("TensorFlow未安装，无法加载模型")
            except Exception as e:
                print(f"模型加载失败: {e}")
        except Exception as e:
            print(f"加载模型时出错: {e}")
    
    def predict(self, user_id, top_k=10):
        """预测推荐商品"""
        if self.model is None or self.data_processor is None:
            return None
        
        try:
            # 优先从Redis获取用户行为序列
            from apps.common.utils import get_redis_client
            redis_client = get_redis_client()
            sequence = None
            
            if redis_client:
                behavior_key = f'user_behavior_{user_id}'
                redis_sequence = redis_client.lrange(behavior_key, 0, -1)
                if redis_sequence:
                    # Redis返回的是字符串列表，转换为整数列表
                    sequence = [int(pid) for pid in redis_sequence]
            
            # 如果Redis中没有数据，从数据库获取
            if not sequence:
                from apps.recommendation.models import UserBehaviorLog
                behaviors = UserBehaviorLog.objects.filter(user_id=user_id).order_by('-created_at')[:50]
                
                if len(behaviors) < 5:  # 行为数据太少
                    return None
                
                # 准备输入数据（从旧到新）
                sequence = [b.product_id for b in reversed(behaviors)]
            
            if len(sequence) < 5:  # 行为数据太少
                return None
            
            # 准备输入数据
            processed_sequence = self.data_processor.prepare_sequence(sequence)
            
            # 模型预测
            predictions = self.model.predict(processed_sequence, verbose=0)
            
            # 获取Top-K推荐
            top_indices = predictions[0].argsort()[-top_k:][::-1]
            recommendations = []
            
            for idx in top_indices:
                product_id = self.data_processor.id_to_item.get(idx, None)
                if product_id:
                    score = float(predictions[0][idx])
                    recommendations.append((product_id, score))
            
            return recommendations
        except Exception as e:
            print(f"预测失败: {e}")
            return None


# 单例模式
_predictor_instance = None

def get_predictor():
    """获取预测器实例（单例）"""
    global _predictor_instance
    if _predictor_instance is None:
        _predictor_instance = GRU4RecPredictor()
    return _predictor_instance




