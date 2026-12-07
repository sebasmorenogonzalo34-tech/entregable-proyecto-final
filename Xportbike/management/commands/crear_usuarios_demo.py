"""Crea los 3 roles y un usuario de prueba de cada uno.  Uso:  python manage.py crear_usuarios_demo

  Administrador: admin_demo    / Admin2026*xp
  Empleado:      empleado_demo / Empleado2026*xp
  Cliente:       cliente_demo  / Cliente2026*xp
"""
from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand

from Xportbike.models import Cliente

DEMO = [
    ('admin_demo', 'Admin2026*xp', 'Administrador', 'Ana', 'Administradora', 'admin_demo@xportbike.com'),
    ('empleado_demo', 'Empleado2026*xp', 'Empleado', 'Eduardo', 'Empleado', 'empleado_demo@xportbike.com'),
    ('cliente_demo', 'Cliente2026*xp', 'Cliente', 'Carlos', 'Cliente', 'cliente_demo@xportbike.com'),
]


class Command(BaseCommand):
    help = 'Crea roles y usuarios de prueba'

    def handle(self, *args, **options):
        for r in ('Administrador', 'Empleado', 'Cliente'):
            Group.objects.get_or_create(name=r)
        for usuario, clave, rol, nombre, apellido, email in DEMO:
            u, creado = User.objects.get_or_create(username=usuario, defaults={'email': email, 'first_name': nombre, 'last_name': apellido})
            if creado:
                u.set_password(clave)
                u.save()
            u.groups.set([Group.objects.get(name=rol)])
            if rol == 'Cliente' and not Cliente.objects.filter(usuario=u).exists():
                Cliente.objects.get_or_create(documento='1000000001', defaults=dict(
                    nombre='Carlos Cliente', tipo_documento='CC', telefono='3001234567', email=email,
                    direccion='Calle 10 # 43D-20, Medellín', estado='Activo', usuario=u))
            self.stdout.write(('Creado: ' if creado else 'Ya existía: ') + '%s (%s)' % (usuario, rol))
        self.stdout.write('Listo. Las claves están en la cabecera de este archivo.')
