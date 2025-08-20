import os
import sys
import django

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dating_site.settings')
django.setup()

from frontend.models import HomeProfile

# 测试数据查询
def test_home_profiles():
    print('测试首页资料查询...')
    # 模拟请求上下文
    from django.test import RequestFactory
    factory = RequestFactory()
    request = factory.get('/')

    # 调用视图函数
    from frontend.views import home
    response = home(request)

    # 打印响应内容
    print('响应状态码:', response.status_code)
    print('响应内容长度:', len(response.content))
    print('响应内容预览:', response.content[:500].decode('utf-8'))

    # 直接查询数据库
    featured_profiles = HomeProfile.objects.filter(is_featured=True)
    print(f'直接查询到 {featured_profiles.count()} 条数据')
    for profile in featured_profiles:
        print(f'名称: {profile.name}, 图片URL: {profile.image.url}')

if __name__ == '__main__':
    test_home_profiles()