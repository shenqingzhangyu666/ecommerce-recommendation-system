from django import template

register = template.Library()


@register.filter
def get_item(dictionary, key):
    """
    从字典中获取指定 key 的值
    
    用法：
    {{ category_name_map|get_item:product.category.name }}
    
    如果 key 不存在，返回 key 本身（回退显示原值）
    """
    if dictionary is None:
        return key
    return dictionary.get(key, key)

