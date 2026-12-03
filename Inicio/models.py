from django.db import models
from django.contrib.auth.models import User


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
    monto_abono = models.PositiveIntegerField(
        default=0,
        verbose_name="Monto del abono",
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