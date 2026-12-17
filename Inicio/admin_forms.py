from django import forms
from django.utils import timezone

from .models import BloqueoHorario, Servicio, HorarioAtencion


# ==========================================
# FORMULARIO DE SERVICIOS
# ==========================================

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


# ==========================================
# FORMULARIO DE HORARIOS DE ATENCIÓN
# ==========================================

class HorarioAtencionForm(forms.Form):
    """Formulario semanal: permite configurar un horario independiente por día."""

    INTERVALOS = (
        (5, "5 minutos"),
        (10, "10 minutos"),
        (15, "15 minutos"),
        (20, "20 minutos"),
        (30, "30 minutos"),
        (45, "45 minutos"),
        (60, "60 minutos"),
    )

    def __init__(self, *args, horarios_existentes=None, **kwargs):
        super().__init__(*args, **kwargs)

        if horarios_existentes is None:
            horarios_existentes = HorarioAtencion.objects.all()

        self.dias_configuracion = []

        for numero_dia, nombre_dia in HorarioAtencion.DIAS_SEMANA:
            nombre_dia = str(nombre_dia)

            self.fields[f"dia_{numero_dia}"] = forms.BooleanField(
                label=nombre_dia,
                required=False,
                widget=forms.CheckboxInput(attrs={
                    "class": "horario-dia-toggle",
                }),
            )

            self.fields[f"apertura_{numero_dia}"] = forms.TimeField(
                label="Hora de apertura",
                required=False,
                input_formats=["%H:%M"],
                widget=forms.TimeInput(
                    format="%H:%M",
                    attrs={"type": "time"},
                ),
            )

            self.fields[f"cierre_{numero_dia}"] = forms.TimeField(
                label="Hora de cierre",
                required=False,
                input_formats=["%H:%M"],
                widget=forms.TimeInput(
                    format="%H:%M",
                    attrs={"type": "time"},
                ),
            )

            self.fields[f"intervalo_{numero_dia}"] = forms.ChoiceField(
                label="Intervalo entre horarios",
                required=False,
                choices=self.INTERVALOS,
                initial="15",
            )

            # En GET se cargan las configuraciones guardadas.
            # En POST se respetan los valores enviados.
            if not self.is_bound:
                horarios_dia = horarios_existentes.filter(
                    dia_semana=numero_dia
                ).order_by("-activo", "pk")

                horario = horarios_dia.first()

                if horario:
                    self.initial.setdefault(
                        f"dia_{numero_dia}",
                        horario.activo,
                    )

                    self.initial.setdefault(
                        f"apertura_{numero_dia}",
                        horario.hora_apertura,
                    )

                    self.initial.setdefault(
                        f"cierre_{numero_dia}",
                        horario.hora_cierre,
                    )

                    self.initial.setdefault(
                        f"intervalo_{numero_dia}",
                        str(horario.intervalo_minutos),
                    )

                else:
                    self.initial.setdefault(
                        f"dia_{numero_dia}",
                        False,
                    )

                    self.initial.setdefault(
                        f"intervalo_{numero_dia}",
                        "15",
                    )

            self.dias_configuracion.append({
                "numero": numero_dia,
                "nombre": nombre_dia,
                "seleccionado": self[f"dia_{numero_dia}"],
                "apertura": self[f"apertura_{numero_dia}"],
                "cierre": self[f"cierre_{numero_dia}"],
                "intervalo": self[f"intervalo_{numero_dia}"],
            })

    # ======================================
    # VALIDACIONES DE HORARIOS
    # ======================================

    def clean(self):
        datos = super().clean()

        for numero_dia, nombre_dia in HorarioAtencion.DIAS_SEMANA:

            if not datos.get(f"dia_{numero_dia}"):
                continue

            apertura = datos.get(f"apertura_{numero_dia}")
            cierre = datos.get(f"cierre_{numero_dia}")
            intervalo = datos.get(f"intervalo_{numero_dia}")

            if not apertura:
                self.add_error(
                    f"apertura_{numero_dia}",
                    f"Indica la hora de apertura para {nombre_dia}.",
                )

            if not cierre:
                self.add_error(
                    f"cierre_{numero_dia}",
                    f"Indica la hora de cierre para {nombre_dia}.",
                )

            if apertura and cierre and cierre <= apertura:
                self.add_error(
                    f"cierre_{numero_dia}",
                    "La hora de cierre debe ser posterior a la apertura.",
                )

            if not intervalo:
                self.add_error(
                    f"intervalo_{numero_dia}",
                    "Selecciona un intervalo para este día.",
                )

        return datos


# ==========================================
# FORMULARIO DE BLOQUEOS DE AGENDA
# ==========================================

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

        self.fields["fecha"].widget.attrs["min"] = (
            fecha_minima.isoformat()
        )

        self.fields["hora_inicio"].required = False
        self.fields["hora_fin"].required = False

    # ======================================
    # VALIDACIONES DE BLOQUEOS
    # ======================================

    def clean(self):
        datos = super().clean()

        fecha = datos.get("fecha")
        todo_el_dia = datos.get("todo_el_dia")
        hora_inicio = datos.get("hora_inicio")
        hora_fin = datos.get("hora_fin")

        if fecha and fecha < timezone.localdate() and (
            not self.instance.pk or fecha != self.instance.fecha
        ):
            self.add_error(
                "fecha",
                "La fecha no puede estar en el pasado.",
            )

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

            bloqueos = BloqueoHorario.objects.filter(
                fecha=fecha
            )

            if self.instance.pk:
                bloqueos = bloqueos.exclude(
                    pk=self.instance.pk
                )

            if todo_el_dia:

                if bloqueos.exists():
                    self.add_error(
                        "fecha",
                        "Ya existen bloqueos para esta fecha. "
                        "Edítalos o elimínalos primero.",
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