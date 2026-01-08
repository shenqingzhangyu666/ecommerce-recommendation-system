from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def login_required_message(view_func):
    """需要登录的装饰器，带提示消息"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, '请先登录')
            return redirect('users:login')
        return view_func(request, *args, **kwargs)
    return wrapper




