from django.contrib import admin
from .models import UserBehaviorLog


@admin.register(UserBehaviorLog)
class UserBehaviorLogAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'product', 'behavior_type', 'session_id', 'created_at')
    list_filter = ('behavior_type', 'created_at')
    search_fields = ('user__username', 'product__name')
    readonly_fields = ('created_at',)




