from datetime import date, time

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.shortcuts import redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from django.contrib.auth.models import User
from .forms import InicioSesionForm, RegistroClienteForm
from .models import ConfiguracionPago, Reserva

def inicio(request):
    return render(request, 'inicio/inicio.html')

def servicios(request):
    return render(request, 'inicio/index.html')

def sobreNosotros(request):
    return render(request, 'inicio/sobre_nosotros.html')

@login_required(login_url="iniciar_sesion")
def MiCuenta(request):
    nombre_cliente = request.user.get_full_name().strip() or request.user.email
    iniciales = "".join(
        palabra[0] for palabra in nombre_cliente.split()[:2]
    ).upper()

    return render(
        request,
        "inicio/mi_cuenta.html",
        {
            "nombre_cliente": nombre_cliente,
            "iniciales_cliente": iniciales or nombre_cliente[:2].upper(),
            "perfil_cliente": getattr(request.user, "perfil_cliente", None),
            "reservas": Reserva.objects.filter(
                correo__iexact=request.user.email
            ).order_by("fecha", "hora"),
        },
    )



def iniciar_sesion(request):
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect("panel_administracion")
        return redirect("mi_cuenta")

    form = InicioSesionForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        correo = form.cleaned_data["correo"].strip().lower()
        password = form.cleaned_data["password"]

        usuario = None

        # Buscar cuentas utilizando el correo electrónico
        cuentas = User.objects.filter(email__iexact=correo)

        # Comprobar la contraseña de cada cuenta encontrada
        for cuenta in cuentas:
            usuario = authenticate(
                request,
                username=cuenta.username,
                password=password,
            )

            if usuario is not None:
                break

        if usuario is None:
            form.add_error(
                None,
                "El correo o la contraseña no son correctos."
            )
        else:
            login(request, usuario)

            destino = request.POST.get("next", "")

            if url_has_allowed_host_and_scheme(
                destino,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(destino)

            if usuario.is_staff:
                return redirect("panel_administracion")

            return redirect("mi_cuenta")

    return render(
        request,
        "inicio/iniciar_sesion.html",
        {"form": form},
    )



def registrarse(request):
    if request.user.is_authenticated:
        return redirect("inicio")

    form = RegistroClienteForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                usuario = form.save()
        except IntegrityError:
            form.add_error("correo", "Ya existe una cuenta con este correo.")
        else:
            login(request, usuario)
            return redirect("mi_cuenta")

    return render(request, "inicio/registrarse.html", {"form": form})


@require_POST
def cerrar_sesion(request):
    logout(request)
    return redirect("inicio")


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
    usuario_autenticado = request.user.is_authenticated
    perfil_cliente = (
        getattr(request.user, "perfil_cliente", None)
        if usuario_autenticado
        else None
    )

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
        "usuario_autenticado": usuario_autenticado,
        "telefono_de_cuenta": perfil_cliente is not None,
    }

    if usuario_autenticado:
        contexto.update(
            {
                "cliente": request.user.get_full_name().strip() or request.user.email,
                "correo": request.user.email,
                "telefono": (
                    perfil_cliente.telefono
                    if perfil_cliente
                    else request.POST.get("telefono", "").strip()
                ),
            }
        )
    else:
        contexto.update(
            {
                "cliente": request.POST.get("cliente", "").strip(),
                "correo": request.POST.get("correo", "").strip(),
                "telefono": request.POST.get("telefono", "").strip(),
            }
        )

    if request.method == "GET":
        return render(request, "inicio/agendar.html", contexto)

    datos = request.POST
    cliente = contexto["cliente"]
    correo = contexto["correo"]
    telefono = contexto["telefono"]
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
    elif not cliente:
        contexto["error"] = "Escribe tu nombre."
    elif not correo:
        contexto["error"] = "Escribe tu correo."
    elif not telefono:
        contexto["error"] = "Escribe tu teléfono."
    elif not datos.get("acepta_pendiente"):
        contexto["error"] = "Confirma que entiendes que la reserva queda pendiente."
    

    if contexto["error"]:
        contexto["servicio_seleccionado"] = datos.get("servicio", "")
        return render(request, "inicio/agendar.html", contexto)

    try:
        with transaction.atomic():
            reserva = Reserva.objects.create(
                cliente=cliente,
                correo=correo,
                telefono=telefono,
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