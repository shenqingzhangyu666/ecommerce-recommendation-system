from django.utils.deprecation import MiddlewareMixin
from apps.common.utils import record_user_behavior


class UserBehaviorMiddleware(MiddlewareMixin):
    """用户行为记录中间件"""
    
    def process_view(self, request, view_func, view_args, view_kwargs):
        """处理视图请求，记录用户浏览行为"""
        # 只记录商品详情页的浏览
        if request.path.startswith('/products/') and 'pk' in view_kwargs:
            product_id = view_kwargs.get('pk')
            user_id = request.user.id if request.user.is_authenticated else None
            session_id = request.session.session_key
            
            if product_id:
                record_user_behavior(
                    user_id=user_id,
                    product_id=product_id,
                    behavior_type='view',
                    session_id=session_id
                )
        
        return None




