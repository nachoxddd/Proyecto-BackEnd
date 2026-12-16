from django.shortcuts import render, redirect
from django.contrib.auth.models import Group
from .forms import FormularioGrupo
from django.contrib import messages
from django.db import transaction
from django.contrib.auth.mixins import UserPassesTestMixin
from .forms import AsignacionVehiculoForm, PerfilUsuarioForm
from rest_framework import viewsets
from django.http import JsonResponse
from .forms import VehiculoForm
from django.db.models import Q
from .forms import MantencionForm, IncidenteForm
from django.contrib.auth.mixins import (
    LoginRequiredMixin,
    PermissionRequiredMixin
)
from django.views.generic import (
    ListView,
    CreateView, 
    UpdateView, 
    DetailView, 
    DeleteView
    )
from django.urls import reverse_lazy
from .forms import TallerForm, CambiarEstadoTallerForm

from django.contrib.auth import login
from django.db import transaction
from .forms import RegistroUsuarioForm

from .models import (
    PerfilUsuario,
    Taller,
    Vehiculo,
    AsignacionVehiculo,
    Incidente,
    Mantencion,
    HistorialEstado
)
from .serializer import (
    PerfilUsuarioSerializer,
    TallerSerializer,
    VehiculoSerializer,
    AsignacionVehiculoSerializer,
    IncidenteSerializer,
    MantencionSerializer,
    HistorialEstadoSerializer
)


# Vista de página de inicio (creada en el punto 8)
def bienvenida(request):

    mensaje = request.session.pop(
        'mensaje_bienvenida',
        None
    )

    return render(
        request,
        'appMantenciones/index.html',
        {'mensaje_bienvenida': mensaje}
    )


# Vistas Basadas en Clases (CBV - ModelViewSet) para el CRUD de la API
class PerfilUsuarioViewSet(viewsets.ModelViewSet):
    queryset = PerfilUsuario.objects.all()
    serializer_class = PerfilUsuarioSerializer


class TallerViewSet(viewsets.ModelViewSet):
    queryset = Taller.objects.all()
    serializer_class = TallerSerializer


class VehiculoViewSet(viewsets.ModelViewSet):
    queryset = Vehiculo.objects.all()
    serializer_class = VehiculoSerializer


class AsignacionVehiculoViewSet(viewsets.ModelViewSet):
    queryset = AsignacionVehiculo.objects.all()
    serializer_class = AsignacionVehiculoSerializer


class IncidenteViewSet(viewsets.ModelViewSet):
    queryset = Incidente.objects.all()
    serializer_class = IncidenteSerializer


class MantencionViewSet(viewsets.ModelViewSet):
    queryset = Mantencion.objects.all()
    serializer_class = MantencionSerializer


class HistorialEstadoViewSet(viewsets.ModelViewSet):
    queryset = HistorialEstado.objects.all()
    serializer_class = HistorialEstadoSerializer

def home(request):
    return render(request, 'appMantenciones/index.html')



# Vista para listar los talleres registrados
class TallerListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = 'appMantenciones.view_taller'
    model = Taller
    template_name = 'appMantenciones/talleres/lista_talleres.html'
    ordering = ['nombre']


# Vista para crear nuevos talleres
class TallerCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    permission_required = 'appMantenciones.add_taller'
    model = Taller
    form_class = TallerForm
    template_name = 'appMantenciones/talleres/crear_taller.html'
    success_url = reverse_lazy('listado_talleres')


# Vista para editar un taller existente
class TallerUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    permission_required = 'appMantenciones.change_taller'
    model = Taller
    form_class = TallerForm
    template_name = 'appMantenciones/talleres/crear_taller.html'
    success_url = reverse_lazy('listado_talleres')


# Vista para consultar los detalles de un taller
class TallerDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    permission_required = 'appMantenciones.view_taller'
    model = Taller
    template_name = 'appMantenciones/talleres/detalle_taller.html'
    context_object_name = 'taller'


# Vista para activar o desactivar un taller

