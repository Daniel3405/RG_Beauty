
from datetime import datetime, timedelta

from django.utils import timezone

from .models import (
    BloqueoHorario,
    HorarioAtencion,
    Reserva,
    Servicio,
)


def calcular_horarios_disponibles(fecha, duracion_minutos):
    """
    Calcula los horarios disponibles considerando:
    - Los horarios de atención configurados.
    - La duración del servicio solicitado.
    - Las reservas existentes y sus duraciones.
    - Los bloqueos de días y tramos horarios.
    - La hora actual cuando se reserva para hoy.
    """

    if duracion_minutos <= 0:
        return []

    # Obtener los horarios activos del día seleccionado.
    horarios_atencion = list(
        HorarioAtencion.objects.filter(
            dia_semana=fecha.weekday(),
            activo=True,
        ).order_by("hora_apertura")
    )

    if not horarios_atencion:
        return []

    # Comprobar bloqueos de agenda.
    bloqueos = BloqueoHorario.objects.filter(fecha=fecha)

    if bloqueos.filter(todo_el_dia=True).exists():
        return []

    tramos_bloqueados = list(
        bloqueos.filter(todo_el_dia=False).values_list(
            "hora_inicio",
            "hora_fin",
        )
    )

    # Obtener reservas que todavía ocupan la agenda.
    reservas = list(
        Reserva.objects.filter(fecha=fecha).exclude(
            estado="rechazada"
        )
    )

    # Recuperar duración de los servicios reservados.
    nombres_servicios = {
        reserva.servicio for reserva in reservas
    }

    duraciones_servicios = dict(
        Servicio.objects.filter(
            nombre__in=nombres_servicios
        ).values_list(
            "nombre",
            "duracion_minutos",
        )
    )

    intervalos_reservados = []

    for reserva in reservas:
        inicio_reserva = datetime.combine(
            fecha,
            reserva.hora,
        )

        duracion_reserva = duraciones_servicios.get(
            reserva.servicio
        )

        if duracion_reserva is None:
            # Si el servicio ya no existe, bloquear el resto
            # de la jornada para evitar una reserva superpuesta.
            cierre_maximo = max(
                horario.hora_cierre
                for horario in horarios_atencion
            )

            fin_reserva = datetime.combine(
                fecha,
                cierre_maximo,
            )
        else:
            fin_reserva = inicio_reserva + timedelta(
                minutes=max(duracion_reserva, 1)
            )

        intervalos_reservados.append(
            (inicio_reserva, fin_reserva)
        )

    # Obtener la hora actual para el día de hoy.
    ahora = None

    if fecha == timezone.localdate():
        ahora = timezone.localtime().replace(
            tzinfo=None,
            second=0,
            microsecond=0,
        )

    disponibles = set()
    duracion = timedelta(minutes=duracion_minutos)

    # Generar horarios según la configuración de cada jornada.
    for horario in horarios_atencion:
        inicio_jornada = datetime.combine(
            fecha,
            horario.hora_apertura,
        )

        cierre_jornada = datetime.combine(
            fecha,
            horario.hora_cierre,
        )

        # Evitar intervalos inválidos.
        if horario.intervalo_minutos <= 0:
            continue

        intervalo = timedelta(
            minutes=horario.intervalo_minutos
        )

        inicio = inicio_jornada

        while inicio + duracion <= cierre_jornada:
            fin_cita = inicio + duracion

            # Comprobar cruces con otras reservas.
            se_cruza_con_reserva = any(
                inicio < fin_reserva
                and fin_cita > inicio_reserva
                for inicio_reserva, fin_reserva
                in intervalos_reservados
            )

            # Comprobar cruces con bloqueos parciales.
            se_cruza_con_bloqueo = any(
                inicio < datetime.combine(fecha, hora_fin)
                and fin_cita > datetime.combine(fecha, hora_inicio)
                for hora_inicio, hora_fin in tramos_bloqueados
            )

            # No permitir horarios anteriores a la hora actual.
            es_futuro = ahora is None or inicio > ahora

            if (
                es_futuro
                and not se_cruza_con_reserva
                and not se_cruza_con_bloqueo
            ):
                disponibles.add(inicio.time())

            inicio += intervalo

    return sorted(disponibles)
