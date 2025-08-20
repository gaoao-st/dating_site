from django.db import models

class HomeProfile(models.Model):
    name = models.CharField(max_length=100, verbose_name='名称')
    description = models.TextField(verbose_name='介绍')
    image = models.ImageField(upload_to='home_profiles/', verbose_name='图片')
    distance = models.FloatField(verbose_name='距离(公里)')
    is_featured = models.BooleanField(default=False, verbose_name='是否在首页展示')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')

    class Meta:
        verbose_name = '首页资料'
        verbose_name_plural = '首页资料'

    def __str__(self):
        return self.name
