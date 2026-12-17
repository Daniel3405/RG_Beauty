
from django.urls import path
from . import views, admin_views

urlpatterns = [
    # Páginas principales
    path("", views.inicio, name="inicio"),
    path("servicios/", views.servicios, name="servicios"),
    path("sobre-nosotros/", views.sobreNosotros, name="sobreNosotros"),

    # Cuenta de usuario
    path("mi-cuenta/", views.MiCuenta, name="mi_cuenta"),
    path("iniciar-sesion/", views.iniciar_sesion, name="iniciar_sesion"),
    path("registrarse/", views.registrarse, name="registrarse"),
    path("cerrar-sesion/", views.cerrar_sesion, name="cerrar_sesion"),

    # Agendamiento
    path("agendar/", views.agendar, name="agendar"),
    path(
        "agendar/horarios/",
        views.consultar_horarios_disponibles,
        name="consultar_horarios_disponibles"
    ),

    # Panel administrativo
    path(
        "administracion/",
        admin_views.panel_administracion,
        name="panel_administracion"
    ),

    # Gestión de usuarios
    path(
        "administracion/usuarios/",
        admin_views.gestion_usuarios,
        name="gestion_usuarios"
    ),
    path(
        "administracion/usuarios/<int:usuario_id>/rol/",
        admin_views.actualizar_rol_usuario,
        name="actualizar_rol_usuario"
    ),
    path(
        "administracion/usuarios/<int:usuario_id>/estado/",
        admin_views.cambiar_estado_usuario,
        name="cambiar_estado_usuario"
    ),

    # Agenda y reservas
    path(
        "administracion/agenda/",
        admin_views.gestion_reservas,
        name="gestion_reservas"
    ),
    path(
        "administracion/agenda/<int:reserva_id>/estado/",
        admin_views.actualizar_estado_reserva,
        name="actualizar_estado_reserva"
    ),

    # Clientes
    path(
        "administracion/clientes/",
        admin_views.gestion_clientes,
        name="gestion_clientes"
    ),

    # Abonos y notificaciones
    path(
        "administracion/abonos/",
        admin_views.gestion_abonos,
        name="gestion_abonos"
    ),
    path(
        "administracion/notificaciones/",
        admin_views.gestion_notificaciones,
        name="gestion_notificaciones"
    ),

    # Servicios
    path(
        "administracion/servicios/",
        admin_views.gestion_servicios,
        name="gestion_servicios"
    ),
    path(
        "administracion/servicios/nuevo/",
        admin_views.crear_servicio,
        name="crear_servicio"
    ),
    path(
        "administracion/servicios/<int:servicio_id>/editar/",
        admin_views.editar_servicio,
        name="editar_servicio"
    ),
    path(
        "administracion/servicios/<int:servicio_id>/estado/",
        admin_views.cambiar_estado_servicio,
        name="cambiar_estado_servicio"
    ),

    # Horarios
    path(
        "administracion/horarios/",
        admin_views.gestion_horarios,
        name="gestion_horarios"
    ),
    path(
        "administracion/horarios/nuevo/",
        admin_views.crear_horario,
        name="crear_horario"
    ),
    path(
        "administracion/horarios/<int:horario_id>/editar/",
        admin_views.editar_horario,
        name="editar_horario"
    ),
    path(
        "administracion/horarios/<int:horario_id>/estado/",
        admin_views.cambiar_estado_horario,
        name="cambiar_estado_horario"
    ),
    path(
        "administracion/horarios/bloqueos/<int:bloqueo_id>/eliminar/",
        admin_views.eliminar_bloqueo_horario,
        name="eliminar_bloqueo_horario"
    ),
]

