from apps.cart.utils import Cart


def cart_item_count(request):
    """购物车商品数量上下文处理器"""
    if request.user.is_authenticated:
        cart = Cart(request.user.id)
        return {'cart_item_count': cart.get_total_quantity()}
    return {'cart_item_count': 0}




