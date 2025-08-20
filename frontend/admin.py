from django.contrib import admin
from .models import HomeProfile

@admin.register(HomeProfile)
class HomeProfileAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_featured', 'created_at')
    list_filter = ('is_featured', 'created_at')
    search_fields = ('name', 'description')
