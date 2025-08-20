from django.contrib import admin
from .models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from django.urls import reverse

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'user_type', 'phone_number', 'is_active', 'is_vip', 'date_joined', 'action_buttons')
    list_filter = ('user_type', 'is_active', 'is_vip', 'date_joined')
    search_fields = ('username', 'email', 'phone_number')
    actions = ['activate_users', 'deactivate_users', 'make_vip', 'remove_vip', 'delete_selected_users']
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('个人信息', {'fields': ('first_name', 'last_name', 'email', 'phone_number', 'avatar', 'location', 'latitude', 'longitude')}),
        ('权限', {'fields': ('user_type', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('会员信息', {'fields': ('is_vip', 'vip_expires_at')}),
        ('重要日期', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2', 'user_type', 'is_active'),
        }),
    )

    def action_buttons(self, obj):
        return format_html(
            '<a class="button" href="{}">查看</a> | <a class="button" href="{}/change/">编辑</a>',
            reverse('admin:users_user_change', args=[obj.pk]),
            reverse('admin:users_user_change', args=[obj.pk])
        )
    action_buttons.short_description = '操作'

    def activate_users(self, request, queryset):
        queryset.update(is_active=True)
    activate_users.short_description = '激活选中用户'

    def deactivate_users(self, request, queryset):
        queryset.update(is_active=False)
    deactivate_users.short_description = '禁用选中用户'

    def make_vip(self, request, queryset):
        from datetime import datetime, timedelta
        queryset.update(is_vip=True, vip_expires_at=datetime.now() + timedelta(days=30))
    make_vip.short_description = '设为VIP(30天)'

    def remove_vip(self, request, queryset):
        queryset.update(is_vip=False, vip_expires_at=None)
    remove_vip.short_description = '取消VIP'

    def delete_selected_users(self, request, queryset):
        queryset.delete()
    delete_selected_users.short_description = '删除选中用户'

# Register your models here.
