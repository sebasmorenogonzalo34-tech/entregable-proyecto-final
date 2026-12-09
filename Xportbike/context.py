"""Datos de la empresa disponibles en todas las plantillas."""
import os

from django.conf import settings


def _version():
    """Número que cambia cuando se modifica un CSS/JS: evita que el navegador use archivos viejos guardados."""
    base = str(settings.STATICFILES_DIRS[0])
    ultimo = 0
    for sub in ('Css', 'Js'):
        carpeta = os.path.join(base, sub)
        if os.path.isdir(carpeta):
            for n in os.listdir(carpeta):
                try:
                    ultimo = max(ultimo, int(os.path.getmtime(os.path.join(carpeta, n))))
                except OSError:
                    pass
    return ultimo



def empresa(request):
    rol, carrito_n, nuevos, ped_nuevos = None, 0, 0, 0
    if request.user.is_authenticated:
        from Xportbike.seguridad import rol_de
        rol = rol_de(request.user)
        carrito_n = sum(request.session.get('carrito', {}).values()) if rol == 'Cliente' else 0
        if rol in ('Administrador', 'Empleado'):
            from Xportbike.models import Mensaje
            from Xportbike.models import Pedido
            nuevos = Mensaje.objects.filter(leido=False).count()
            ped_nuevos = Pedido.objects.filter(estado='Pendiente').count()
    return {
        'ROL': rol, 'CARRITO_N': carrito_n, 'MENSAJES_NUEVOS': nuevos, 'PEDIDOS_NUEVOS': ped_nuevos,
        'EMPRESA': {
            'nombre': 'Xportbike',
            'slogan': 'Pasión por la velocidad',
            'direccion': 'Calle 10 # 43D-20, El Poblado, Medellín',
            'telefono': '+57 300 123 4567',
            'whatsapp': '573001234567',
            'email': 'contacto@xportbike.com',
            'horario': 'Lunes a Sábado: 8:00 a.m. - 6:00 p.m.',
        },
        'REDES': {                      # cambie estos enlaces por las cuentas reales de la empresa
            'instagram': 'https://www.instagram.com/',
            'facebook': 'https://www.facebook.com/',
            'youtube': 'https://www.youtube.com/',
            'tiktok': 'https://www.tiktok.com/',
        },
        'VER': _version(),
        'USAR_CDN': getattr(settings, 'USAR_CDN', True),
    }
