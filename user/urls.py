from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.user_list, name='user_list'),
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
]
