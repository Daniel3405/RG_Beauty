
from django import forms
from .models import Servicio, HorarioAtencion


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
