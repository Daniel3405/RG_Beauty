from datetime import datetime, time, timedelta

from django.utils import timezone

from .models import BloqueoHorario, Reserva


DIAS_ATENCION_POR_DEFECTO = (0, 1, 2, 3, 4)
HORA_APERTURA_POR_DEFECTO = time(8, 0)
HORA_CIERRE_POR_DEFECTO = time(19, 0)
INTERVALO_POR_DEFECTO_MINUTOS = 15


def calcular_horarios_disponibles(fecha, duracion_minutos):
    if (
        duracion_minutos <= 0
        or fecha.weekday() not in DIAS_ATENCION_POR_DEFECTO
    ):
        return []

    bloqueos = BloqueoHorario.objects.filter(fecha=fecha)
    if bloqueos.filter(todo_el_dia=True).exists():
        return []

    tramos_bloqueados = list(
        bloqueos.filter(todo_el_dia=False).values_list(
            "hora_inicio",
            "hora_fin",
        )
    )
    horas_reservadas = set(
        Reserva.objects.filter(fecha=fecha).values_list("hora", flat=True)
    )
    ahora = (
        timezone.localtime().time().replace(second=0, microsecond=0)
        if fecha == timezone.localdate()
        else None
    )

    disponibles = set()
    cierre = datetime.combine(fecha, HORA_CIERRE_POR_DEFECTO)
    paso = timedelta(minutes=INTERVALO_POR_DEFECTO_MINUTOS)
    duracion = timedelta(minutes=duracion_minutos)
    inicio = datetime.combine(fecha, HORA_APERTURA_POR_DEFECTO)

    while inicio + duracion <= cierre:
        hora = inicio.time()
        fin_cita = inicio + duracion
        se_cruza_con_bloqueo = any(
            inicio < datetime.combine(fecha, hora_fin)
            and fin_cita > datetime.combine(fecha, hora_inicio)
            for hora_inicio, hora_fin in tramos_bloqueados
        )

        if (
            hora not in horas_reservadas
            and (ahora is None or hora > ahora)
            and not se_cruza_con_bloqueo
        ):
            disponibles.add(hora)

        inicio += paso

    return sorted(disponibles)
