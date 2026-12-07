"""Carga datos de ejemplo (servicios, productos y clientes) para probar el sitio.
Uso:  python manage.py cargar_datos
"""
from datetime import date

from django.core.management.base import BaseCommand

from Xportbike.models import Cliente, Producto, Servicio
from Xportbike.modelos3d import MODELOS


class Command(BaseCommand):
    help = 'Carga servicios, productos y clientes de ejemplo'

    def handle(self, *args, **options):
        hoy = date.today().isoformat()
        # Se reemplazan los datos demo anteriores (los que usan imágenes demo_*)
        try:
            Producto.objects.filter(foto__startswith='demo_').delete()
        except Exception:
            self.stdout.write('Algunos productos demo tienen ventas y no se eliminaron.')
        Servicio.objects.filter(foto__startswith='demo_').delete()

        servicios = [
            ('Mantenimiento y puesta a punto', 'Cambio de aceite, filtros, frenos, cadena y sincronización con herramienta especializada.', 120000, 'demo_mantenimiento.svg'),
            ('Pruebas de manejo', 'Agenda una prueba y siente en carretera el desempeño de nuestros modelos deportivos.', 0, 'demo_pruebas.svg'),
            ('Personalización y accesorios', 'Escapes, manubrios, asientos y protecciones instaladas por técnicos certificados.', 250000, 'demo_personalizacion.svg'),
            ('Asesoría personalizada', 'Te ayudamos a elegir la moto, el casco y el equipo ideal según tu experiencia.', 0, 'demo_asesoria.svg'),
        ]
        for nombre, desc, precio, foto in servicios:
            Servicio.objects.get_or_create(nombre=nombre, defaults=dict(descripcion=desc, precio=precio, foto=foto, fecha=hoy))

        productos = [
            ('Casco integral Racing', 'Cascos', 890000, 15, 'Casco integral con visor antivaho, ventilación y certificación DOT.', 'demo_casco_integral.svg'),
            ('Chaqueta Racing Pro', 'Indumentaria', 780000, 10, 'Chaqueta en cuero con protecciones en codos, hombros y espalda.', 'demo_chaqueta.svg'),
            ('Guantes de pista', 'Indumentaria', 320000, 4, 'Guantes con protección en nudillos y palma reforzada.', 'demo_guantes.svg'),
            ('Escape deportivo Slip-On', 'Repuestos', 1450000, 5, 'Escape en acero inoxidable con acabado en carbono, más potencia y mejor sonido.', 'demo_escape.svg'),
        ]
        # Las 13 motos con modelo 3D (precio en pesos, ajústelo desde el panel si lo desea)
        catalogo = {
            '2008_kawasaki_ninja_zx-10r-em': (32900000, 3, 'Superdeportiva de 998 cc con ram air y chasis de aluminio. Un clásico de la generación 2008.'),
            '2011_yamaha_xj6f': (21900000, 5, 'Deportiva de media cilindrada con semicarenado, cómoda y confiable para el día a día.'),
            '2017_suzuki_gsx-r_600': (36900000, 3, 'La 600 de pista de Suzuki: ligera, precisa y muy emocionante en curva.'),
            '2021_kawasaki_ninja_h2r': (289000000, 1, 'Hiperdeportiva sobrealimentada de 310 hp, de uso exclusivo en pista. Pieza de colección.'),
            '2023_honda_crf1100l_africa_twin': (73900000, 4, 'Aventura de 1.084 cc lista para asfalto y destapado, con control de tracción y modos de conducción.'),
            '2024_ducati_streetfighter_v4_s': (148000000, 2, 'Naked V4 de 208 hp con aerodinámica de MotoGP, suspensión Öhlins semiactiva y electrónica de punta.'),
            '2025_yamaha_mt-09_sp_v4': (58900000, 4, 'Naked tricilíndrica de 890 cc con suspensión Öhlins y carácter muy ágil.'),
            'aprilia_rsv4': (135000000, 2, 'Superbike V4 de 1.077 cc con paquete electrónico APRC, heredera directa de las carreras.'),
            'bmw_s1000_rr': (112000000, 3, 'Superdeportiva de 207 hp con ShiftCam, ABS Pro y control dinámico de tracción.'),
            'honda_cbr650r': (39900000, 6, 'Deportiva de 4 cilindros y 649 cc, equilibrada, ágil y muy fácil de manejar.'),
            'honda_nr750_1994': (520000000, 1, 'Edición limitada con pistones ovalados y 32 válvulas. Una joya de ingeniería de 1994.'),
            'mv_agusta_brutale_1000_serie_oro_2019': (175000000, 2, 'Naked italiana de 208 hp, edición Serie Oro con suspensiones Öhlins y frenos Brembo Stylema.'),
            'yamaha_yzf-r1_race': (96000000, 3, 'Superdeportiva crossplane de 200 hp con IMU de 6 ejes. Pura herencia de MotoGP.'),
        }
        for slug, (precio, cant, desc) in catalogo.items():
            m = MODELOS[slug]
            datos = dict(nombre='%s %s %s' % (m['marca'], m['nombre'], m['anio']), categoria='Motos', precio=precio,
                         cantidad=cant, descripcion=desc, fecha=hoy)
            # la foto solo se pone al crear: así no se pisa una foto subida desde el panel
            Producto.objects.update_or_create(modelo3d=slug, defaults=datos,
                                              create_defaults=dict(datos, foto='moto_%s.png' % slug))

        for nombre, cat, precio, cant, desc, foto in productos:
            Producto.objects.get_or_create(nombre=nombre, defaults=dict(
                categoria=cat, precio=precio, cantidad=cant, descripcion=desc, foto=foto, fecha=hoy))

        clientes = [
            ('Carlos Gómez', '1017123456', '3001234567', 'carlos@correo.com', 'Cra 70 # 12-30, Medellín'),
            ('Laura Restrepo', '43987654', '3109876543', 'laura@correo.com', 'Cl 50 # 40-15, Envigado'),
        ]
        for nombre, doc, tel, mail, dire in clientes:
            Cliente.objects.get_or_create(documento=doc, defaults=dict(
                nombre=nombre, telefono=tel, email=mail, direccion=dire, estado='Activo'))

        self.stdout.write(self.style.SUCCESS('Datos de ejemplo cargados.'))
