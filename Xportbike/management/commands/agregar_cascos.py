"""Agrega 3 cascos de ejemplo con sus fotos (no borra nada; si ya existen, no los duplica).
Uso:  python manage.py agregar_cascos
Los precios y cantidades son de ejemplo: cámbielos desde el panel (Productos > Editar).
"""
from datetime import date

from django.core.management.base import BaseCommand

from Xportbike.models import Producto

CASCOS = [
    ('Alpinestars Supertech S-M10', 1450000, 5, 'Casco de motocross de competencia con carcasa de fibra de carbono, sistema MIPS y visera aerodinámica.', 'casco_alpinestars_s-m10.webp'),
    ('AGV K1 S', 1350000, 5, 'Casco integral deportivo AGV con gráfica Starline, visor amplio y ventilación frontal para uso diario y pista.', 'casco_agv_k1_s.webp'),
    ('Alpinestars Supertech R10 Carbono', 2100000, 3, 'Casco integral de competencia en fibra de carbono con visor espejado, ventilación y spoiler trasero.', 'casco_alpinestars_r10_negro.webp'),
]


class Command(BaseCommand):
    help = 'Agrega 3 cascos de ejemplo con fotos'

    def handle(self, *args, **options):
        hoy = date.today().isoformat()
        for nombre, precio, cant, desc, foto in CASCOS:
            _, creado = Producto.objects.get_or_create(
                nombre=nombre,
                defaults={'categoria': 'Cascos', 'precio': precio, 'cantidad': cant, 'descripcion': desc, 'foto': foto, 'fecha': hoy, 'modelo3d': ''})
            self.stdout.write(('Creado: ' if creado else 'Ya existía: ') + nombre)
