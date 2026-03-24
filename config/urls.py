"""
URL configuration for oscar_ecommerce project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from apps.common import custom_admin_views

urlpatterns = [
    # Django 内置后台
    path('admin/', admin.site.urls),
    path('admin-dashboard/', custom_admin_views.admin_dashboard, name='custom_admin_dashboard'),
    path('admin-dashboard', custom_admin_views.admin_dashboard, name='custom_admin_dashboard_noslash'),

    # Custom Admin API（独立于 Django Admin）
    path('api/admin/products', custom_admin_views.api_admin_products, name='api_admin_products'),
    path('api/admin/products/', custom_admin_views.api_admin_products, name='api_admin_products_slash'),
    path('api/admin/behaviors', custom_admin_views.api_admin_behaviors, name='api_admin_behaviors_get'),
    path('api/admin/behaviors/', custom_admin_views.api_admin_behaviors, name='api_admin_behaviors_get_slash'),
    path('api/admin/products/<int:product_id>', custom_admin_views.api_admin_product_detail, name='api_admin_product_detail'),
    path('api/admin/products/<int:product_id>/', custom_admin_views.api_admin_product_detail, name='api_admin_product_detail_slash'),
    path('', include('apps.products.urls')),
    path('users/', include('apps.users.urls')),
    path('cart/', include('apps.cart.urls')),
    path('orders/', include('apps.orders.urls')),
    path('recommendations/', include('apps.recommendation.urls')),
]

# 开发环境下的媒体文件服务
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0] if settings.STATICFILES_DIRS else None)




