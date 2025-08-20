import os
import sys
import django

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dating_site.settings')
django.setup()

from frontend.models import HomeProfile

# 检查HomeProfile数据
def check_profiles():
    print('检查首页资料数据...')
    # 获取所有HomeProfile数据
    all_profiles = HomeProfile.objects.all()
    print(f'总共有 {all_profiles.count()} 条首页资料数据')

    # 获取标记为在首页展示的数据
    featured_profiles = HomeProfile.objects.filter(is_featured=True)
    print(f'标记为在首页展示的数据有 {featured_profiles.count()} 条')

    # 打印详细信息
    for profile in featured_profiles:
        print(f'名称: {profile.name}')
        print(f'描述: {profile.description}')
        print(f'距离: {profile.distance}')
        print(f'图片路径: {profile.image.url}')
        print('---')

if __name__ == '__main__':
    check_profiles()