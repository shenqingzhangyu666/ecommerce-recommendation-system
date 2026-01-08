from django.urls import path
from . import views

app_name = 'recommendation'

urlpatterns = [
    path('', views.recommendation_list, name='list'),
]




