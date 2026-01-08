from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('create/', views.create_order, name='create'),
    path('', views.order_list, name='list'),
    path('<int:pk>/', views.order_detail, name='detail'),
    path('<int:pk>/pay/', views.pay_order, name='pay'),
    path('<int:pk>/cancel/', views.cancel_order, name='cancel'),
]




