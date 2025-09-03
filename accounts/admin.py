from django.contrib import admin
from .models import Profile, ServiceRequest


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone']
    search_fields = ['user__username', 'user__email', 'phone']


@admin.register(ServiceRequest)
class ServiceRequestAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'title', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['user__username', 'title', 'description']
    readonly_fields = ['created_at']
    fieldsets = (
        ('Основная информация', {
            'fields': ('user', 'title', 'description', 'created_at')
        }),
        ('Статус и управление', {
            'fields': ('status', 'admin_notes')
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')
