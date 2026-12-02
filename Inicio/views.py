from datetime import date, time

from django.db import IntegrityError, transaction
from django.shortcuts import render
from django.utils import timezone

from .models import ConfiguracionPago, Reserva

def inicio(request):
    return render(request, 'inicio/inicio.html')

def servicios(request):
    return render(request, 'inicio/index.html')

def sobreNosotros(request):
    return render(request, 'inicio/sobre_nosotros.html')

def MiCuenta(request):
    return render(request, 'inicio/mi_cuenta.html')

SERVICIOS_AGENDABLES = [
    ("Spa capilar · peinado", 49990, "1 h 40 min"),
    ("Corte de cabello hombre", 16990, "45 min"),
    ("Corte de cabello mujer", 24990, "1 h"),
    ("Corte de cabello niños", 14990, "1 h"),
    ("Brushing", 19990, "45 min"),
    ("Maquillaje", 34990, "1 h"),
    ("Crecimiento", 44990, "1 h"),
    ("Baño de color", 49990, "2 h"),
    ("Moroccan oil hidratante", 29990, "1 h 30 min"),
    ("Plástica capilar", 79990, "2 h"),
    ("Alisado Inoar", 69990, "3 h"),
    ("Masaje de relajación corporal", 29990, "1 h"),
    ("Mentón", 3990, "15 min"),
    ("Bozo", 4990, "20 min"),
    ("Perfilado de cejas", 9990, "30 min"),
    ("Lifting de pestañas", 22990, "1 h 30 min"),
    ("Manicure tradicional", 15990, "1 h"),
    ("Retiro de esmalte permanente", 4990, "30 min"),
]
def agendar(request):
    configuracion = ConfiguracionPago.objects.first()

    imagenes = [
        "photo-1560066984-138dadb4c035.avif",
        "photo-1521590832167-7bcbfaa6381f.avif",
        "photo-1562322140-8baeececf3df.avif",
        "photo-1760895535234-2c39c57cf187.jpg",
    ]

    servicios_visuales = [
        {
            "nombre": nombre,
            "precio": precio,
            "duracion": duracion,
            "imagen": imagenes[indice % len(imagenes)],
        }
        for indice, (nombre, precio, duracion)
        in enumerate(SERVICIOS_AGENDABLES)
    ]

    contexto = {
        "servicios": SERVICIOS_AGENDABLES,
        "servicios_visuales": servicios_visuales,
        "servicio_seleccionado": request.GET.get("servicio", ""),
        "configuracion": configuracion,
        "error": "",
    }

    if request.method == "GET":
        return render(request, "inicio/agendar.html", contexto)

    datos = request.POST
    servicio = next(
        (item for item in SERVICIOS_AGENDABLES if item[0] == datos.get("servicio")),
        None,
    )

    try:
        fecha_reserva = date.fromisoformat(datos.get("fecha", ""))
        hora_reserva = time.fromisoformat(datos.get("hora", ""))
    except ValueError:
        fecha_reserva = None
        hora_reserva = None

    if not servicio:
        contexto["error"] = "Selecciona un servicio válido."
    elif not fecha_reserva or not hora_reserva:
        contexto["error"] = "Revisa la fecha y el horario."
    elif fecha_reserva < timezone.localdate():
        contexto["error"] = "La fecha debe ser hoy o posterior."
    elif not datos.get("cliente", "").strip():
        contexto["error"] = "Escribe tu nombre."
    elif not datos.get("correo", "").strip():
        contexto["error"] = "Escribe tu correo."
    elif not datos.get("telefono", "").strip():
        contexto["error"] = "Escribe tu teléfono."
    elif not datos.get("acepta_pendiente"):
        contexto["error"] = "Confirma que entiendes que la reserva queda pendiente."
    

    if contexto["error"]:
        contexto["servicio_seleccionado"] = datos.get("servicio", "")
        return render(request, "inicio/agendar.html", contexto)

    try:
        with transaction.atomic():
            reserva = Reserva.objects.create(
                cliente=datos["cliente"].strip(),
                correo=datos["correo"].strip(),
                telefono=datos["telefono"].strip(),
                servicio=servicio[0],
                valor_servicio=servicio[1],
                fecha=fecha_reserva,
                hora=hora_reserva,
               monto_abono=configuracion.monto_abono if configuracion else 0,
            )
    except IntegrityError:
        contexto["error"] = "Ese horario acaba de ocuparse. Elige otro."
        contexto["servicio_seleccionado"] = datos.get("servicio", "")
        return render(request, "inicio/agendar.html", contexto)

    return render(
        request,
        "inicio/reserva_recibida.html",
        {"reserva": reserva},
    )