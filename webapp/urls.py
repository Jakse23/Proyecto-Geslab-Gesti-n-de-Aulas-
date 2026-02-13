from django.urls import path
from . import views

urlpatterns = [
    path('', views.base, name='base'),
    # Esta es la ruta a la que mandaremos al Superusuario
    path('user/', views.user_list, name='user_list'), 
]