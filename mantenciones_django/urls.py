
from django.contrib import admin
from django.urls import path, include
from appMantenciones import views

from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework import permissions


vista_esquema = get_schema_view(
    openapi.Info(
        title="API REST - Gestión de Flota",
        default_version='v1.0.0',
        description="Documentación de la API REST del sistema de vehículos y mantenciones.",
    ),
    public=True,
    permission_classes=(permissions.IsAdminUser,),
)


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.bienvenida, name='bienvenida'),
    path('appMantenciones/', include('appMantenciones.urls')),

    # Autenticación
    path('accounts/', include('django.contrib.auth.urls')),
    path('registro/', views.registro, name='registro'),

    # Documentación de la API REST
    path('swagger/', vista_esquema.with_ui('swagger', cache_timeout=0), name='swagger'),
    path('redoc/', vista_esquema.with_ui('redoc', cache_timeout=0), name='redoc'),
]
