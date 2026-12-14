from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.views.decorators.http import require_POST
from datetime import timedelta
from .models import (
    Reserva,
    ConfiguracionPago,
    PerfilCliente,
    Servicio,
    HorarioAtencion,
    BloqueoHorario,
)
from .admin_forms import (
    BloqueoHorarioForm,
    HorarioAtencionForm,
    ServicioForm,
)
from django.db.models import Count, IntegerField, OuterRef, Subquery, Value
from django.db.models.functions import Coalesce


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


# ==========================================
# GESTIÓN DE CLIENTES
# ==========================================

@login_required(login_url="iniciar_sesion")
def gestion_clientes(request):

    if not request.user.is_staff:
        return HttpResponseForbidden(
            "No tienes permisos para acceder a esta sección."
        )

    # Contar las reservas realizadas por cada cliente.
    reservas_por_cliente = (
        Reserva.objects.filter(
            correo__iexact=OuterRef("usuario__email")
        )
        .order_by()
        .values("correo")
        .annotate(total=Count("id"))
        .values("total")[:1]
    )

    # Consultar los perfiles de clientes.
    clientes = (
        PerfilCliente.objects
        .select_related("usuario")
        .annotate(
            total_reservas=Coalesce(
                Subquery(
                    reservas_por_cliente,
                    output_field=IntegerField()
                ),
                Value(0)
            )
        )
        .order_by("usuario__first_name")
    )

    # Búsqueda.
    busqueda = request.GET.get("q", "").strip()

    if busqueda:
        clientes = clientes.filter(
            Q(usuario__first_name__icontains=busqueda) |
            Q(usuario__email__icontains=busqueda) |
            Q(telefono__icontains=busqueda)
        )

    # Filtro por estado de cuenta.
    estado = request.GET.get("estado", "")

    if estado == "activo":
        clientes = clientes.filter(usuario__is_active=True)

    elif estado == "inactivo":
        clientes = clientes.filter(usuario__is_active=False)

    contexto = {
        "clientes": clientes,
        "busqueda": busqueda,
        "estado_seleccionado": estado,
        "total_clientes": clientes.count(),
    }

    return render(
        request,
        "administracion/clientes.html",
        contexto
    )

# ==========================================
# GESTIÓN DE ABONOS Y PAGOS
# ==========================================

@login_required(login_url="iniciar_sesion")
def gestion_abonos(request):

    if not request.user.is_staff:
        return HttpResponseForbidden(
            "No tienes permisos para acceder a esta sección."
        )

    # Obtener configuración existente
    configuracion_pago = ConfiguracionPago.objects.first()

    # Guardar configuración mediante POST
    if request.method == "POST":

        monto = request.POST.get("monto_abono", "").strip()
        forma_pago = request.POST.get("forma_pago", "").strip()
        instrucciones = request.POST.get("instrucciones", "").strip()

        try:
            monto_validado = int(monto)

            if monto_validado < 0:
                raise ValueError

            if len(forma_pago) > 60:
                raise ValueError

        except (ValueError, TypeError):
            messages.error(
                request,
                "Ingresa un monto válido y una forma de pago de máximo 60 caracteres."
            )
        else:
            if configuracion_pago is None:
                configuracion_pago = ConfiguracionPago()

            configuracion_pago.monto_abono = monto_validado
            configuracion_pago.forma_pago = forma_pago
            configuracion_pago.instrucciones = instrucciones

            configuracion_pago.save()

            messages.success(
                request,
                "La configuración de pagos se actualizó correctamente."
            )

            return redirect("gestion_abonos")

    # Consultar reservas
    reservas = Reserva.objects.all().order_by("-fecha", "-hora")

    # Búsqueda
    busqueda = request.GET.get("q", "").strip()

    if busqueda:
        reservas = reservas.filter(
            Q(cliente__icontains=busqueda) |
            Q(correo__icontains=busqueda) |
            Q(telefono__icontains=busqueda) |
            Q(servicio__icontains=busqueda)
        )

    # Filtro por estado
    estado = request.GET.get("estado", "")
    estados_validos = dict(Reserva.ESTADOS)

    if estado in estados_validos:
        reservas = reservas.filter(estado=estado)
    else:
        estado = ""

    contexto = {
        "configuracion_pago": configuracion_pago,
        "reservas": reservas,
        "busqueda": busqueda,
        "estado_seleccionado": estado,
        "estados": Reserva.ESTADOS,
        "total_abonos_pendientes": Reserva.objects.filter(
            estado="pendiente"
        ).count(),
        "total_reservas": reservas.count(),
    }

    return render(
        request,
        "administracion/abonos.html",
        contexto
    )

