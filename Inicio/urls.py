from django.urls import path
from .  import views 

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("servicios",views.servicios, name="servicios"),
    path("",views.sobreNosotros, name="sobreNosotros"),
    path("agendar/", views.agendar, name="agendar"),]