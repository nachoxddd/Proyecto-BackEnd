from django.contrib import admin
from django.urls import path, include
from appMantenciones import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.bienvenida, name='bienvenida'),
    path('appMantenciones/', include('appMantenciones.urls')),
     # Rutas de autenticación de Django
    path('accounts/', include('django.contrib.auth.urls')),

    # Registro de usuarios
    path('registro/', views.registro, name='registro'),
]
