from django.urls import path
from .  import views 

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("servicios/", views.servicios, name="servicios"),
    path("sobre-nosotros/", views.sobreNosotros, name="sobreNosotros"),
    path("mi-cuenta/", views.MiCuenta, name="mi_cuenta"),
    path("agendar/", views.agendar, name="agendar"),
]