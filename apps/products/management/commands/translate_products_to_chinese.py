import time
from django.core.management.base import BaseCommand
from apps.products.models import Product

# 尝试导入 googletrans
try:
    from googletrans import Translator
    GOOGLETRANS_AVAILABLE = True
except ImportError:
    GOOGLETRANS_AVAILABLE = False
    Translator = None


class Command(BaseCommand):
    help = '将商品名称和描述翻译为中文'

    def add_arguments(self, parser):
        parser.add_argument(
            '--force',
            action='store_true',
            help='强制重新翻译所有商品（即使已经是中文）',
        )

    def handle(self, *args, **options):
        force = options.get('force', False)
        
        if not GOOGLETRANS_AVAILABLE:
            self.stderr.write('错误：未安装 googletrans 库')
            self.stderr.write('请运行: pip install googletrans==4.0.0rc1')
            return
        
        translator = Translator()
        products = Product.objects.all()
        total = products.count()
        
        self.stdout.write(f'开始翻译 {total} 个商品...')
        
        translated_count = 0
        skipped_count = 0
        error_count = 0
        
        for index, product in enumerate(products, 1):
            try:
                # 检查是否已经是中文（简单判断：如果包含中文字符，跳过）
                if not force and self.is_chinese(product.name):
                    skipped_count += 1
                    self.stdout.write(f'[{index}/{total}] 跳过（已是中文）: {product.name}')
                    continue
                
                # 翻译商品名称
                if product.name:
                    translated_name = self.translate_text(translator, product.name, '商品名称')
                    if translated_name:
                        product.name = translated_name
                
                # 翻译商品描述
                if product.description:
                    translated_desc = self.translate_text(translator, product.description, '商品描述')
                    if translated_desc:
                        product.description = translated_desc
                
                # 保存到数据库
                product.save()
                translated_count += 1
                
                self.stdout.write(
                    self.style.SUCCESS(
                        f'[{index}/{total}] 已翻译: {product.name[:50]}...'
                    )
                )
                
                # 避免请求过快，添加延迟
                time.sleep(0.5)
                
            except Exception as e:
                error_count += 1
                self.stderr.write(f'翻译失败 {product.name}: {e}')
                continue
        
        self.stdout.write(
            self.style.SUCCESS(
                f'\n翻译完成：成功 {translated_count} 个，跳过 {skipped_count} 个，失败 {error_count} 个'
            )
        )

    def translate_text(self, translator, text, field_type=''):
        """翻译文本为中文"""
        if not text or not text.strip():
            return None
        
        max_retries = 3
        for attempt in range(max_retries):
            try:
                # 使用 googletrans 翻译
                result = translator.translate(text, dest='zh-cn', src='en')
                translated = result.text
                
                # 优化翻译结果，使其更符合电商风格
                if field_type == '商品名称':
                    translated = self.optimize_product_name(translated)
                elif field_type == '商品描述':
                    translated = self.optimize_product_description(translated)
                
                return translated
                
            except Exception as e:
                if attempt < max_retries - 1:
                    time.sleep(1)  # 重试前等待
                    continue
                else:
                    self.stderr.write(f'翻译文本失败（已重试{max_retries}次）: {e}')
                    return None

    def optimize_product_name(self, name):
        """优化商品名称，使其更符合电商风格"""
        # 移除多余的标点
        name = name.strip('，。！？')
        
        # 如果名称过长，适当截断
        if len(name) > 50:
            name = name[:50]
        
        return name

    def optimize_product_description(self, desc):
        """优化商品描述，使其更符合电商风格"""
        # 移除多余的标点
        desc = desc.strip()
        
        # 如果描述过长，适当截断（保留前500字符）
        if len(desc) > 500:
            desc = desc[:500] + '...'
        
        return desc

    def is_chinese(self, text):
        """简单判断文本是否包含中文字符"""
        if not text:
            return False
        for char in text:
            if '\u4e00' <= char <= '\u9fff':
                return True
        return False