class CambiarEstadoTallerView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    permission_required = 'appMantenciones.change_taller'
    model = Taller
    form_class = CambiarEstadoTallerForm
    template_name = 'appMantenciones/talleres/cambiar_estado.html'

    def form_valid(self, form):
        self.object = form.save()

        if self.request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'ok': True,
                'activo': self.object.activo
            })

        return redirect('listado_talleres')


# Vista para eliminar un taller
class TallerDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    permission_required = 'appMantenciones.delete_taller'
    model = Taller
    template_name = 'appMantenciones/talleres/confirmar_eliminar.html'
    success_url = reverse_lazy('listado_talleres')

    def form_valid(self, form):
        # Evitar eliminar talleres con mantenciones asociadas
        if Mantencion.objects.filter(taller=self.object).exists():
            messages.error(
                self.request,
                'No puedes eliminar este taller porque tiene '
                'mantenciones asociadas. Desactívalo en su lugar.'
            )
            return redirect('listado_talleres')

        messages.success(
            self.request,
            'Taller eliminado correctamente.'
        )
        return super().form_valid(form)



# Vista para registrar nuevos usuarios
def registro(request):

    if request.user.is_authenticated:
        return redirect('bienvenida')

    if request.method == 'POST':
        form = RegistroUsuarioForm(request.POST)

        if form.is_valid():

            # Guardar usuario y perfil en una misma operación
            with transaction.atomic():

                usuario = form.save(commit=False)

                usuario.email = form.cleaned_data['email']
                usuario.save()

                PerfilUsuario.objects.create(
                    usuario=usuario,
                    rut=form.cleaned_data['rut'],
                    telefono=form.cleaned_data['telefono'],
                    rol='CONDUCTOR',
                    activo=True
                )

            # Iniciar sesión automáticamente
            login(request, usuario)

            # Guardar información en la sesión
            request.session['mensaje_bienvenida'] = (
                '¡Bienvenido al sistema de Control de Flota!'
            )

            messages.success(
                request,
                'Registro exitoso. ¡Bienvenido!'
            )

            return redirect('bienvenida')

    else:
        form = RegistroUsuarioForm()

    return render(
        request,
        'registration/registro.html',
        {'form': form}
    )



# ==========================================
# CRUD WEB DE VEHICULOS
# ==========================================

class VehiculoListView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    ListView
):
    permission_required = 'appMantenciones.view_vehiculo'
    model = Vehiculo
    template_name = 'appMantenciones/vehiculos/lista.html'
    ordering = ['patente']


class VehiculoCreateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    CreateView
):
    permission_required = 'appMantenciones.add_vehiculo'
    model = Vehiculo
    form_class = VehiculoForm
    template_name = 'appMantenciones/vehiculos/formulario.html'
    success_url = reverse_lazy('listado_vehiculos')



class VehiculoUpdateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    UpdateView
):
    permission_required = 'appMantenciones.change_vehiculo'
    model = Vehiculo
    form_class = VehiculoForm
    template_name = 'appMantenciones/vehiculos/formulario.html'
    success_url = reverse_lazy('listado_vehiculos')

    def form_valid(self, form):

        # Obtener el estado anterior desde MySQL
        estado_anterior = Vehiculo.objects.values_list(
            'estado', flat=True
        ).get(pk=self.object.pk)

        # Guardar el vehículo y su auditoría
        with transaction.atomic():

            respuesta = super().form_valid(form)

            if estado_anterior != self.object.estado:

                HistorialEstado.objects.create(
                    entidad_afectada='VEHICULO',
                    vehiculo=self.object,
                    usuario_responsable=PerfilUsuario.objects.filter(
                        usuario=self.request.user
                    ).first(),
                    estado_anterior=estado_anterior,
                    estado_nuevo=self.object.estado,
                    motivo_cambio='Cambio de estado desde la gestión web.'
                )

        return respuesta





class VehiculoDetailView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DetailView
):
    permission_required = 'appMantenciones.view_vehiculo'
    model = Vehiculo
    template_name = 'appMantenciones/vehiculos/detalle.html'
    context_object_name = 'vehiculo'


