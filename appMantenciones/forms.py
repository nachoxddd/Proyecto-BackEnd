from .models import AsignacionVehiculo, PerfilUsuario, Vehiculo
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.db import transaction
from django import forms
from .models import Taller
from decimal import Decimal
from .models import Mantencion, Incidente

from django.contrib.auth.forms import UserCreationForm

class TallerForm(forms.ModelForm):
    class Meta:
        model = Taller

        fields = [
            'nombre',
            'rut_empresa',
            'direccion',
            'telefono',
            'email',
            'es_interno',
            'encargado',
        ]

        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre del taller'
            }),

            'rut_empresa': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'RUT de la empresa'
            }),

            'direccion': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Dirección del taller'
            }),

            'telefono': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Teléfono de contacto'
            }),

            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Correo electrónico'
            }),

            'es_interno': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),

            'encargado': forms.Select(attrs={
                'class': 'form-select'
            }),
        }


class CambiarEstadoTallerForm(forms.ModelForm):
    class Meta:
        model = Taller
        fields = ['activo']

        widgets = {
            'activo': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }



# Modelo de usuario utilizado por Django
User = get_user_model()


class RegistroUsuarioForm(UserCreationForm):

    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Correo electrónico'
        })
    )

    rut = forms.CharField(
        max_length=12,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'RUT del usuario'
        })
    )

    telefono = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Teléfono de contacto'
        })
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ['username', 'email']

        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre de usuario'
            })
        }

    def clean_rut(self):
        rut = self.cleaned_data['rut']

        if PerfilUsuario.objects.filter(rut=rut).exists():
            raise forms.ValidationError(
                'Este RUT ya está registrado.'
            )

        return rut



class VehiculoForm(forms.ModelForm):
    class Meta:
        model = Vehiculo

        fields = [
            'patente',
            'marca',
            'modelo',
            'anio',
            'numero_chasis',
            'kilometraje_actual',
            'kilometraje_proxima_mantencion',
            'fecha_vencimiento_revision',
            'estado',
            'observaciones_publicas',
            'notas_administrativas_privadas',
        ]

        widgets = {
            'patente': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: ABCD12'
            }),
            'marca': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Marca del vehículo'
            }),
            'modelo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Modelo del vehículo'
            }),
            'anio': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1900
            }),
            'numero_chasis': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Número de chasis VIN'
            }),
            'kilometraje_actual': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0
            }),
            'kilometraje_proxima_mantencion': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0
            }),
            'fecha_vencimiento_revision': forms.DateInput(
                format='%Y-%m-%d',
                attrs={
                    'class': 'form-control',
                    'type': 'date'
                }
            ),
            'estado': forms.Select(attrs={
                'class': 'form-select'
            }),
            'observaciones_publicas': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
            'notas_administrativas_privadas': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
        }


    
