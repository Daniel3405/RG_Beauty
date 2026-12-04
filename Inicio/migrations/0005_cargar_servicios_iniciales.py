
from django.db import migrations


def cargar_servicios(apps, schema_editor):
    Servicio = apps.get_model("Inicio", "Servicio")

    imagenes = [
        "photo-1560066984-138dadb4c035.avif",
        "photo-1521590832167-7bcbfaa6381f.avif",
        "photo-1562322140-8baeececf3df.avif",
        "photo-1760895535234-2c39c57cf187.jpg",
    ]

    servicios = [
        ("Spa capilar · peinado", 49990, 100),
        ("Corte de cabello hombre", 16990, 45),
        ("Corte de cabello mujer", 24990, 60),
        ("Corte de cabello niños", 14990, 60),
        ("Brushing", 19990, 45),
        ("Maquillaje", 34990, 60),
        ("Crecimiento", 44990, 60),
        ("Baño de color", 49990, 120),
        ("Moroccan oil hidratante", 29990, 90),
        ("Plástica capilar", 79990, 120),
        ("Alisado Inoar", 69990, 180),
        ("Masaje de relajación corporal", 29990, 60),
        ("Mentón", 3990, 15),
        ("Bozo", 4990, 20),
        ("Perfilado de cejas", 9990, 30),
        ("Lifting de pestañas", 22990, 90),
        ("Manicure tradicional", 15990, 60),
        ("Retiro de esmalte permanente", 4990, 30),
    ]

    for indice, (nombre, precio, duracion) in enumerate(servicios):
        Servicio.objects.get_or_create(
            nombre=nombre,
            defaults={
                "precio": precio,
                "duracion_minutos": duracion,
                "imagen": imagenes[indice % len(imagenes)],
                "activo": True,
                "orden": indice + 1,
            },
        )


class Migration(migrations.Migration):

    dependencies = [
        ("Inicio", "0004_servicio_horarioatencion"),
    ]

    operations = [
        migrations.RunPython(
            cargar_servicios,
            migrations.RunPython.noop,
        ),
    ]