class VehiculoDeleteView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DeleteView
):
    permission_required = 'appMantenciones.delete_vehiculo'
    model = Vehiculo
    template_name = 'appMantenciones/vehiculos/eliminar.html'
    success_url = reverse_lazy('listado_vehiculos')

    def form_valid(self, form):

        tiene_relaciones = (
            AsignacionVehiculo.objects.filter(
                vehiculo=self.object
            ).exists()
            or Incidente.objects.filter(
                vehiculo=self.object
            ).exists()
            or Mantencion.objects.filter(
                vehiculo=self.object
            ).exists()
            or HistorialEstado.objects.filter(
                vehiculo=self.object
            ).exists()
        )

        if tiene_relaciones:
            messages.error(
                self.request,
                'No puedes eliminar este vehículo porque '
                'tiene registros históricos asociados. '
                'Puedes cambiar su estado a Dado de Baja.'
            )
            return redirect('listado_vehiculos')

        messages.success(
            self.request,
            'Vehículo eliminado correctamente.'
        )

        return super().form_valid(form)



# =============================================
# CRUD WEB DE MANTENCIONES
# =============================================

class MantencionListView(
    LoginRequiredMixin, PermissionRequiredMixin, ListView
):
    permission_required = 'appMantenciones.view_mantencion'
    model = Mantencion
    template_name = 'appMantenciones/mantenciones/lista.html'

    def get_queryset(self):
        return (
            super().get_queryset()
            .select_related('vehiculo', 'taller')
            .order_by('-fecha_ingreso', '-pk')
        )


class MantencionCreateView(
    LoginRequiredMixin, PermissionRequiredMixin, CreateView
):
    permission_required = 'appMantenciones.add_mantencion'
    model = Mantencion
    form_class = MantencionForm
    template_name = 'appMantenciones/gestion/formulario.html'
    success_url = reverse_lazy('listado_mantenciones')

    extra_context = {
        'titulo': 'Registrar Mantención',
        'volver': 'listado_mantenciones'
    }


class MantencionUpdateView(
    LoginRequiredMixin, PermissionRequiredMixin, UpdateView
):
    permission_required = 'appMantenciones.change_mantencion'
    model = Mantencion
    form_class = MantencionForm
    template_name = 'appMantenciones/gestion/formulario.html'
    success_url = reverse_lazy('listado_mantenciones')

    extra_context = {
        'titulo': 'Editar Mantención',
        'volver': 'listado_mantenciones'
    }


    def form_valid(self, form):
        estado_anterior = Mantencion.objects.values_list(
    'estado', flat=True
).get(pk=self.object.pk)

        with transaction.atomic():
            respuesta = super().form_valid(form)

            if estado_anterior != self.object.estado:
                HistorialEstado.objects.create(
                    entidad_afectada='MANTENCION',
                    mantencion=self.object,
                    usuario_responsable=PerfilUsuario.objects.filter(
                        usuario=self.request.user
                    ).first(),
                    estado_anterior=estado_anterior,
                    estado_nuevo=self.object.estado,
                    motivo_cambio='Cambio de estado de la orden desde la gestión web.'
                )

        return respuesta



class MantencionDetailView(
    LoginRequiredMixin, PermissionRequiredMixin, DetailView
):
    permission_required = 'appMantenciones.view_mantencion'
    model = Mantencion
    template_name = 'appMantenciones/mantenciones/detalle.html'
    context_object_name = 'mantencion'


class MantencionDeleteView(
    LoginRequiredMixin, PermissionRequiredMixin, DeleteView
):
    permission_required = 'appMantenciones.delete_mantencion'
    model = Mantencion
    template_name = 'appMantenciones/gestion/eliminar.html'
    success_url = reverse_lazy('listado_mantenciones')

    extra_context = {
        'titulo': 'Eliminar Mantención',
        'volver': 'listado_mantenciones'
    }

    def form_valid(self, form):

        if HistorialEstado.objects.filter(
            mantencion=self.object
        ).exists():

            messages.error(
                self.request,
                'No se puede eliminar esta mantención '
                'porque posee registros de auditoría.'
            )

            return redirect('listado_mantenciones')

        messages.success(
            self.request,
            'Mantención eliminada correctamente.'
        )

        return super().form_valid(form)



