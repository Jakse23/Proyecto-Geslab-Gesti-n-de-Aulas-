from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'), # Tu login principal
    path('logout/', views.logout_view, name='logout'), # Ruta de cierre
    path('register/', views.register_view, name='register'),
]