from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # 1. EL JEFE: Esta app ahora controla el login, registro y logout en la raíz
    path('', include('login_register.urls')), 
    
    # 2. DASHBOARD: Tu interfaz principal
    path('dashboard/', include('webapp.urls')),  
    
    # 3. MÓDULOS DEL SISTEMA
    path('classroom/', include('classroom.urls')),
    path('application/', include('application.urls')),    
    path('graph/', include('graph.urls')),

    # 4. SEGURIDAD: Comentamos 'user' para que no choque con 'login_register'
    # path('user/', include('user.urls')),    
]

# Configuración de archivos estáticos y multimedia
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)