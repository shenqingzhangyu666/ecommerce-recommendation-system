from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from apps.products.models import Product
from .utils import Cart


@login_required
def cart_view(request):
    """购物车页面"""
    cart = Cart(request.user.id)
    cart_items = cart.get_all()
    
    products = []
    total_amount = 0
    
    for product_id, quantity in cart_items.items():
        try:
            product = Product.objects.get(pk=product_id)
            subtotal = product.price * quantity
            total_amount += subtotal
            products.append({
                'product': product,
                'quantity': quantity,
                'subtotal': subtotal,
            })
        except Product.DoesNotExist:
            cart.remove(product_id)
    
    context = {
        'products': products,
        'total_amount': total_amount,
    }
    return render(request, 'cart/view.html', context)


@login_required
def add_to_cart(request, product_id):
    """添加到购物车"""
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        cart = Cart(request.user.id)
        cart.add(product_id, quantity)
        messages.success(request, '已添加到购物车')
        return redirect('cart:view')
    return redirect('products:product_detail', pk=product_id)


@login_required
def update_cart(request, product_id):
    """更新购物车商品数量"""
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        cart = Cart(request.user.id)
        cart.update(product_id, quantity)
        messages.success(request, '购物车已更新')
    return redirect('cart:view')


@login_required
def remove_from_cart(request, product_id):
    """从购物车移除商品"""
    cart = Cart(request.user.id)
    cart.remove(product_id)
    messages.success(request, '已从购物车移除')
    return redirect('cart:view')




