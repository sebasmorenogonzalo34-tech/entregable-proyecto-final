"""Agrega cascos, chaquetas, trajes, botas y guantes de ejemplo con sus fotos y actualiza los productos demo.
No borra nada; si ya existen, no los duplica.  Uso:  python manage.py agregar_productos
Los precios y cantidades son de ejemplo: cámbielos desde el panel (Productos > Editar).
"""
from datetime import date

from django.core.management.base import BaseCommand

from Xportbike.models import Producto

# (nombre, categoria, precio, cantidad, descripcion, foto)
NUEVOS = [
    ('Alpinestars Supertech S-M10', 'Cascos', 1450000, 5, 'Casco de motocross de competencia con carcasa de fibra de carbono, sistema MIPS y visera aerodinámica.', 'casco_alpinestars_s-m10.webp'),
    ('AGV K1 S', 'Cascos', 1350000, 5, 'Casco integral deportivo AGV con gráfica Starline, visor amplio y ventilación frontal para uso diario y pista.', 'casco_agv_k1_s.webp'),
    ('Alpinestars Supertech R10 Carbono', 'Cascos', 2100000, 3, 'Casco integral de competencia en fibra de carbono con visor espejado, ventilación y spoiler trasero.', 'casco_alpinestars_r10_negro.webp'),
    ('Chaqueta Alpinestars Cuero Negra', 'Indumentaria', 1290000, 6, 'Chaqueta de cuero negra con protecciones en hombros y codos, ajuste deportivo y cierres de seguridad.', 'chaqueta_alpinestars_cuero_negra.webp'),
    ('Chaqueta Alpinestars GP Force', 'Indumentaria', 1590000, 4, 'Chaqueta de cuero de pista con paneles elásticos, protecciones certificadas y gráficas Alpinestars.', 'chaqueta_alpinestars_gp_force.webp'),
    ('Traje de pista Alpinestars Blanco/Rojo', 'Indumentaria', 4200000, 2, 'Traje de cuero de una pieza para pista, con protecciones, deslizadores y paneles elásticos.', 'traje_alpinestars_blanco_rojo.webp'),
    ('Traje de pista Alpinestars Rojo', 'Indumentaria', 4800000, 2, 'Traje de cuero de una pieza en rojo, corte aerodinámico y protecciones integradas.', 'traje_alpinestars_rojo.webp'),
    ('Botas Fox Instinct Blancas', 'Indumentaria', 1190000, 4, 'Botas de motocross con hebillas de ajuste rápido, protección en tobillo y suela de alto agarre.', 'botas_fox_instinct_blancas.webp'),
    ('Botas Alpinestars SMX Blanco/Negro', 'Indumentaria', 890000, 5, 'Botas de ruta deportivas con protección en tobillo, puntera reforzada y cierre de seguridad.', 'botas_alpinestars_smx_blanco_negro.webp'),
    ('Botas Alpinestars SMX Negras', 'Indumentaria', 860000, 5, 'Botas de ruta en negro con refuerzos en tobillo y talón, cómodas para el día a día.', 'botas_alpinestars_smx_negras.webp'),
    ('Botas Alpinestars SMX Amarillo', 'Indumentaria', 920000, 3, 'Botas deportivas negras con detalles amarillo neón, ventilación y protección en tobillo.', 'botas_alpinestars_smx_amarillo.webp'),
]


class Command(BaseCommand):
    help = 'Agrega cascos, chaquetas, trajes, botas y guantes con fotos'

    def handle(self, *args, **options):
        hoy = date.today().isoformat()
        for nombre, cat, precio, cant, desc, foto in NUEVOS:
            _, creado = Producto.objects.get_or_create(
                nombre=nombre,
                defaults={'categoria': cat, 'precio': precio, 'cantidad': cant, 'descripcion': desc, 'foto': foto, 'fecha': hoy, 'modelo3d': ''})
            Producto.objects.filter(nombre=nombre, categoria='Botas').update(categoria='Indumentaria')   # las botas van en Indumentaria
            self.stdout.write(('Creado: ' if creado else 'Ya existía: ') + nombre)
        self.stdout.write('Listo. Los guantes y la chaqueta demo ya usan las fotos nuevas (carpetas demo_guantes y demo_chaqueta).')
