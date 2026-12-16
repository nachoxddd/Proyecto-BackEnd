from django.urls import path, include
from rest_framework import routers
from appMantenciones import views

from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    # Página pública de bienvenida
    path('', views.bienvenida, name='bienvenida'),
    # Aplicación de vehículos y mantenciones
    path('appMantenciones/', include('appMantenciones.urls')),
    # Autenticación proporcionada por Django
    path('accounts/', include('django.contrib.auth.urls')),
    # Registro de nuevos usuarios
    path('registro/', views.registro, name='registro'),
]


enrutador = routers.DefaultRouter()

enrutador.register(r'perfiles', views.PerfilUsuarioViewSet)
enrutador.register(r'talleres', views.TallerViewSet)
enrutador.register(r'vehiculos', views.VehiculoViewSet)
enrutador.register(r'asignaciones', views.AsignacionVehiculoViewSet)
enrutador.register(r'incidentes', views.IncidenteViewSet)
enrutador.register(r'mantenciones', views.MantencionViewSet)
enrutador.register(r'historial-estados', views.HistorialEstadoViewSet)


urlpatterns = [
    # Vistas HTML para la gestión de talleres
    path('gestion/talleres/', views.TallerListView.as_view(), name='listado_talleres'),
    path('gestion/talleres/nuevo/', views.TallerCreateView.as_view(), name='crear_taller'),
path('gestion/talleres/<int:pk>/editar/', views.TallerUpdateView.as_view(), name='editar_taller'),
path('gestion/talleres/<int:pk>/', views.TallerDetailView.as_view(), name='detalle_taller'),
path('gestion/talleres/<int:pk>/estado/', views.CambiarEstadoTallerView.as_view(), name='cambiar_estado_taller'),
path('gestion/talleres/<int:pk>/eliminar/', views.TallerDeleteView.as_view(), name='eliminar_taller'),



# CRUD WEB DE VEHICULOS

path('gestion/vehiculos/',views.VehiculoListView.as_view(),name='listado_vehiculos'),
path('gestion/vehiculos/nuevo/',views.VehiculoCreateView.as_view(),name='crear_vehiculo'),
path('gestion/vehiculos/<int:pk>/',views.VehiculoDetailView.as_view(),name='detalle_vehiculo'),
path('gestion/vehiculos/<int:pk>/editar/',views.VehiculoUpdateView.as_view(),name='editar_vehiculo'),
path('gestion/vehiculos/<int:pk>/eliminar/', views.VehiculoDeleteView.as_view(),name='eliminar_vehiculo'),



# CRUD WEB DE MANTENCIONES

path('gestion/mantenciones/',views.MantencionListView.as_view(),name='listado_mantenciones'),
path('gestion/mantenciones/nuevo/',views.MantencionCreateView.as_view(),name='crear_mantencion'),
path('gestion/mantenciones/<int:pk>/',views.MantencionDetailView.as_view(),name='detalle_mantencion'),
path('gestion/mantenciones/<int:pk>/editar/',views.MantencionUpdateView.as_view(),name='editar_mantencion'),
path('gestion/mantenciones/<int:pk>/eliminar/',views.MantencionDeleteView.as_view(),name='eliminar_mantencion'),



# CRUD WEB DE INCIDENTES

path('gestion/incidentes/',views.IncidenteListView.as_view(),name='listado_incidentes'),
path('gestion/incidentes/nuevo/',views.IncidenteCreateView.as_view(),name='crear_incidente'),
path('gestion/incidentes/<int:pk>/',views.IncidenteDetailView.as_view(),name='detalle_incidente'),
path('gestion/incidentes/<int:pk>/editar/',views.IncidenteUpdateView.as_view(),name='editar_incidente'),
path('gestion/incidentes/<int:pk>/eliminar/',views.IncidenteDeleteView.as_view(),name='eliminar_incidente'),



# CRUD DE ASIGNACIONES

path('gestion/asignaciones/',views.AsignacionListView.as_view(),name='listado_asignaciones'),path('gestion/asignaciones/nuevo/',views.AsignacionCreateView.as_view(),name='crear_asignacion'),
path('gestion/asignaciones/<int:pk>/',views.AsignacionDetailView.as_view(),name='detalle_asignacion'),path('gestion/asignaciones/<int:pk>/editar/',views.AsignacionUpdateView.as_view(),name='editar_asignacion'),
path('gestion/asignaciones/<int:pk>/eliminar/',views.AsignacionDeleteView.as_view(),name='eliminar_asignacion'),



# CRUD DE PERFILES

path('gestion/perfiles/',views.PerfilListView.as_view(),name='listado_perfiles'),
path('gestion/perfiles/nuevo/',views.PerfilCreateView.as_view(),name='crear_perfil'),
path('gestion/perfiles/<int:pk>/',views.PerfilDetailView.as_view(),name='detalle_perfil'),
path('gestion/perfiles/<int:pk>/editar/',views.PerfilUpdateView.as_view(),name='editar_perfil'),
path('gestion/perfiles/<int:pk>/eliminar/',views.PerfilDeleteView.as_view(),name='eliminar_perfil'),



# HISTORIAL DE ESTADOS

path('gestion/historial/',views.HistorialListView.as_view(),name='listado_historial'),
path('gestion/historial/<int:pk>/',views.HistorialDetailView.as_view(),name='detalle_historial'),


# CRUD DE GRUPOS Y PERMISOS

path('gestion/grupos/', views.ListadoGrupos.as_view(), name='listado_grupos'),
path('gestion/grupos/nuevo/', views.CrearGrupo.as_view(), name='crear_grupo'),
path('gestion/grupos/<int:pk>/editar/', views.ActualizarGrupo.as_view(), name='editar_grupo'),
path('gestion/grupos/<int:pk>/eliminar/', views.EliminarGrupo.as_view(), name='eliminar_grupo'),



    # Rutas de la API REST
    path('', include(enrutador.urls)),]
