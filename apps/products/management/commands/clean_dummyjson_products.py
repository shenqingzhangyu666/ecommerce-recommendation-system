# -*- coding: utf-8 -*-
import re
from django.core.management.base import BaseCommand
from django.db import models
from apps.products.models import Product


class Command(BaseCommand):
    help = '清理 DummyJSON 遗留商品'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='仅显示将要删除的商品，不实际删除',
        )

    def handle(self, *args, **options):
        dry_run = options.get('dry_run', False)
        
        # 规则1：商品名称包含 "DummyJSON"（直接删除，不管是否有中文）
        rule1_products = Product.objects.filter(name__icontains='DummyJSON')
        
        # 规则2：商品描述为英文且图片字段为空（排除名称包含中文的商品）
        all_products = Product.objects.exclude(description='').exclude(name__icontains='DummyJSON')
        rule2_products = []
        for p in all_products:
            # 描述为英文、图片为空、且名称不包含中文
            if not p.image and self.is_english_text(p.description) and not self.contains_chinese(p.name):
                rule2_products.append(p)
        
        # 规则3：商品图片字段为 null 或空字符串（排除名称包含中文的商品）
        rule3_products = Product.objects.filter(
            models.Q(image__isnull=True) | models.Q(image='')
        ).exclude(name__icontains='DummyJSON')
        rule3_products = [p for p in rule3_products if not self.contains_chinese(p.name)]
        
        # 合并所有需要删除的商品（去重）
        to_delete_ids = set()
        to_delete_ids.update(rule1_products.values_list('id', flat=True))
        to_delete_ids.update([p.id for p in rule2_products])
        to_delete_ids.update([p.id for p in rule3_products])
        
        final_delete_ids = list(to_delete_ids)
        
        to_delete_products = Product.objects.filter(id__in=final_delete_ids)
        
        # 显示将要删除的商品
        self.stdout.write(f'\n找到 {len(final_delete_ids)} 个需要清理的商品：')
        self.stdout.write('=' * 80)
        
        for product in to_delete_products[:20]:  # 只显示前20个
            reason = []
            if 'DummyJSON' in product.name:
                reason.append('名称包含DummyJSON')
            if not product.image:
                reason.append('无图片')
            if product.description and self.is_english_text(product.description) and not product.image:
                reason.append('英文描述且无图片')
            
            self.stdout.write(
                f'ID: {product.id} | {product.name[:50]} | 原因: {", ".join(reason)}'
            )
        
        if len(final_delete_ids) > 20:
            self.stdout.write(f'... 还有 {len(final_delete_ids) - 20} 个商品')
        
        # 执行删除
        if dry_run:
            self.stdout.write(
                self.style.WARNING(
                    f'\n[DRY RUN] 将删除 {len(final_delete_ids)} 个商品（未实际删除）'
                )
            )
        else:
            count = to_delete_products.count()
            to_delete_products.delete()
            self.stdout.write(
                self.style.SUCCESS(
                    f'\n成功删除 {count} 个 DummyJSON 遗留商品'
                )
            )
            self.stdout.write(f'剩余商品数量: {Product.objects.count()}')

    def is_english_text(self, text):
        """判断文本是否为英文（不包含中文字符）"""
        if not text:
            return False
        # 检查是否包含中文字符
        for char in text:
            if '\u4e00' <= char <= '\u9fff':
                return False
        return True

    def contains_chinese(self, text):
        """判断文本是否包含中文字符"""
        if not text:
            return False
        for char in text:
            if '\u4e00' <= char <= '\u9fff':
                return True
        return False

