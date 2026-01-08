import os
import csv

from django.core.management.base import BaseCommand
from django.conf import settings

from apps.products.models import Category, Product


class Command(BaseCommand):
    help = '从 data/products.csv 导入分类并为已有商品设置 category 字段'

    def handle(self, *args, **options):
        csv_path = os.path.join(settings.BASE_DIR, 'data', 'products.csv')
        if not os.path.exists(csv_path):
            self.stderr.write(f'找不到 CSV 文件: {csv_path}')
            return

        created_count = 0
        assigned_count = 0
        with open(csv_path, encoding='utf-8-sig', newline='') as f:
            reader = csv.DictReader(f)
            for row in reader:
                cat_name = (row.get('category') or '').strip()
                if not cat_name:
                    continue
                category, cat_created = Category.objects.get_or_create(name=cat_name)
                if cat_created:
                    created_count += 1

                # 首先尝试用 CSV 的 id 查找 Product，否则用 name 匹配
                product = None
                pid = row.get('id')
                if pid:
                    try:
                        product = Product.objects.get(pk=int(pid))
                    except Exception:
                        product = None

                if not product:
                    pname = (row.get('name') or '').strip()
                    if pname:
                        product = Product.objects.filter(name=pname).first()

                if product:
                    product.category = category
                    product.save()
                    assigned_count += 1
                    self.stdout.write(self.style.SUCCESS(f'已关联: {product} -> {category.name}'))
                else:
                    self.stdout.write(f'未找到商品以关联: id={pid}, name="{row.get("name")}"')

        self.stdout.write(self.style.NOTICE(f'完成：创建分类 {created_count} 个，关联商品 {assigned_count} 个'))
