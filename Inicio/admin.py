
from django.contrib import admin

from .models import ConfiguracionPago, PerfilCliente, Reserva


@admin.register(Reserva)
class ReservaAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "cliente",
        "servicio",
        "fecha",
        "hora",
        "estado",
        "monto_abono",
    )

    list_filter = ("estado", "fecha", "servicio")

    search_fields = ("cliente", "correo", "telefono", "servicio")

    date_hierarchy = "fecha"

    ordering = ("fecha", "hora")

    readonly_fields = ("fecha_creacion",)

    list_per_page = 25


@admin.register(ConfiguracionPago)
class ConfiguracionPagoAdmin(admin.ModelAdmin):

    list_display = ("monto_abono", "forma_pago")

    def has_add_permission(self, request):
        return not ConfiguracionPago.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(PerfilCliente)
class PerfilClienteAdmin(admin.ModelAdmin):

    list_display = ("usuario", "telefono")

    search_fields = (
        "usuario__username",
        "usuario__email",
        "usuario__first_name",
        "telefono",
    )

    list_select_related = ("usuario",)


admin.site.site_header = "RG Beauty | Administración"
admin.site.site_title = "RG Beauty"
admin.site.index_title = "Gestión del negocio"
