from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator

class Reserva(models.Model):
    ESTADOS = [
        ("pendiente", "Pendiente de abono"),
        ("confirmada", "Confirmada"),
        ("rechazada", "Rechazada"),
    ]

    cliente = models.CharField(max_length=120)
    correo = models.EmailField()
    telefono = models.CharField(max_length=30)

    servicio = models.CharField(max_length=120)
    valor_servicio = models.PositiveIntegerField()
    fecha = models.DateField()
    hora = models.TimeField()

    monto_abono = models.PositiveIntegerField()
    estado = models.CharField(
        max_length=12,
        choices=ESTADOS,
        default="pendiente",
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["fecha", "hora"],
                name="reserva_fecha_hora_unica",
            )
        ]

    def __str__(self):
        return f"{self.servicio} — {self.fecha} {self.hora}"

class ConfiguracionPago(models.Model):

    # Se conserva el campo anterior para no eliminar
    # información existente de la configuración.
    monto_abono = models.PositiveIntegerField(
        default=0,
        verbose_name="Monto fijo anterior",
        editable=False,
    )

    porcentaje_abono = models.PositiveSmallIntegerField(
        default=30,
        validators=[
            MinValueValidator(1),
            MaxValueValidator(100),
        ],
        verbose_name="Porcentaje del abono",
    )

    forma_pago = models.CharField(
        max_length=60,
        blank=True,
        verbose_name="Forma de pago",
    )

    instrucciones = models.TextField(
        blank=True,
        verbose_name="Instrucciones de pago",
    )

    class Meta:
        verbose_name = "Configuración del pago"
        verbose_name_plural = "Configuración del pago"
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(porcentaje_abono__gte=1)
                    & models.Q(porcentaje_abono__lte=100)
                ),
                name="config_pago_porcentaje_1_100",
            )
        ]

    def __str__(self):
        return "Configuración del pago RG Beauty"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)
    def __str__(self):
        return "Configuración del pago RG Beauty"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)
    class Meta:
        verbose_name = "Configuración del pago"
        verbose_name_plural = "Configuración del pago"

    def __str__(self):
        return "Configuración del pago RG Beauty"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)


class PerfilCliente(models.Model):
    usuario = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="perfil_cliente",
    )
    telefono = models.CharField(max_length=30)

    def __str__(self):
        return f"Perfil de {self.usuario.get_full_name() or self.usuario.email}"
    
class Servicio(models.Model):
    nombre = models.CharField(
        max_length=120,
        unique=True,
        verbose_name="Nombre del servicio",
    )
    precio = models.PositiveIntegerField(
        verbose_name="Precio",
    )
    duracion_minutos = models.PositiveIntegerField(
        verbose_name="Duración en minutos",
    )
    imagen = models.CharField(
        max_length=255,
        blank=True,
        verbose_name="Imagen",
        help_text="Nombre del archivo ubicado en static/inicio/img/",
    )
    activo = models.BooleanField(default=True)
    orden = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["orden", "nombre"]
        verbose_name = "Servicio"
        verbose_name_plural = "Servicios"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(duracion_minutos__gt=0),
                name="servicio_duracion_positiva",
            ),
        ]

    def __str__(self):
        return self.nombre


class HorarioAtencion(models.Model):
    DIAS_SEMANA = [
        (0, "Lunes"),
        (1, "Martes"),
        (2, "Miércoles"),
        (3, "Jueves"),
        (4, "Viernes"),
        (5, "Sábado"),
        (6, "Domingo"),
    ]

    INTERVALOS = [
        (5, "5 minutos"),
        (10, "10 minutos"),
        (15, "15 minutos"),
        (20, "20 minutos"),
        (30, "30 minutos"),
        (45, "45 minutos"),
        (60, "60 minutos"),
    ]

    dia_semana = models.PositiveSmallIntegerField(
        choices=DIAS_SEMANA,
        verbose_name="Día de atención",
    )
    hora_apertura = models.TimeField(
        verbose_name="Hora de apertura",
    )
    hora_cierre = models.TimeField(
        verbose_name="Hora de cierre",
    )
    intervalo_minutos = models.PositiveSmallIntegerField(
        choices=INTERVALOS,
        default=15,
        verbose_name="Intervalo entre horarios",
    )
    activo = models.BooleanField(default=True)

    class Meta:
        ordering = ["dia_semana", "hora_apertura"]
        verbose_name = "Horario de atención"
        verbose_name_plural = "Horarios de atención"
        constraints = [
            models.UniqueConstraint(
                fields=["dia_semana", "hora_apertura"],
                name="horario_dia_apertura_unico",
            ),
            models.CheckConstraint(
                condition=models.Q(hora_cierre__gt=models.F("hora_apertura")),
                name="horario_cierre_despues_apertura",
            ),
            models.CheckConstraint(
                condition=models.Q(
                    intervalo_minutos__in=[5, 10, 15, 20, 30, 45, 60]
                ),
                name="horario_intervalo_valido",
            ),
        ]

    def __str__(self):
        return (
            f"{self.get_dia_semana_display()}: "
            f"{self.hora_apertura.strftime('%H:%M')} - "
            f"{self.hora_cierre.strftime('%H:%M')}"
        )


class BloqueoHorario(models.Model):
    fecha = models.DateField(
        db_index=True,
        verbose_name="Fecha",
    )
    todo_el_dia = models.BooleanField(
        default=False,
        verbose_name="Bloquear todo el día",
    )
    hora_inicio = models.TimeField(
        null=True,
        blank=True,
        verbose_name="Desde",
    )
    hora_fin = models.TimeField(
        null=True,
        blank=True,
        verbose_name="Hasta",
    )
    motivo = models.CharField(
        max_length=120,
        blank=True,
        verbose_name="Motivo",
    )

    class Meta:
        ordering = ["fecha", "todo_el_dia", "hora_inicio"]
        verbose_name = "Bloqueo de agenda"
        verbose_name_plural = "Bloqueos de agenda"
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(
                        todo_el_dia=True,
                        hora_inicio__isnull=True,
                        hora_fin__isnull=True,
                    )
                    | models.Q(
                        todo_el_dia=False,
                        hora_inicio__isnull=False,
                        hora_fin__isnull=False,
                        hora_fin__gt=models.F("hora_inicio"),
                    )
                ),
                name="bloqueo_horario_intervalo_valido",
            )
        ]

    def __str__(self):
        if self.todo_el_dia:
            horario = "todo el día"
        else:
            horario = (
                f"{self.hora_inicio.strftime('%H:%M')} - "
                f"{self.hora_fin.strftime('%H:%M')}"
            )
        return f"{self.fecha:%d/%m/%Y} ({horario})"