# ==========================================
# CENTRO DE NOTIFICACIONES
# ==========================================

@login_required(login_url="iniciar_sesion")
def gestion_notificaciones(request):

    if not request.user.is_staff:
        return HttpResponseForbidden(
            "No tienes permisos para acceder a esta sección."
        )

    # Consultar reservas reales
    reservas = Reserva.objects.all().order_by("-fecha_creacion")

    # Filtro por estado
    estado = request.GET.get("estado", "").strip()
    estados_validos = dict(Reserva.ESTADOS)

    if estado in estados_validos:
        reservas = reservas.filter(estado=estado)
    else:
        estado = ""

    # Búsqueda
    busqueda = request.GET.get("q", "").strip()

    if busqueda:
        reservas = reservas.filter(
            Q(cliente__icontains=busqueda) |
            Q(correo__icontains=busqueda) |
            Q(telefono__icontains=busqueda) |
            Q(servicio__icontains=busqueda)
        )

    contexto = {
        "reservas": reservas[:30],
        "total_notificaciones": reservas.count(),
        "pendientes": Reserva.objects.filter(
            estado="pendiente"
        ).count(),
        "confirmadas": Reserva.objects.filter(
            estado="confirmada"
        ).count(),
        "rechazadas": Reserva.objects.filter(
            estado="rechazada"
        ).count(),
        "estados": Reserva.ESTADOS,
        "estado_seleccionado": estado,
        "busqueda": busqueda,
    }

    return render(
        request,
        "administracion/notificaciones.html",
        contexto
    )

# ==========================================
# GESTIÓN DE SERVICIOS
# ==========================================

@login_required(login_url="iniciar_sesion")
def gestion_servicios(request):

    if not request.user.is_staff:
        return HttpResponseForbidden(
            "No tienes permisos para acceder a esta sección."
        )

    servicios = Servicio.objects.all()

    busqueda = request.GET.get("q", "").strip()
    estado = request.GET.get("estado", "").strip()

    if busqueda:
        servicios = servicios.filter(
            Q(nombre__icontains=busqueda)
        )

    if estado == "activo":
        servicios = servicios.filter(activo=True)

    elif estado == "inactivo":
        servicios = servicios.filter(activo=False)

    elif estado != "":
        estado = ""

    servicios = servicios.order_by("orden", "nombre")

    contexto = {
        "servicios": servicios,
        "busqueda": busqueda,
        "estado_seleccionado": estado,
        "total_servicios": Servicio.objects.count(),
        "servicios_activos": Servicio.objects.filter(
            activo=True
        ).count(),
        "servicios_inactivos": Servicio.objects.filter(
            activo=False
        ).count(),
    }

    return render(
        request,
        "administracion/servicios.html",
        contexto,
    )


@login_required(login_url="iniciar_sesion")
def crear_servicio(request):

    if not request.user.is_staff:
        return HttpResponseForbidden(
            "No tienes permisos para realizar esta acción."
        )

    form = ServicioForm(request.POST or None)

    if request.method == "POST" and form.is_valid():

        servicio = form.save()

        messages.success(
            request,
            f"El servicio '{servicio.nombre}' se creó correctamente."
        )

        return redirect("gestion_servicios")

    return render(
        request,
        "administracion/servicio_form.html",
        {
            "form": form,
            "titulo": "Agregar servicio",
            "texto_boton": "Guardar servicio",
        },
    )


@login_required(login_url="iniciar_sesion")
def editar_servicio(request, servicio_id):

    if not request.user.is_staff:
        return HttpResponseForbidden(
            "No tienes permisos para realizar esta acción."
        )

    servicio = get_object_or_404(
        Servicio,
        id=servicio_id,
    )

    form = ServicioForm(
        request.POST or None,
        instance=servicio,
    )

    if request.method == "POST" and form.is_valid():

        servicio = form.save()

        messages.success(
            request,
            f"El servicio '{servicio.nombre}' se actualizó correctamente."
        )

        return redirect("gestion_servicios")

    return render(
        request,
        "administracion/servicio_form.html",
        {
            "form": form,
            "servicio": servicio,
            "titulo": "Editar servicio",
            "texto_boton": "Guardar cambios",
        },
    )


@login_required(login_url="iniciar_sesion")
@require_POST
def cambiar_estado_servicio(request, servicio_id):

    if not request.user.is_staff:
        return HttpResponseForbidden(
            "No tienes permisos para realizar esta acción."
        )

    servicio = get_object_or_404(
        Servicio,
        id=servicio_id,
    )

    servicio.activo = not servicio.activo

    servicio.save(update_fields=["activo"])

    if servicio.activo:
        messages.success(
            request,
            f"El servicio '{servicio.nombre}' está activo."
        )
    else:
        messages.success(
            request,
            f"El servicio '{servicio.nombre}' fue desactivado."
        )

    return redirect("gestion_servicios")


