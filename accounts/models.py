from django.contrib.auth.models import User
from django.db import models


def avatar_upload_path(instance, filename):
    return f"avatars/user_{instance.user_id}/{filename}"


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone = models.CharField(max_length=20, blank=True)
    avatar = models.ImageField(upload_to=avatar_upload_path, blank=True, null=True)

    def __str__(self) -> str:
        return f"Profile({self.user.username})"


class ServiceRequest(models.Model):
    STATUS_CHOICES = [
        ('in_progress', 'В обработке'),
        ('completed', 'Выполнена'),
        ('rejected', 'Отклонена'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='service_requests')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='in_progress')
    admin_notes = models.TextField(blank=True, help_text="Заметки администратора")

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Заявка на услугу'
        verbose_name_plural = 'Заявки на услуги'

    def __str__(self) -> str:
        return f"Заявка {self.id}: {self.title} ({self.user.username})"


