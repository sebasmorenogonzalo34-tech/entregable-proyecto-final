from django.db import migrations


def ajustar(apps, schema_editor):
    """Quita el servicio 'Asesoría personalizada' y pone las fotos reales a los servicios de ejemplo."""
    Servicio = apps.get_model('Xportbike', 'Servicio')
    Servicio.objects.filter(nombre__startswith='Asesoría').delete()
    for prefijo, foto in (('Mantenimiento', 'mantenimiento.jpg'),
                          ('Pruebas de manejo', 'pruebas_manejo.jpg'),
                          ('Personalización', 'personalizacion.webp')):
        Servicio.objects.filter(nombre__startswith=prefijo, foto__startswith='demo_').update(foto=foto)


class Migration(migrations.Migration):

    dependencies = [
        ('Xportbike', '0006_entrega_pedido'),
    ]

    operations = [
        migrations.RunPython(ajustar, migrations.RunPython.noop),
    ]
