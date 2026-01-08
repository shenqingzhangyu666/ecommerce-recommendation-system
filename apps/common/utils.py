import redis
import json
from django.utils import timezone
from django.conf import settings
from apps.recommendation.models import UserBehaviorLog


def get_redis_client():
    """获取Redis客户端"""
    try:
        client = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            db=settings.REDIS_DB,
            decode_responses=True
        )
        client.ping()  # 测试连接
        return client
    except Exception as e:
        print(f"Redis连接失败: {e}")
        return None


def record_user_behavior(user_id, product_id, behavior_type, session_id=None):
    """记录用户行为"""
    # 保存到数据库
    UserBehaviorLog.objects.create(
        user_id=user_id if user_id else None,
        product_id=product_id,
        behavior_type=behavior_type,
        session_id=session_id or '',
    )
    
    # 保存到Redis（用于GRU4Rec模型输入）
    # 格式：user_behavior_{user_id} -> [product_id1, product_id2, ...]
    redis_client = get_redis_client()
    if redis_client and user_id:
        behavior_key = f'user_behavior_{user_id}'
        # 使用 lpush 添加到列表头部（最新的在前面）
        redis_client.lpush(behavior_key, product_id)
        # 只保留最近50条行为（GRU4Rec序列长度）
        redis_client.ltrim(behavior_key, 0, 49)
        # 设置7天过期
        redis_client.expire(behavior_key, 7 * 24 * 3600)

