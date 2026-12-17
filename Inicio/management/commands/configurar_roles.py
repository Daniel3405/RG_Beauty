from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand, CommandError


APP_LABEL = "Inicio"


class Command(BaseCommand):
    help = "Crea los grupos de RG Beauty y configura sus permisos."

    def obtener_permisos(self, app_label, codigos):
        permisos = Permission.objects.filter(
            content_type__app_label=app_label,
            codename__in=codigos,
        )

        encontrados = set(
            permisos.values_list("codename", flat=True)
        )

        faltantes = set(codigos) - encontrados

        if faltantes:
            raise CommandError(
                f"Faltan permisos en la aplicación {app_label}: "
                f"{', '.join(sorted(faltantes))}. "
                "Comprueba que las migraciones estén aplicadas."
            )

        return list(permisos)

    def handle(self, *args, **options):

        permisos_app = list(
            Permission.objects.filter(
                content_type__app_label=APP_LABEL
            )
        )

        if not permisos_app:
            raise CommandError(
                "No se encontraron permisos para Inicio. "
                "Ejecuta primero las migraciones."
            )

        # Permisos para administrar usuarios y grupos.
        permisos_gestion_usuarios = self.obtener_permisos(
            "auth",
            [
                "view_user",
                "add_user",
                "change_user",
                "delete_user",
                "view_group",
                "add_group",
                "change_group",
                "delete_group",
            ],
        )

        # Permisos de consulta para la asistente.
        permisos_asistente = self.obtener_permisos(
            APP_LABEL,
            [
                "view_reserva",
                "view_perfilcliente",
                "view_servicio",
                "view_horarioatencion",
                "view_bloqueohorario",
                "view_configuracionpago",
            ],
        )

        # Configuración de los cuatro roles.
        roles = {
            "Dueña-administradora": (
                permisos_app + permisos_gestion_usuarios
            ),
            "Administradora": permisos_app,
            "Asistente": permisos_asistente,
            "Cliente": [],
        }

        for nombre, permisos in roles.items():
            grupo, creado = Group.objects.get_or_create(
                name=nombre
            )

            grupo.permissions.set(permisos)

            estado = "creado" if creado else "actualizado"

            self.stdout.write(
                self.style.SUCCESS(
                    f"Grupo '{nombre}': {estado}. "
                    f"Permisos asignados: {len(permisos)}."
                )
            )

        self.stdout.write(
            self.style.SUCCESS(
                "Configuración de roles completada correctamente."
            )
        )