# =============================================
# CRUD WEB DE INCIDENTES
# =============================================

class IncidenteAccesoMixin:

    def get_queryset(self):
        consulta = super().get_queryset()

        if self.request.user.is_superuser:
            return consulta

        return consulta.filter(
            Q(es_confidencial=False) |
            Q(reportado_por__usuario=self.request.user)
        )


class IncidenteListView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    IncidenteAccesoMixin,
    ListView
):
    permission_required = 'appMantenciones.view_incidente'
    model = Incidente
    template_name = 'appMantenciones/incidentes/lista.html'

    def get_queryset(self):
        return (
            super().get_queryset()
            .select_related('vehiculo', 'reportado_por')
            .order_by('-fecha_incidente', '-pk')
        )


class IncidenteCreateView(
    LoginRequiredMixin, PermissionRequiredMixin, CreateView
):
    permission_required = 'appMantenciones.add_incidente'
    model = Incidente
    form_class = IncidenteForm
    template_name = 'appMantenciones/gestion/formulario.html'
    success_url = reverse_lazy('listado_incidentes')

    extra_context = {
        'titulo': 'Registrar Incidente',
        'volver': 'listado_incidentes'
    }



class IncidenteUpdateView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    IncidenteAccesoMixin,
    UpdateView
):
    permission_required = 'appMantenciones.change_incidente'
    model = Incidente
    form_class = IncidenteForm
    template_name = 'appMantenciones/gestion/formulario.html'
    success_url = reverse_lazy('listado_incidentes')

    extra_context = {
        'titulo': 'Editar Incidente',
        'volver': 'listado_incidentes'
    }

    def form_valid(self, form):
        # Consultar el estado guardado en la base de datos
        estado_anterior = Incidente.objects.values_list(
            'resuelto', flat=True
        ).get(pk=self.object.pk)

        with transaction.atomic():
            # Guardar los cambios del incidente
            respuesta = super().form_valid(form)

            # Registrar solamente si cambió su estado
            if estado_anterior != self.object.resuelto:
                HistorialEstado.objects.create(
                    entidad_afectada='INCIDENTE',
                    vehiculo=self.object.vehiculo,
                    usuario_responsable=PerfilUsuario.objects.filter(
                        usuario=self.request.user
                    ).first(),
                    estado_anterior=(
                        'RESUELTO' if estado_anterior
                        else 'PENDIENTE'
                    ),
                    estado_nuevo=(
                        'RESUELTO' if self.object.resuelto
                        else 'PENDIENTE'
                    ),
                    motivo_cambio=(
                        f'Cambio de estado del incidente '
                        f'#{self.object.pk} desde la gestión web.'
                    )
                )

        return respuesta



class IncidenteDetailView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    IncidenteAccesoMixin,
    DetailView
):
    permission_required = 'appMantenciones.view_incidente'
    model = Incidente
    template_name = 'appMantenciones/incidentes/detalle.html'
    context_object_name = 'incidente'


class IncidenteDeleteView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    IncidenteAccesoMixin,
    DeleteView
):
    permission_required = 'appMantenciones.delete_incidente'
    model = Incidente
    template_name = 'appMantenciones/gestion/eliminar.html'
    success_url = reverse_lazy('listado_incidentes')

    extra_context = {
        'titulo': 'Eliminar Incidente',
        'volver': 'listado_incidentes'
    }

    def form_valid(self, form):

        if Mantencion.objects.filter(
            incidente_asociado=self.object
        ).exists():

            messages.error(
                self.request,
                'No se puede eliminar el incidente '
                'porque está asociado a una mantención.'
            )

            return redirect('listado_incidentes')

        messages.success(
            self.request,
            'Incidente eliminado correctamente.'
        )

        return super().form_valid(form)



# ==========================================
# CRUD WEB DE ASIGNACIONES
# ==========================================

