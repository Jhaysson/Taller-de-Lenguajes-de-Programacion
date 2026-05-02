"""
URL configuration for config project.
"""
from django.contrib import admin
from django.urls import path, include # Importamos include para conectar otras apps[cite: 1]
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Conectamos las rutas de la aplicación 'envios'[cite: 1]
    path('envios/', include('envios.urls')),
    
    # Rutas para Login y Logout (usarán templates/registration/login.html)[cite: 1]
    path('accounts/', include('django.contrib.auth.urls')),
    
    # Redirección automática al entrar a la raíz del sitio
    path('', RedirectView.as_view(url='/envios/dashboard/', permanent=True)),
]