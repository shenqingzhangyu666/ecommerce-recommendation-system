from django.db import models
from django.conf import settings
from apps.products.models import Product


class UserBehaviorLog(models.Model):
    """用户行为日志"""
    BEHAVIOR_CHOICES = [
        ('view', '浏览'),
        ('favorite', '收藏'),
        ('purchase', '购买'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, 
                             related_name='behaviors', verbose_name='用户')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='behaviors', verbose_name='商品')
    behavior_type = models.CharField(max_length=20, choices=BEHAVIOR_CHOICES, verbose_name='行为类型')
    session_id = models.CharField(max_length=100, blank=True, verbose_name='会话ID')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'recommendation_userbehaviorlog'
        verbose_name = '用户行为日志'
        verbose_name_plural = '用户行为日志'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username if self.user else "匿名"} - {self.get_behavior_type_display()} - {self.product.name}'

