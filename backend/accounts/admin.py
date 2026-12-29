from django.contrib import admin
from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'full_name', 'education', 'updated_at')
    search_fields = ('user__username', 'user__email', 'full_name', 'education', 'skills')
    list_filter = ('created_at', 'updated_at')
    readonly_fields = ('created_at', 'updated_at')