class AsignacionListView(
    LoginRequiredMixin, PermissionRequiredMixin, ListView
):
    permission_required = 'appMantenciones.view_asignacionvehiculo'
    model = AsignacionVehiculo
    template_name = 'appMantenciones/asignaciones/lista.html'

    def get_queryset(self):
        return (
            super().get_queryset()
            .select_related('vehiculo', 'conductor__usuario')
            .order_by('-fecha_inicio')
        )


class AsignacionCreateView(
    LoginRequiredMixin, PermissionRequiredMixin, CreateView
):
    permission_required = 'appMantenciones.add_asignacionvehiculo'
    model = AsignacionVehiculo
    form_class = AsignacionVehiculoForm
    template_name = 'appMantenciones/gestion/formulario.html'
    success_url = reverse_lazy('listado_asignaciones')

    extra_context = {
        'titulo': 'Crear Asignación',
        'volver': 'listado_asignaciones'
    }


class AsignacionUpdateView(
    LoginRequiredMixin, PermissionRequiredMixin, UpdateView
):
    permission_required = 'appMantenciones.change_asignacionvehiculo'
    model = AsignacionVehiculo
    form_class = AsignacionVehiculoForm
    template_name = 'appMantenciones/gestion/formulario.html'
    success_url = reverse_lazy('listado_asignaciones')

    extra_context = {
        'titulo': 'Editar Asignación',
        'volver': 'listado_asignaciones'
    }


class AsignacionDetailView(
    LoginRequiredMixin, PermissionRequiredMixin, DetailView
):
    permission_required = 'appMantenciones.view_asignacionvehiculo'
    model = AsignacionVehiculo
    template_name = 'appMantenciones/asignaciones/detalle.html'
    context_object_name = 'asignacion'


class AsignacionDeleteView(
    LoginRequiredMixin, PermissionRequiredMixin, DeleteView
):
    permission_required = 'appMantenciones.delete_asignacionvehiculo'
    model = AsignacionVehiculo
    template_name = 'appMantenciones/gestion/eliminar.html'
    success_url = reverse_lazy('listado_asignaciones')

    extra_context = {
        'titulo': 'Eliminar Asignación',
        'volver': 'listado_asignaciones'
    }

    def form_valid(self, form):

        if (
            not self.object.activa
            or self.object.fecha_termino is not None
        ):
            messages.error(
                self.request,
                'No puedes eliminar una asignación finalizada '
                'porque forma parte del historial de operaciones.'
            )
            return redirect('listado_asignaciones')

        messages.success(
            self.request,
            'Asignación eliminada correctamente.'
        )

        return super().form_valid(form)



# ==========================================
# CRUD WEB DE PERFILES
# ==========================================

class AccesoAdministrativoMixin(UserPassesTestMixin):

    def test_func(self):
        return self.request.user.is_staff


class PerfilListView(
    LoginRequiredMixin,
    AccesoAdministrativoMixin,
    PermissionRequiredMixin,
    ListView
):
    permission_required = 'appMantenciones.view_perfilusuario'
    model = PerfilUsuario
    template_name = 'appMantenciones/perfiles/lista.html'

    def get_queryset(self):
        return (
            super().get_queryset()
            .select_related('usuario')
            .order_by('usuario__username')
        )


class PerfilCreateView(
    LoginRequiredMixin,
    AccesoAdministrativoMixin,
    PermissionRequiredMixin,
    CreateView
):
    permission_required = 'appMantenciones.add_perfilusuario'
    model = PerfilUsuario
    form_class = PerfilUsuarioForm
    template_name = 'appMantenciones/gestion/formulario.html'
    success_url = reverse_lazy('listado_perfiles')

    extra_context = {
        'titulo': 'Crear Perfil de Usuario',
        'volver': 'listado_perfiles'
    }


class PerfilUpdateView(
    LoginRequiredMixin,
    AccesoAdministrativoMixin,
    PermissionRequiredMixin,
    UpdateView
):
    permission_required = 'appMantenciones.change_perfilusuario'
    model = PerfilUsuario
    form_class = PerfilUsuarioForm
    template_name = 'appMantenciones/gestion/formulario.html'
    success_url = reverse_lazy('listado_perfiles')

    extra_context = {
        'titulo': 'Editar Perfil de Usuario',
        'volver': 'listado_perfiles'
    }


