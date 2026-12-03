from django.urls import path
from . import views, admin_views

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("servicios/", views.servicios, name="servicios"),
    path("sobre-nosotros/", views.sobreNosotros, name="sobreNosotros"),
    path("mi-cuenta/", views.MiCuenta, name="mi_cuenta"),
    path("iniciar-sesion/", views.iniciar_sesion, name="iniciar_sesion"),
    path("registrarse/", views.registrarse, name="registrarse"),
    path("cerrar-sesion/", views.cerrar_sesion, name="cerrar_sesion"),
    path("agendar/", views.agendar, name="agendar"),

    path(
        "administracion/",
        admin_views.panel_administracion,
        name="panel_administracion",
    ),
    path(
        "administracion/agenda/",
        admin_views.gestion_reservas,
        name="gestion_reservas",
    ),

    path (
        "administracion/agenda/<int:reserva_id>/estado/",
        admin_views.actualizar_estado_reserva,
        name="actualizar_estado_reserva",
    ),
    path(
        "administracion/clientes/",
        admin_views.gestion_clientes,
        name="gestion_clientes",
    ),
    path(
        "administracion/abonos/",
        admin_views.gestion_abonos,
        name="gestion_abonos",
    ),
    path(
        "administracion/notificaciones/",
        admin_views.gestion_notificaciones,
        name="gestion_notificaciones",
    ),
    path(
        "administracion/servicios/",
        admin_views.gestion_servicios,
        name="gestion_servicios",
    ),
    path(
        "administracion/servicios/nuevo/",
        admin_views.crear_servicio,
        name="crear_servicio",
    ),
    path(
        "administracion/servicios/<int:servicio_id>/editar/",
        admin_views.editar_servicio,
        name="editar_servicio",
    ),
    path(
        "administracion/servicios/<int:servicio_id>/estado/",
        admin_views.cambiar_estado_servicio,
        name="cambiar_estado_servicio",
    ),
        path(
        "administracion/servicios/",
        admin_views.gestion_servicios,
        name="gestion_servicios",
    ),
    path(
        "administracion/servicios/nuevo/",
        admin_views.crear_servicio,
        name="crear_servicio",
    ),
    path(
        "administracion/servicios/<int:servicio_id>/editar/",
        admin_views.editar_servicio,
        name="editar_servicio",
    ),
    path(
        "administracion/servicios/<int:servicio_id>/estado/",
        admin_views.cambiar_estado_servicio,
        name="cambiar_estado_servicio",
    ),
    path(
    "administracion/horarios/",
    admin_views.gestion_horarios,
    name="gestion_horarios",
),
path(
    "administracion/horarios/nuevo/",
    admin_views.crear_horario,
    name="crear_horario",
),
path(
    "administracion/horarios/<int:horario_id>/editar/",
    admin_views.editar_horario,
    name="editar_horario",
),
path(
    "administracion/horarios/<int:horario_id>/estado/",
    admin_views.cambiar_estado_horario,
    name="cambiar_estado_horario",
),
]

