from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.decorators.http import require_POST
from datetime import timedelta
from .models import Reserva, ConfiguracionPago


# ==========================================
# RESUMEN DEL PANEL ADMINISTRATIVO
# ==========================================

@login_required(login_url="iniciar_sesion")
def panel_administracion(request):

    if not request.user.is_staff:
        return HttpResponseForbidden(
            "No tienes permisos para acceder a esta sección."
        )

    reservas = Reserva.objects.all()
    hoy = timezone.localdate()

    total_reservas = reservas.count()
    reservas_pendientes = reservas.filter(estado="pendiente").count()
    reservas_confirmadas = reservas.filter(estado="confirmada").count()
    reservas_rechazadas = reservas.filter(estado="rechazada").count()
    reservas_hoy = reservas.filter(fecha=hoy).count()

    ultimas_reservas = reservas.order_by("-fecha_creacion")[:8]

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


# ==========================================
# GESTIÓN DE AGENDA
# ==========================================


@login_required(login_url="iniciar_sesion")
def gestion_reservas(request):

    if not request.user.is_staff:
        return HttpResponseForbidden(
            "No tienes permisos para acceder a esta sección."
        )

    hoy = timezone.localdate()

    # Obtener filtros
    busqueda = request.GET.get("q", "").strip()
    estado = request.GET.get("estado", "").strip()
    servicio = request.GET.get("servicio", "").strip()
    vista = request.GET.get("vista", "dia")
    fecha_parametro = request.GET.get("fecha", "")

    # Validar vista
    if vista not in ["dia", "semana", "mes"]:
        vista = "dia"

    # Validar fecha
    fecha_base = parse_date(fecha_parametro) if fecha_parametro else hoy

    if not fecha_base:
        fecha_base = hoy

    # Definir rango de fechas
    if vista == "dia":
        inicio = fecha_base
        fin = inicio + timedelta(days=1)

        fecha_anterior = fecha_base - timedelta(days=1)
        fecha_siguiente = fecha_base + timedelta(days=1)

    elif vista == "semana":
        inicio = fecha_base - timedelta(days=fecha_base.weekday())
        fin = inicio + timedelta(days=7)

        fecha_anterior = fecha_base - timedelta(days=7)
        fecha_siguiente = fecha_base + timedelta(days=7)

    else:
        inicio = fecha_base.replace(day=1)
        fin = (inicio.replace(day=28) + timedelta(days=4)).replace(day=1)

        fecha_anterior = (
            inicio - timedelta(days=1)
        ).replace(day=1)

        fecha_siguiente = fin

    # Consultar reservas dentro del rango
    reservas = Reserva.objects.filter(
        fecha__gte=inicio,
        fecha__lt=fin
    )

    # Buscar por cliente, correo, teléfono o servicio
    if busqueda:
        reservas = reservas.filter(
            Q(cliente__icontains=busqueda) |
            Q(correo__icontains=busqueda) |
            Q(telefono__icontains=busqueda) |
            Q(servicio__icontains=busqueda)
        )

    # Filtrar por estado
    estados_validos = dict(Reserva.ESTADOS)

    if estado in estados_validos:
        reservas = reservas.filter(estado=estado)
    else:
        estado = ""

    # Filtrar por servicio
    servicios_disponibles = (
        Reserva.objects.order_by("servicio")
        .values_list("servicio", flat=True)
        .distinct()
    )

    if servicio in servicios_disponibles:
        reservas = reservas.filter(servicio=servicio)
    else:
        servicio = ""

    reservas = reservas.order_by("fecha", "hora")

    # Seleccionar una reserva para mostrar sus detalles
    seleccion = request.GET.get("seleccion", "")
    reserva_seleccionada = None

    if seleccion.isdigit():
        reserva_seleccionada = reservas.filter(
            id=int(seleccion)
        ).first()

    if reserva_seleccionada is None:
        reserva_seleccionada = reservas.first()

    contexto = {
        "reservas": reservas,
        "estados": Reserva.ESTADOS,
        "busqueda": busqueda,
        "estado_seleccionado": estado,
        "servicio_seleccionado": servicio,
        "servicios_disponibles": servicios_disponibles,
        "vista": vista,
        "fecha_base": fecha_base,
        "fecha_anterior": fecha_anterior,
        "fecha_siguiente": fecha_siguiente,
        "rango_inicio": inicio,
        "rango_fin": fin - timedelta(days=1),
        "total_reservas": reservas.count(),
        "reserva_seleccionada": reserva_seleccionada,
    }

    return render(
        request,
        "administracion/reservas.html",
        contexto
    )


    reservas = Reserva.objects.all().order_by("fecha", "hora")

    # Obtener criterios de búsqueda
    busqueda = request.GET.get("q", "").strip()
    estado = request.GET.get("estado", "").strip()
    fecha = request.GET.get("fecha", "").strip()

    # Buscar por cliente, correo, teléfono o servicio
    if busqueda:
        reservas = reservas.filter(
            Q(cliente__icontains=busqueda) |
            Q(correo__icontains=busqueda) |
            Q(telefono__icontains=busqueda) |
            Q(servicio__icontains=busqueda)
        )

    # Filtrar por estado
    estados_validos = dict(Reserva.ESTADOS)

    if estado in estados_validos:
        reservas = reservas.filter(estado=estado)
    else:
        estado = ""

    # Filtrar por fecha
    if fecha:
        fecha_validada = parse_date(fecha)

        if fecha_validada:
            reservas = reservas.filter(fecha=fecha_validada)
        else:
            fecha = ""

    contexto = {
        "reservas": reservas,
        "estados": Reserva.ESTADOS,
        "busqueda": busqueda,
        "estado_seleccionado": estado,
        "fecha_seleccionada": fecha,
        "total_reservas": reservas.count(),
    }

    return render(
        request,
        "administracion/reservas.html",
        contexto
    )


# ==========================================
# ACTUALIZAR ESTADO DE UNA RESERVA
# ==========================================

@login_required(login_url="iniciar_sesion")
@require_POST
def actualizar_estado_reserva(request, reserva_id):

    if not request.user.is_staff:
        return HttpResponseForbidden(
            "No tienes permisos para realizar esta acción."
        )

    reserva = get_object_or_404(Reserva, id=reserva_id)

    nuevo_estado = request.POST.get("estado", "")
    estados_validos = dict(Reserva.ESTADOS)

    if nuevo_estado not in estados_validos:
        messages.error(
            request,
            "El estado seleccionado no es válido."
        )
        return redirect("gestion_reservas")

    reserva.estado = nuevo_estado
    reserva.save(update_fields=["estado"])

    messages.success(
        request,
        f"Se actualizó la reserva de {reserva.cliente}."
    )

    return redirect("gestion_reservas")
