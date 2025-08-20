from django.shortcuts import render, redirect, get_object_or_404, reverse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_protect
from django.contrib.auth.models import update_last_login
from django.core.cache import cache
from datetime import datetime, timedelta
from profiles.models import BeautyProfile, Message
from .models import HomeProfile
from users.models import User
from django.db.models import Q
import math


def home(request):
    # 获取标记为在首页展示的资料
    featured_profiles = HomeProfile.objects.filter(is_featured=True)
    return render(request, 'frontend/home.html', {'featured_profiles': featured_profiles})


def browse_profiles(request):
    # 获取当前用户位置（这里简化处理，实际应用中可能需要从请求或用户资料中获取）
    user_latitude = 39.9042  # 示例：北京纬度
    user_longitude = 116.4074  # 示例：北京经度
    radius_km = 2  # 2公里范围内

    # 计算经纬度范围（简化计算，实际应用中可能需要更精确的地理计算库）
    # 1度纬度约等于111公里
    # 1度经度在赤道约等于111公里，在其他纬度约等于111 * cos(纬度) 公里
    lat_range = radius_km / 111.0
    lon_range = radius_km / (111.0 * math.cos(math.radians(user_latitude)))

    min_lat = user_latitude - lat_range
    max_lat = user_latitude + lat_range
    min_lon = user_longitude - lon_range
    max_lon = user_longitude + lon_range

    # 筛选出在范围内的美女资料
    profiles = BeautyProfile.objects.filter(
        latitude__gte=min_lat,
        latitude__lte=max_lat,
        longitude__gte=min_lon,
        longitude__lte=max_lon
    )

    # 检查用户是否登录并是VIP
    is_vip = request.user.is_authenticated and request.user.is_vip

    return render(request, 'frontend/browse.html', {
        'profiles': profiles,
        'is_vip': is_vip
    })


def profile_detail(request, profile_id):
    # 直接使用HomeProfile对象
    profile = get_object_or_404(HomeProfile, id=profile_id)

    # 检查用户是否登录并是VIP
    if not (request.user.is_authenticated and request.user.is_vip):
        # 非VIP用户重定向到联系客服页面
        return redirect('contact_support')

    return render(request, 'frontend/profile_detail.html', {'profile': profile})


@csrf_protect
def user_login(request):
    if request.method == 'GET':
        # 检查是否有记住的用户名
        remembered_username = request.COOKIES.get('remembered_username', '')
        return render(request, 'frontend/login.html', {'remembered_username': remembered_username})
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        remember_me = request.POST.get('remember_me') == 'on'
        
        # 检查登录失败次数
        login_attempts_key = f'login_attempts:{username}'
        attempts = cache.get(login_attempts_key, 0)
        
        if attempts >= 5:
            error_message = '登录失败次数过多，请10分钟后再试'
            return render(request, 'frontend/login.html', {'error_message': error_message})
        
        # 检查用户是否存在
        try:
            user = User.objects.get(username=username)
            # 检查账户是否激活
            if not user.is_active:
                error_message = '账户已被禁用，请联系管理员'
                return render(request, 'frontend/login.html', {'error_message': error_message})
            # 验证密码
            user = authenticate(username=username, password=password)
            if user:
                # 重置登录失败次数
                cache.delete(login_attempts_key)
                
                login(request, user)
                # 更新最后登录时间
                update_last_login(None, user)
                
                # 处理记住密码
                response = None
                # 管理员用户登录后重定向到管理后台
                if user.user_type == 'admin':
                    response = redirect('admin:index')
                # 普通用户登录后重定向到首页
                else:
                    response = redirect(reverse('home'))
                
                if remember_me:
                    # 设置cookie，有效期30天
                    response.set_cookie('remembered_username', username, max_age=30*24*60*60)
                else:
                    # 删除cookie
                    response.delete_cookie('remembered_username')
                
                return response
            else:
                # 增加登录失败次数
                cache.set(login_attempts_key, attempts + 1, 600)  # 10分钟过期
                error_message = '密码错误，请重新输入'
                return render(request, 'frontend/login.html', {'error_message': error_message})
        except User.DoesNotExist:
            error_message = '用户名不存在，请检查后重试'
            return render(request, 'frontend/login.html', {'error_message': error_message})

    return render(request, 'frontend/login.html')


def user_logout(request):
    logout(request)
    return redirect('home')


def contact_support(request):
    # 在实际应用中，这里可以跳转到客服系统
    return render(request, 'frontend/contact_support.html')


@login_required
@login_required

def send_message(request):
    if request.method == 'POST' and request.user.is_vip:
        receiver_id = request.POST.get('receiver_id')
        content = request.POST.get('content')

        try:
            receiver = User.objects.get(id=receiver_id)
            message = Message(
                sender=request.user,
                receiver=receiver,
                content=content
            )
            message.save()
            return redirect('profile_detail', profile_id=receiver_id)
        except User.DoesNotExist:
            return redirect('browse_profiles')

    return redirect('browse_profiles')