# ==========================================
# GESTIÓN DE HORARIOS DE ATENCIÓN
# ==========================================

@login_required(login_url="iniciar_sesion")
def gestion_horarios(request):

    if not request.user.is_staff:
        return HttpResponseForbidden(
            "No tienes permisos para acceder a esta sección."
        )

    bloqueo_en_edicion = None
    if request.method == "POST":
        bloqueo_id = request.POST.get("bloqueo_id", "").strip()
        if bloqueo_id:
            bloqueo_en_edicion = get_object_or_404(
                BloqueoHorario,
                pk=bloqueo_id,
            )

        form_bloqueo = BloqueoHorarioForm(
            request.POST,
            instance=bloqueo_en_edicion,
        )

        if form_bloqueo.is_valid():
            bloqueo = form_bloqueo.save()
            messages.success(
                request,
                f"Se guardó el bloqueo del {bloqueo.fecha:%d/%m/%Y}.",
            )
            return redirect("gestion_horarios")
    else:
        bloqueo_id = request.GET.get("editar_bloqueo", "").strip()
        if bloqueo_id:
            bloqueo_en_edicion = get_object_or_404(
                BloqueoHorario,
                pk=bloqueo_id,
            )
            form_bloqueo = BloqueoHorarioForm(instance=bloqueo_en_edicion)
        else:
            form_bloqueo = BloqueoHorarioForm()

    contexto = {
        "bloqueos_agenda": BloqueoHorario.objects.all(),
        "form_bloqueo": form_bloqueo,
        "bloqueo_en_edicion": bloqueo_en_edicion,
    }

    return render(
        request,
        "administracion/horarios.html",
        contexto,
    )


@login_required(login_url="iniciar_sesion")
@require_POST
def eliminar_bloqueo_horario(request, bloqueo_id):
    if not request.user.is_staff:
        return HttpResponseForbidden(
            "No tienes permisos para realizar esta acción."
        )

    bloqueo = get_object_or_404(BloqueoHorario, pk=bloqueo_id)
    bloqueo.delete()
    messages.success(request, "Se eliminó el bloqueo de la agenda.")
    return redirect("gestion_horarios")


@login_required(login_url="iniciar_sesion")
def crear_horario(request):

    if not request.user.is_staff:
        return HttpResponseForbidden(
            "No tienes permisos para realizar esta acción."
        )

    form = HorarioAtencionForm(request.POST or None)

    if request.method == "POST" and form.is_valid():

        horario = form.save()

        messages.success(
            request,
            f"Se creó el horario de {horario.get_dia_semana_display()}."
        )

        return redirect("gestion_horarios")

    return render(
        request,
        "administracion/horario_form.html",
        {
            "form": form,
            "titulo": "Agregar horario",
            "texto_boton": "Guardar horario",
        },
    )


@login_required(login_url="iniciar_sesion")
def editar_horario(request, horario_id):

    if not request.user.is_staff:
        return HttpResponseForbidden(
            "No tienes permisos para realizar esta acción."
        )

    horario = get_object_or_404(
        HorarioAtencion,
        id=horario_id,
    )

    form = HorarioAtencionForm(
        request.POST or None,
        instance=horario,
    )

    if request.method == "POST" and form.is_valid():

        horario = form.save()

        messages.success(
            request,
            "El horario se actualizó correctamente."
        )

        return redirect("gestion_horarios")

    return render(
        request,
        "administracion/horario_form.html",
        {
            "form": form,
            "horario": horario,
            "titulo": "Editar horario",
            "texto_boton": "Guardar cambios",
        },
    )

# ==========================================
# ACTIVAR Y DESACTIVAR HORARIOS
# ==========================================

@login_required(login_url="iniciar_sesion")
@require_POST
def cambiar_estado_horario(request, horario_id):

    if not request.user.is_staff:
        return HttpResponseForbidden(
            "No tienes permisos para realizar esta acción."
        )

    horario = get_object_or_404(
        HorarioAtencion,
        id=horario_id,
    )

    horario.activo = not horario.activo
    horario.save(update_fields=["activo"])

    if horario.activo:
        messages.success(
            request,
            "El bloque horario fue activado correctamente."
        )
    else:
        messages.success(
            request,
            "El bloque horario fue desactivado correctamente."
        )

    return redirect("gestion_horarios")
