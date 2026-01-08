from django.shortcuts import render, get_object_or_404
from django.db.models import Q
from .models import Product, Category

# 分类名称映射表（英文 -> 中文）
CATEGORY_MAP = {
    'mobile-accessories': '手机配件',
    'mens-watches': '男士手表',
    'mens-shoes': '男士鞋履',
    'mens-shirts': '男士衬衫',
    'laptops': '笔记本电脑',
    'kitchen-accessories': '厨房用品',
    'home-decoration': '家居装饰',
    'groceries': '食品杂货',
    'furniture': '家具',
    'fragrances': '香水',
    'beauty': '美妆',
    'skincare': '护肤',
    'womens-dresses': '女装',
    'womens-shoes': '女鞋',
    'womens-bags': '女包',
    'womens-jewellery': '女式珠宝',
    'sunglasses': '太阳镜',
    'automotive': '汽车用品',
    'motorcycle': '摩托车',
    'lighting': '照明',
}


def product_list(request):
    category_id = request.GET.get('category')

    products = Product.objects.all()

    if category_id:
        products = products.filter(category_id=category_id)

    # 从 Product 表中获取有商品的分类（去重）
    category_ids = Product.objects.exclude(category__isnull=True).values_list('category_id', flat=True).distinct()
    category_objects = Category.objects.filter(id__in=category_ids).order_by('name')
    
    # 创建分类列表，包含中文名称
    categories = []
    for cat in category_objects:
        # 使用映射表转换为中文，如果没有映射则使用原名
        chinese_name = CATEGORY_MAP.get(cat.name, cat.name)
        categories.append({
            'id': cat.id,
            'name': chinese_name,
            'original_name': cat.name,  # 保留原始名称用于筛选
        })

    return render(
        request,
        'products/product_list.html',
        {
            'products': products,
            'categories': categories,
            'category_name_map': CATEGORY_MAP,  # 分类名称映射表（slug -> 中文名）
        }
    )


def product_detail(request, pk):
    """商品详情"""
    product = get_object_or_404(Product, pk=pk)
    # 增加浏览次数
    product.view_count += 1
    product.save(update_fields=['view_count'])

    # 记录用户浏览行为到 Redis（不影响购物车逻辑）
    from apps.common.utils import get_redis_client
    redis_client = get_redis_client()
    if redis_client and request.user.is_authenticated:
        behavior_key = f"user_behavior:{request.user.id}"
        redis_client.lpush(behavior_key, product.id)
        redis_client.ltrim(behavior_key, 0, 49)  # 仅保留最近50条行为
    
    context = {
        'product': product,
    }
    return render(request, 'products/detail.html', context)




