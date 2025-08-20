import os
import sys
import django

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dating_site.settings')
django.setup()

from frontend.models import HomeProfile
from django.core.files import File

# 创建测试数据
def create_test_profiles():
    # 检查是否已有测试数据
    if HomeProfile.objects.filter(name='测试美女1').exists():
        print('测试数据已存在，跳过创建')
        return

    # 创建第一个测试资料
    profile1 = HomeProfile(
        name='测试美女1',
        description='我是一位开朗活泼的女孩，喜欢旅游和摄影。',
        distance='距离你1.2公里',
        is_featured=True
    )
    # 使用示例图片
    image_path = os.path.join('media', 'home_profiles', 'example1.svg')
    with open(image_path, 'rb') as f:
        profile1.image.save('example1.svg', File(f))
    profile1.save()

    # 创建更多测试资料
    profile2 = HomeProfile(
        name='测试美女2',
        description='喜欢阅读和听音乐，安静的外表下有一颗炽热的心。',
        distance='距离你0.8公里',
        is_featured=True
    )
    profile2.image.save('example1.svg', File(open(image_path, 'rb')))
    profile2.save()

    print('测试数据创建成功！')

if __name__ == '__main__':
    create_test_profiles()