from django.urls import path
from . import views

urlpatterns = [
    # Esta ruta centraliza TODO: ver lista, crear, aceptar, rechazar y eliminar
    path('', views.application, name='application'),
    
    # Opcional: Si en el HTML usas {% url 'crear_solicitud' %}, añade esta:
    path('crear/', views.crear_solicitud, name='crear_solicitud'),

    # ...otras urls...
    path('ajax/get_professor_data/', views.get_professor_data, name='get_professor_data'),
]