
from django import forms
from django.utils import timezone

from .models import BloqueoHorario, Servicio, HorarioAtencion


class ServicioForm(forms.ModelForm):
   
    precio = forms.IntegerField(
        min_value=0,
        label="Precio en pesos",
    )

    duracion_minutos = forms.IntegerField(
        min_value=1,
        label="Duración en minutos",
    )

    class Meta:
        model = Servicio

        fields = [
            "nombre",
            "precio",
            "duracion_minutos",
            "imagen",
            "activo",
            "orden",
        ]

        labels = {
            "nombre": "Nombre del servicio",
            "imagen": "Nombre del archivo de imagen",
            "activo": "Servicio activo",
            "orden": "Orden de visualización",
        }

        widgets = {
            "nombre": forms.TextInput(attrs={
                "placeholder": "Ej. Corte de cabello",
            }),
            "imagen": forms.TextInput(attrs={
                "placeholder": "Ej. imagen-servicio.jpg",
            }),
        }


class HorarioAtencionForm(forms.ModelForm):

    class Meta:
        model = HorarioAtencion

        fields = [
            "dia_semana",
            "hora_apertura",
            "hora_cierre",
            "intervalo_minutos",
            "activo",
        ]

        labels = {
            "dia_semana": "Día de atención",
            "hora_apertura": "Hora de apertura",
            "hora_cierre": "Hora de cierre",
            "intervalo_minutos": "Intervalo entre horarios",
            "activo": "Horario activo",
        }

        widgets = {
            "hora_apertura": forms.TimeInput(
                format="%H:%M",
                attrs={"type": "time"},
            ),
            "hora_cierre": forms.TimeInput(
                format="%H:%M",
                attrs={"type": "time"},
            ),
        }

    def clean(self):
        datos = super().clean()

        dia = datos.get("dia_semana")
        apertura = datos.get("hora_apertura")
        cierre = datos.get("hora_cierre")
        activo = datos.get("activo")

        if apertura and cierre and cierre <= apertura:
            self.add_error(
                "hora_cierre",
                "La hora de cierre debe ser posterior a la apertura.",
            )

        if dia is not None and apertura and cierre and activo:
            horarios_existentes = HorarioAtencion.objects.filter(
                dia_semana=dia,
                activo=True,
                hora_apertura__lt=cierre,
                hora_cierre__gt=apertura,
            )

            if self.instance.pk:
                horarios_existentes = horarios_existentes.exclude(
                    pk=self.instance.pk
                )

            if horarios_existentes.exists():
                self.add_error(
                    "hora_apertura",
                    "Este horario se cruza con otro bloque de atención.",
                )

        return datos


class BloqueoHorarioForm(forms.ModelForm):
    class Meta:
        model = BloqueoHorario
        fields = [
            "fecha",
            "todo_el_dia",
            "hora_inicio",
            "hora_fin",
            "motivo",
        ]
        labels = {
            "fecha": "Fecha",
            "todo_el_dia": "Bloquear todo el día",
            "hora_inicio": "Desde",
            "hora_fin": "Hasta",
            "motivo": "Motivo o nota",
        }
        widgets = {
            "fecha": forms.DateInput(
                format="%Y-%m-%d",
                attrs={"type": "date"},
            ),
            "hora_inicio": forms.TimeInput(
                format="%H:%M",
                attrs={"type": "time"},
            ),
            "hora_fin": forms.TimeInput(
                format="%H:%M",
                attrs={"type": "time"},
            ),
            "motivo": forms.TextInput(attrs={
                "placeholder": "Ej. Feriado o trámite personal",
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        fecha_minima = timezone.localdate()
        if self.instance.pk and self.instance.fecha < fecha_minima:
            fecha_minima = self.instance.fecha
        self.fields["fecha"].widget.attrs["min"] = fecha_minima.isoformat()
        self.fields["hora_inicio"].required = False
        self.fields["hora_fin"].required = False

    def clean(self):
        datos = super().clean()
        fecha = datos.get("fecha")
        todo_el_dia = datos.get("todo_el_dia")
        hora_inicio = datos.get("hora_inicio")
        hora_fin = datos.get("hora_fin")

        if fecha and fecha < timezone.localdate() and (
            not self.instance.pk or fecha != self.instance.fecha
        ):
            self.add_error("fecha", "La fecha no puede estar en el pasado.")

        if todo_el_dia:
            datos["hora_inicio"] = None
            datos["hora_fin"] = None
        else:
            if not hora_inicio:
                self.add_error(
                    "hora_inicio",
                    "Indica la hora de inicio del bloqueo.",
                )
            if not hora_fin:
                self.add_error(
                    "hora_fin",
                    "Indica la hora de término del bloqueo.",
                )
            if hora_inicio and hora_fin and hora_fin <= hora_inicio:
                self.add_error(
                    "hora_fin",
                    "La hora de término debe ser posterior al inicio.",
                )

        if fecha and fecha >= timezone.localdate():
            bloqueos = BloqueoHorario.objects.filter(fecha=fecha)

            if self.instance.pk:
                bloqueos = bloqueos.exclude(pk=self.instance.pk)

            if todo_el_dia:
                if bloqueos.exists():
                    self.add_error(
                        "fecha",
                        "Ya existen bloqueos para esta fecha. Edítalos o elimínalos primero.",
                    )
            elif hora_inicio and hora_fin and hora_fin > hora_inicio:
                hay_bloqueo_completo = bloqueos.filter(
                    todo_el_dia=True
                ).exists()
                hay_cruce = bloqueos.filter(
                    todo_el_dia=False,
                    hora_inicio__lt=hora_fin,
                    hora_fin__gt=hora_inicio,
                ).exists()

                if hay_bloqueo_completo or hay_cruce:
                    self.add_error(
                        "hora_inicio",
                        "Este tramo se cruza con otro bloqueo de la fecha.",
                    )

        return datos