class PerfilDetailView(
    LoginRequiredMixin,
    AccesoAdministrativoMixin,
    PermissionRequiredMixin,
    DetailView
):
    permission_required = 'appMantenciones.view_perfilusuario'
    model = PerfilUsuario
    template_name = 'appMantenciones/perfiles/detalle.html'
    context_object_name = 'perfil'


class PerfilDeleteView(
    LoginRequiredMixin,
    AccesoAdministrativoMixin,
    PermissionRequiredMixin,
    DeleteView
):
    permission_required = 'appMantenciones.delete_perfilusuario'
    model = PerfilUsuario
    template_name = 'appMantenciones/gestion/eliminar.html'
    success_url = reverse_lazy('listado_perfiles')

    extra_context = {
        'titulo': 'Eliminar Perfil de Usuario',
        'volver': 'listado_perfiles'
    }

    def form_valid(self, form):
        perfil = self.object

        if perfil.usuario_id == self.request.user.pk:
            messages.error(
                self.request,
                'No puedes eliminar tu propio perfil.'
            )
            return redirect('listado_perfiles')

        tiene_relaciones = (
            AsignacionVehiculo.objects.filter(
                conductor=perfil
            ).exists()
            or Incidente.objects.filter(
                reportado_por=perfil
            ).exists()
            or Taller.objects.filter(
                encargado=perfil
            ).exists()
            or HistorialEstado.objects.filter(
                usuario_responsable=perfil
            ).exists()
        )

        if tiene_relaciones:
            messages.error(
                self.request,
                'No puedes eliminar este perfil porque '
                'tiene registros relacionados.'
            )
            return redirect('listado_perfiles')

        messages.success(
            self.request,
            'Perfil eliminado correctamente.'
        )

        return super().form_valid(form)



# ==========================================
# CONSULTA DE HISTORIAL DE ESTADOS
# ==========================================

class HistorialListView(
    LoginRequiredMixin,
    AccesoAdministrativoMixin,
    PermissionRequiredMixin,
    ListView
):
    permission_required = 'appMantenciones.view_historialestado'
    model = HistorialEstado
    template_name = 'appMantenciones/historial/lista.html'

    def get_queryset(self):
        return (
            super().get_queryset()
            .select_related(
                'vehiculo',
                'mantencion',
                'usuario_responsable__usuario'
            )
            .order_by('-created_at')
        )


class HistorialDetailView(
    LoginRequiredMixin,
    AccesoAdministrativoMixin,
    PermissionRequiredMixin,
    DetailView
):
    permission_required = 'appMantenciones.view_historialestado'
    model = HistorialEstado
    template_name = 'appMantenciones/historial/detalle.html'
    context_object_name = 'registro'


# =============================================
# ADMINISTRACION DE GRUPOS Y PERMISOS
# =============================================

class GrupoBaseMixin(LoginRequiredMixin, PermissionRequiredMixin, UserPassesTestMixin):
    model = Group
    success_url = reverse_lazy('listado_grupos')

    def test_func(self):
        return self.request.user.is_superuser


class ListadoGrupos(GrupoBaseMixin, ListView):
    permission_required = 'auth.view_group'
    template_name = 'appMantenciones/grupos/lista_grupos.html'
    ordering = ['name']


class CrearGrupo(GrupoBaseMixin, CreateView):
    permission_required = 'auth.add_group'
    form_class = FormularioGrupo
    template_name = 'appMantenciones/grupos/formulario_grupo.html'


class ActualizarGrupo(GrupoBaseMixin, UpdateView):
    permission_required = 'auth.change_group'
    form_class = FormularioGrupo
    template_name = 'appMantenciones/grupos/formulario_grupo.html'


class EliminarGrupo(GrupoBaseMixin, DeleteView):
    permission_required = 'auth.delete_group'
    template_name = 'appMantenciones/grupos/eliminar_grupo.html'
