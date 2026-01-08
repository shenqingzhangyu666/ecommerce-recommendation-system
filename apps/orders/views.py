from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db import transaction
from apps.cart.utils import Cart
from .models import Order, OrderItem
from apps.products.models import Product
import uuid


@login_required
def create_order(request):
    """创建订单"""
    cart = Cart(request.user.id)
    cart_items = cart.get_all()
    
    if not cart_items:
        messages.warning(request, '购物车为空')
        return redirect('cart:view')
    
    if request.method == 'POST':
        address = request.POST.get('address', '')
        phone = request.POST.get('phone', '')
        
        if not address or not phone:
            messages.error(request, '请填写收货地址和联系电话')
            return render(request, 'orders/create.html', {'cart_items': cart_items})
        
        with transaction.atomic():
            # 创建订单
            order = Order.objects.create(
                user=request.user,
                order_no=f'ORD{timezone.now().strftime("%Y%m%d%H%M%S")}{uuid.uuid4().hex[:6].upper()}',
                total_amount=0,
                address=address,
                phone=phone,
            )
            
            total_amount = 0
            for product_id, quantity in cart_items.items():
                try:
                    product = Product.objects.get(pk=product_id)
                    if product.stock < quantity:
                        raise ValueError(f'{product.name}库存不足')
                    
                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        quantity=quantity,
                        price=product.price,
                    )
                    total_amount += product.price * quantity
                    # 减少库存
                    product.stock -= quantity
                    product.save(update_fields=['stock'])
                except Product.DoesNotExist:
                    continue
            
            order.total_amount = total_amount
            order.save(update_fields=['total_amount'])
            
            # 清空购物车
            cart.clear()
            
            messages.success(request, '订单创建成功')
            return redirect('orders:detail', pk=order.pk)
    
    # 计算总金额
    total_amount = 0
    products = []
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
    return render(request, 'orders/create.html', context)


@login_required
def order_list(request):
    """订单列表"""
    orders = Order.objects.filter(user=request.user)
    context = {
        'orders': orders,
    }
    return render(request, 'orders/list.html', context)


@login_required
def order_detail(request, pk):
    """订单详情"""
    order = get_object_or_404(Order, pk=pk, user=request.user)
    context = {
        'order': order,
    }
    return render(request, 'orders/detail.html', context)


@login_required
def pay_order(request, pk):
    """支付订单（模拟）"""
    order = get_object_or_404(Order, pk=pk, user=request.user)
    if order.status != 'pending':
        messages.warning(request, '订单状态不正确')
        return redirect('orders:detail', pk=pk)
    
    order.status = 'paid'
    order.save(update_fields=['status'])
    messages.success(request, '支付成功')
    return redirect('orders:detail', pk=pk)


@login_required
def cancel_order(request, pk):
    """取消订单"""
    order = get_object_or_404(Order, pk=pk, user=request.user)
    if order.status not in ['pending', 'paid']:
        messages.warning(request, '订单无法取消')
        return redirect('orders:detail', pk=pk)
    
    # 恢复库存
    for item in order.items.all():
        product = item.product
        product.stock += item.quantity
        product.save(update_fields=['stock'])
    
    order.status = 'cancelled'
    order.save(update_fields=['status'])
    messages.success(request, '订单已取消')
    return redirect('orders:detail', pk=pk)