class MantencionForm(forms.ModelForm):
    class Meta:
        model = Mantencion

        fields = [
            'vehiculo',
            'taller',
            'incidente_asociado',
            'tipo',
            'estado',
            'fecha_ingreso',
            'fecha_salida_estimada',
            'fecha_salida_real',
            'km_al_ingreso',
            'descripcion_trabajo',
            'costo_repuestos',
            'costo_mano_obra',
        ]

        widgets = {
            'vehiculo': forms.Select(attrs={
                'class': 'form-select'
            }),
            'taller': forms.Select(attrs={
                'class': 'form-select'
            }),
            'incidente_asociado': forms.Select(attrs={
                'class': 'form-select'
            }),
            'tipo': forms.Select(attrs={
                'class': 'form-select'
            }),
            'estado': forms.Select(attrs={
                'class': 'form-select'
            }),
            'fecha_ingreso': forms.DateInput(
                format='%Y-%m-%d',
                attrs={'class': 'form-control', 'type': 'date'}
            ),
            'fecha_salida_estimada': forms.DateInput(
                format='%Y-%m-%d',
                attrs={'class': 'form-control', 'type': 'date'}
            ),
            'fecha_salida_real': forms.DateInput(
                format='%Y-%m-%d',
                attrs={'class': 'form-control', 'type': 'date'}
            ),
            'km_al_ingreso': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0
            }),
            'descripcion_trabajo': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Describe el trabajo realizado'
            }),
            'costo_repuestos': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
                'step': '0.01'
            }),
            'costo_mano_obra': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
                'step': '0.01'
            }),
        }

    def clean(self):
        datos = super().clean()

        vehiculo = datos.get('vehiculo')
        incidente = datos.get('incidente_asociado')

        if vehiculo and incidente:
            if incidente.vehiculo_id != vehiculo.pk:
                self.add_error(
                    'incidente_asociado',
                    'El incidente debe pertenecer al vehículo seleccionado.'
                )

        ingreso = datos.get('fecha_ingreso')
        estimada = datos.get('fecha_salida_estimada')
        real = datos.get('fecha_salida_real')

        if ingreso and estimada and estimada < ingreso:
            self.add_error(
                'fecha_salida_estimada',
                'La salida estimada no puede ser anterior al ingreso.'
            )

        if ingreso and real and real < ingreso:
            self.add_error(
                'fecha_salida_real',
                'La salida real no puede ser anterior al ingreso.'
            )

        for campo in ('costo_repuestos', 'costo_mano_obra'):
            valor = datos.get(campo)

            if valor is not None and valor < 0:
                self.add_error(
                    campo,
                    'El costo no puede ser negativo.'
                )

        km = datos.get('km_al_ingreso')

        if km is not None and km < 0:
            self.add_error(
                'km_al_ingreso',
                'El kilometraje no puede ser negativo.'
            )

        return datos

    def save(self, commit=True):
        mantencion = super().save(commit=False)

        repuestos = self.cleaned_data.get(
            'costo_repuestos'
        ) or Decimal('0')

        mano_obra = self.cleaned_data.get(
            'costo_mano_obra'
        ) or Decimal('0')

        mantencion.costo_total = repuestos + mano_obra

        if commit:
            mantencion.save()
            self.save_m2m()

        return mantencion



class IncidenteForm(forms.ModelForm):

    fecha_incidente = forms.DateTimeField(
        label='Fecha y Hora del Incidente',
        input_formats=[
            '%Y-%m-%dT%H:%M',
            '%Y-%m-%dT%H:%M:%S'
        ],
        widget=forms.DateTimeInput(
            format='%Y-%m-%dT%H:%M',
            attrs={
                'class': 'form-control',
                'type': 'datetime-local'
            }
        )
    )

    class Meta:
        model = Incidente

        fields = [
            'vehiculo',
            'reportado_por',
            'fecha_incidente',
            'gravedad',
            'descripcion',
            'ubicacion',
            'resuelto',
            'es_confidencial',
        ]

        widgets = {
            'vehiculo': forms.Select(attrs={
                'class': 'form-select'
            }),
            'reportado_por': forms.Select(attrs={
                'class': 'form-select'
            }),
            'gravedad': forms.Select(attrs={
                'class': 'form-select'
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Describe el incidente'
            }),
            'ubicacion': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Lugar del incidente'
            }),
            'resuelto': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
            'es_confidencial': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }



class AsignacionVehiculoForm(forms.ModelForm):

    fecha_inicio = forms.DateTimeField(
        label='Fecha y Hora de Salida',
        input_formats=['%Y-%m-%dT%H:%M'],
        widget=forms.DateTimeInput(
            format='%Y-%m-%dT%H:%M',
            attrs={
                'class': 'form-control',
                'type': 'datetime-local'
            }
        )
    )

    fecha_termino = forms.DateTimeField(
        label='Fecha y Hora de Regreso',
        required=False,
        input_formats=['%Y-%m-%dT%H:%M'],
        widget=forms.DateTimeInput(
            format='%Y-%m-%dT%H:%M',
            attrs={
                'class': 'form-control',
                'type': 'datetime-local'
            }
        )
    )

    class Meta:
        model = AsignacionVehiculo

        fields = [
            'vehiculo',
            'conductor',
            'fecha_inicio',
            'fecha_termino',
            'km_inicial',
            'km_final',
            'destino_motivo',
            'observaciones',
            'activa',
        ]

        widgets = {
            'vehiculo': forms.Select(attrs={
                'class': 'form-select'
            }),
            'conductor': forms.Select(attrs={
                'class': 'form-select'
            }),
            'km_inicial': forms.NumberInput(attrs={
                'class': 'form-control', 'min': 0
            }),
            'km_final': forms.NumberInput(attrs={
                'class': 'form-control', 'min': 0
            }),
            'destino_motivo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Destino o motivo del viaje'
            }),
            'observaciones': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3
            }),
            'activa': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        conductores = PerfilUsuario.objects.filter(
            rol='CONDUCTOR', activo=True
        )

        vehiculos = Vehiculo.objects.exclude(
            estado='DE_BAJA'
        )

        if self.instance.pk:
            conductores = conductores | PerfilUsuario.objects.filter(
                pk=self.instance.conductor_id
            )
            vehiculos = vehiculos | Vehiculo.objects.filter(
                pk=self.instance.vehiculo_id
            )

        self.fields['conductor'].queryset = conductores.distinct()
        self.fields['vehiculo'].queryset = vehiculos.distinct()

    def clean(self):
        datos = super().clean()

        inicio = datos.get('fecha_inicio')
        termino = datos.get('fecha_termino')
        km_inicial = datos.get('km_inicial')
        km_final = datos.get('km_final')
        vehiculo = datos.get('vehiculo')
        activa = datos.get('activa')

        if inicio and termino and termino < inicio:
            self.add_error(
                'fecha_termino',
                'El regreso no puede ser anterior a la salida.'
            )

        if km_inicial is not None and km_inicial < 0:
            self.add_error(
                'km_inicial',
                'El kilometraje no puede ser negativo.'
            )

        if km_final is not None and km_inicial is not None:
            if km_final < km_inicial:
                self.add_error(
                    'km_final',
                    'El kilometraje final no puede ser menor al inicial.'
                )

        if not activa:
            if not termino:
                self.add_error(
                    'fecha_termino',
                    'Debes indicar la fecha de regreso.'
                )
            if km_final is None:
                self.add_error(
                    'km_final',
                    'Debes indicar el kilometraje final.'
                )

        if vehiculo and activa:
            otra_asignacion = AsignacionVehiculo.objects.filter(
                vehiculo=vehiculo,
                activa=True
            ).exclude(pk=self.instance.pk)

            if otra_asignacion.exists():
                self.add_error(
                    'vehiculo',
                    'Este vehículo ya tiene una asignación activa.'
                )

        return datos



class PerfilUsuarioForm(forms.ModelForm):

    class Meta:
        model = PerfilUsuario

        fields = [
            'usuario',
            'rut',
            'telefono',
            'rol',
            'licencia_clase',
            'fecha_vencimiento_licencia',
            'activo',
        ]

        widgets = {
            'usuario': forms.Select(attrs={
                'class': 'form-select'
            }),
            'rut': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'RUT del usuario'
            }),
            'telefono': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Teléfono de contacto'
            }),
            'rol': forms.Select(attrs={
                'class': 'form-select'
            }),
            'licencia_clase': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: B, A2'
            }),
            'fecha_vencimiento_licencia': forms.DateInput(
                format='%Y-%m-%d',
                attrs={
                    'class': 'form-control',
                    'type': 'date'
                }
            ),
            'activo': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        User = get_user_model()

        disponibles = User.objects.filter(
            perfilusuario__isnull=True
        )

        if self.instance.pk:
            disponibles = disponibles | User.objects.filter(
                pk=self.instance.usuario_id
            )
            self.fields['usuario'].disabled = True

        self.fields['usuario'].queryset = disponibles.distinct()

        self.fields['fecha_vencimiento_licencia'].input_formats = [
            '%Y-%m-%d'
        ]

# =============================================
# FORMULARIO DE GRUPOS Y PERMISOS
# =============================================

class FormularioGrupo(forms.ModelForm):

    permissions = forms.ModelMultipleChoiceField(
        queryset=Permission.objects.all(),
        required=False,
        label='Permisos',
        widget=forms.CheckboxSelectMultiple
    )

    usuarios = forms.ModelMultipleChoiceField(
        queryset=get_user_model().objects.all(),
        required=False,
        label='Usuarios',
        widget=forms.CheckboxSelectMultiple
    )

    class Meta:
        model = Group
        fields = ['name', 'permissions']

        labels = {
            'name': 'Nombre del grupo'
        }

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre del grupo'
            })
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.instance.pk:
            self.fields['usuarios'].initial = (
                self.instance.user_set.all()
            )

    @transaction.atomic
    def save(self, commit=True):
        grupo = super().save(commit=commit)

        if commit:
            grupo.user_set.set(
                self.cleaned_data['usuarios']
            )

        return grupo
