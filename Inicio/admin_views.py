
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import render
from django.utils import timezone

from .models import Reserva, ConfiguracionPago


@login_required(login_url="iniciar_sesion")
def panel_administracion(request):

    # Comprobar que el usuario tenga permisos de administrador
    if not request.user.is_staff:
        return HttpResponseForbidden(
            "No tienes permisos para acceder a esta sección."
        )

    # Consultar todas las reservas
    reservas = Reserva.objects.all()

    # Obtener la fecha actual
    hoy = timezone.localdate()

    # Calcular indicadores
    total_reservas = reservas.count()

    reservas_pendientes = reservas.filter(
        estado="pendiente"
    ).count()

    reservas_confirmadas = reservas.filter(
        estado="confirmada"
    ).count()

    reservas_rechazadas = reservas.filter(
        estado="rechazada"
    ).count()

    reservas_hoy = reservas.filter(
        fecha=hoy
    ).count()

    # Obtener las últimas reservas registradas
    ultimas_reservas = reservas.order_by(
        "-fecha_creacion"
    )[:8]

    # Obtener configuración de pagos
    configuracion_pago = ConfiguracionPago.objects.first()

    contexto = {
        "total_reservas": total_reservas,
        "reservas_pendientes": reservas_pendientes,
        "reservas_confirmadas": reservas_confirmadas,
        "reservas_rechazadas": reservas_rechazadas,
        "reservas_hoy": reservas_hoy,
        "ultimas_reservas": ultimas_reservas,
        "configuracion_pago": configuracion_pago,
    }

    return render(
        request,
        "administracion/dashboard.html",
        contexto
    )
