import json
from django.conf import settings
from apps.common.utils import get_redis_client


class Cart:
    """购物车工具类（基于Redis）"""
    
    def __init__(self, user_id):
        self.user_id = user_id
        self.redis_client = get_redis_client()
        self.cart_key = f'cart:{user_id}'
    
    def add(self, product_id, quantity=1):
        """添加商品到购物车"""
        if not self.redis_client:
            return True
        current_quantity = self.redis_client.hget(self.cart_key, str(product_id))
        if current_quantity:
            quantity = int(current_quantity) + quantity
        self.redis_client.hset(self.cart_key, str(product_id), quantity)
        self.redis_client.expire(self.cart_key, 30 * 24 * 3600)  # 30天过期
        return True
    
    def remove(self, product_id):
        """从购物车移除商品"""
        if not self.redis_client:
            return True
        self.redis_client.hdel(self.cart_key, str(product_id))
        return True
    
    def update(self, product_id, quantity):
        """更新购物车商品数量"""
        if not self.redis_client:
            return True
        if quantity <= 0:
            return self.remove(product_id)
        self.redis_client.hset(self.cart_key, str(product_id), quantity)
        self.redis_client.expire(self.cart_key, 30 * 24 * 3600)
        return True
    
    def clear(self):
        """清空购物车"""
        if not self.redis_client:
            return True
        self.redis_client.delete(self.cart_key)
        return True
    
    def get_all(self):
        """获取购物车所有商品"""
        if not self.redis_client:
            return {}
        items = self.redis_client.hgetall(self.cart_key)
        return {int(k): int(v) for k, v in items.items()}
    
    def get_item_count(self):
        """获取购物车商品总数"""
        if not self.redis_client:
            return 0
        return self.redis_client.hlen(self.cart_key)
    
    def get_total_quantity(self):
        """获取购物车商品总数量"""
        items = self.get_all()
        return sum(items.values())




