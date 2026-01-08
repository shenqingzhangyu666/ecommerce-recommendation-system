import requests
import os
from urllib.parse import urlparse
from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from apps.products.models import Category, Product


class Command(BaseCommand):
    help = '从 DummyJSON API 导入商品数据'

    def add_arguments(self, parser):
        parser.add_argument(
            '--limit',
            type=int,
            default=100,
            help='导入商品数量（默认100）',
        )

    def handle(self, *args, **options):
        limit = options['limit']
        if limit < 50:
            limit = 50
        
        self.stdout.write(f'开始从 DummyJSON 导入商品（目标：{limit} 条）...')
        
        # 获取商品数据
        products_data = self.fetch_products(limit)
        
        if not products_data:
            self.stderr.write('未能获取商品数据')
            return
        
        # 导入商品
        created_count, updated_count = self.import_products(products_data)
        
        self.stdout.write(
            self.style.SUCCESS(
                f'导入完成：新增 {created_count} 条，更新 {updated_count} 条'
            )
        )

    def fetch_products(self, limit):
        """从 DummyJSON API 获取商品数据"""
        all_products = []
        skip = 0
        per_page = 30  # DummyJSON 默认每页 30 条
        
        while len(all_products) < limit:
            try:
                url = f'https://dummyjson.com/products?limit={per_page}&skip={skip}'
                response = requests.get(url, timeout=30)
                response.raise_for_status()
                data = response.json()
                
                products = data.get('products', [])
                if not products:
                    break
                
                all_products.extend(products)
                skip += per_page
                
                self.stdout.write(f'已获取 {len(all_products)} 条商品数据...')
                
                # 如果返回的数据少于请求的数量，说明已经到最后一页
                if len(products) < per_page:
                    break
                    
            except requests.RequestException as e:
                self.stderr.write(f'获取数据失败: {e}')
                break
        
        return all_products[:limit]

    def import_products(self, products_data):
        """导入商品数据"""
        created_count = 0
        updated_count = 0
        
        for product_data in products_data:
            try:
                # 获取或创建分类
                category = self.get_or_create_category(product_data.get('category', ''))
                
                # 检查商品是否已存在（通过 name 判断）
                product_name = product_data.get('title', '').strip()
                if not product_name:
                    continue
                
                product, is_created = Product.objects.get_or_create(
                    name=product_name,
                    defaults={
                        'description': product_data.get('description', ''),
                        'price': product_data.get('price', 0),
                        'stock': product_data.get('stock', 0),
                        'category': category,
                    }
                )
                
                # 如果商品已存在，更新信息
                if not is_created:
                    product.description = product_data.get('description', '')
                    product.price = product_data.get('price', 0)
                    product.stock = product_data.get('stock', 0)
                    product.category = category
                    product.save()
                    updated_count += 1
                else:
                    created_count += 1
                
                # 处理商品图片
                image_url = product_data.get('thumbnail') or (product_data.get('images', []) and product_data.get('images', [])[0])
                if image_url and not product.image:
                    self.download_image(product, image_url)
                
            except Exception as e:
                self.stderr.write(f'导入商品失败 {product_data.get("title", "未知")}: {e}')
                continue
        
        return created_count, updated_count

    def get_or_create_category(self, category_name):
        """获取或创建分类"""
        if not category_name:
            return None
        
        category_name = category_name.strip()
        category, _ = Category.objects.get_or_create(
            name=category_name,
            defaults={'level': 1}
        )
        return category

    def download_image(self, product, image_url):
        """下载并保存商品图片"""
        try:
            response = requests.get(image_url, timeout=30)
            response.raise_for_status()
            
            # 获取文件扩展名
            parsed_url = urlparse(image_url)
            filename = os.path.basename(parsed_url.path)
            if not filename or '.' not in filename:
                filename = f'product_{product.id}.jpg'
            
            # 保存图片
            product.image.save(
                filename,
                ContentFile(response.content),
                save=True
            )
            
        except Exception as e:
            self.stderr.write(f'下载图片失败 {image_url}: {e}')

