"""Asigna las fotos reales a los servicios de ejemplo (mantenimiento, pruebas de manejo y
personalización con el escape) y quita el servicio "Asesoría personalizada".
Uso:  python manage.py fotos_servicios
También se puede cambiar la foto de cualquier servicio desde el panel: Servicios > Editar.
"""
from django.core.management.base import BaseCommand

from Xportbike.models import Servicio

FOTOS = [
    ('Mantenimiento', 'mantenimiento.jpg'),
    ('Pruebas de manejo', 'pruebas_manejo.jpg'),
    ('Personalización', 'personalizacion.webp'),
]


class Command(BaseCommand):
    help = 'Asigna las fotos reales a los servicios de mantenimiento y pruebas de manejo'

    def handle(self, *args, **options):
        for prefijo, foto in FOTOS:
            n = Servicio.objects.filter(nombre__startswith=prefijo).update(foto=foto)
            self.stdout.write('%s: %d servicio(s) actualizado(s) con %s' % (prefijo, n, foto))
        n, _ = Servicio.objects.filter(nombre__startswith='Asesoría').delete()
        self.stdout.write('Asesoría personalizada: %d servicio(s) eliminado(s)' % n)
        self.stdout.write(self.style.SUCCESS('Listo.'))
