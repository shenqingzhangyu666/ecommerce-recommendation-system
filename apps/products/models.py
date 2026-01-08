from django.db import models


class Category(models.Model):
    """商品分类"""
    name = models.CharField(max_length=50, verbose_name='分类名称')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, blank=True, null=True, 
                              related_name='children', verbose_name='父分类')
    level = models.IntegerField(default=1, verbose_name='层级')
    image = models.ImageField(upload_to='categories/', blank=True, null=True, verbose_name='分类图片')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'products_category'
        verbose_name = '商品分类'
        verbose_name_plural = '商品分类'
        ordering = ['level', 'name']

    def __str__(self):
        return self.name


class Product(models.Model):
    """商品"""
    name = models.CharField(max_length=200, verbose_name='商品名称')
    description = models.TextField(blank=True, verbose_name='商品描述')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='价格')
    stock = models.IntegerField(default=0, verbose_name='库存')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, 
                                related_name='products', verbose_name='分类')
    image = models.ImageField(upload_to='products/', blank=True, null=True, verbose_name='主图')
    view_count = models.IntegerField(default=0, verbose_name='浏览次数')
    favorite_count = models.IntegerField(default=0, verbose_name='收藏次数')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'products_product'
        verbose_name = '商品'
        verbose_name_plural = '商品'
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class ProductImage(models.Model):
    """商品图片"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images', verbose_name='商品')
    image = models.ImageField(upload_to='products/images/', verbose_name='图片')
    is_main = models.BooleanField(default=False, verbose_name='是否主图')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        db_table = 'products_productimage'
        verbose_name = '商品图片'
        verbose_name_plural = '商品图片'

    def __str__(self):
        return f'{self.product.name}的图片'




