from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('browse/', views.browse_profiles, name='browse_profiles'),
    path('profile/<int:profile_id>/', views.profile_detail, name='profile_detail'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('contact_support/', views.contact_support, name='contact_support'),
]