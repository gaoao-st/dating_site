from django.db import models
from users.models import User

class BeautyProfile(models.Model):
    name = models.CharField(max_length=50)
    age = models.IntegerField()
    height = models.IntegerField(blank=True, null=True)
    weight = models.IntegerField(blank=True, null=True)
    signature = models.TextField(blank=True, null=True)
    location = models.CharField(max_length=100)
    latitude = models.FloatField()
    longitude = models.FloatField()
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class BeautyImage(models.Model):
    profile = models.ForeignKey(BeautyProfile, related_name='images', on_delete=models.CASCADE)
    image = models.ImageField(upload_to='beauty_images/')
    is_primary = models.BooleanField(default=False)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.profile.name}的图片 {self.id}'

class Message(models.Model):
    sender = models.ForeignKey(User, related_name='sent_messages', on_delete=models.CASCADE)
    receiver = models.ForeignKey(User, related_name='received_messages', on_delete=models.CASCADE)
    content = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.sender.username} 到 {self.receiver.username}: {self.content[:20]}'
