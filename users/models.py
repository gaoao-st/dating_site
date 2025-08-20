from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    USER_TYPE_CHOICES = (
        ('normal', '普通用户'),
        ('admin', '管理员'),
    )
    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES, default='normal')
    phone_number = models.CharField(max_length=11, blank=True, null=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    location = models.CharField(max_length=100, blank=True, null=True)
    latitude = models.FloatField(blank=True, null=True)
    longitude = models.FloatField(blank=True, null=True)
    is_vip = models.BooleanField(default=False)
    vip_expires_at = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return self.username
