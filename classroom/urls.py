from django.urls import path
from . import views

urlpatterns = [
    path('', views.classroom, name='classroom'), # ESTO BUSCA def classroom(request)
    path('disable/<int:id>/', views.disable_aula, name='disable_aula'),
    path('exportar/', views.export_classroom_excel, name='export_classroom_excel'),
    path('importar/', views.import_classroom_excel, name='import_classroom_excel'),
    path('delete/<int:classroom_id>/', views.delete_classroom, name='delete_classroom'),
]