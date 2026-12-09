"""Roles (Administrador, Empleado, Cliente), protección de rutas y reglas de validación de los formularios.

Las mismas reglas se aplican en el navegador (Public/Js/auth.js) y aquí en el servidor.
"""
import re
from functools import wraps

from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.shortcuts import redirect

ROLES = ('Administrador', 'Empleado', 'Cliente')
STAFF = ('Administrador', 'Empleado')      # personal de la empresa
ADMIN = ('Administrador',)


def rol_de(user):
    """Rol del usuario: el superusuario es Administrador; sin grupo se considera Cliente."""
    if not user.is_authenticated:
        return None
    if user.is_superuser:
        return 'Administrador'
    nombres = set(user.groups.values_list('name', flat=True))
    for r in ROLES:
        if r in nombres:
            return r
    return 'Cliente'


def requiere_rol(*roles):
    """Decorador: solo entran los usuarios con alguno de esos roles."""
    def deco(vista):
        @wraps(vista)
        def interior(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path(), '/User/login')
            if rol_de(request.user) not in roles:
                messages.error(request, 'No tiene permiso para entrar a ese módulo.')
                return redirect('/Panel')
            return vista(request, *args, **kwargs)
        return interior
    return deco


# ---------------------------------------------------------------------
#  Longitudes (mínimo, máximo) de cada campo. Referencia: guía del proyecto.
# ---------------------------------------------------------------------
LIMITES = {
    'nombres': (2, 30),       # un nombre corto tiene 2 letras; 30 cubre nombres compuestos
    'apellidos': (2, 30),
    'usuario': (5, 20),
    'email': (6, 40),         # a@b.co tiene 6 caracteres
    'documento': (5, 15),
    'telefono': (7, 12),      # fijo (7) hasta celular con indicativo (+57...)
    'direccion': (5, 50),
    'clave': (10, 64),
}
TIPOS_DOC = (('CC', 'Cédula de ciudadanía'), ('TI', 'Tarjeta de identidad'), ('CE', 'Cédula de extranjería'),
             ('PA', 'Pasaporte'), ('NIT', 'NIT'))

RE_NOMBRE = re.compile(r"^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+(?:[ '\-][A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+)*$")
RE_USUARIO = re.compile(r'^[A-Za-z0-9._-]+$')
RE_EMAIL = re.compile(r'^[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)*\.[A-Za-z]{2,}$')
RE_DOC = re.compile(r'^[A-Za-z0-9]+$')
RE_TEL = re.compile(r'^\+?\d+$')

ETIQUETAS = {'nombres': 'Los nombres', 'apellidos': 'Los apellidos', 'usuario': 'El nombre de usuario',
             'email': 'El correo electrónico', 'documento': 'El número de documento', 'telefono': 'El teléfono',
             'direccion': 'La dirección', 'clave': 'La contraseña'}


def errores_clave(clave):
    """Lista de mensajes con los requisitos de contraseña que NO se cumplen."""
    e = []
    mn, mx = LIMITES['clave']
    if len(clave) < mn:
        e.append('La contraseña debe tener mínimo %d caracteres.' % mn)
    if len(clave) > mx:
        e.append('La contraseña no puede superar %d caracteres.' % mx)
    if not re.search(r'[a-z]', clave):
        e.append('La contraseña debe tener al menos una letra minúscula.')
    if not re.search(r'[A-Z]', clave):
        e.append('La contraseña debe tener al menos una letra mayúscula.')
    if not re.search(r'\d', clave):
        e.append('La contraseña debe tener al menos un número.')
    if not re.search(r'[^A-Za-z0-9\s]', clave):
        e.append('La contraseña debe tener al menos un carácter especial (@, #, $, %, &, *, !).')
    return e


def validar_campos(d, campos, excluir_user=None, excluir_cliente=None):
    """Valida los campos indicados de un diccionario. Devuelve {campo: mensaje} (vacío si todo está bien).

    d: valores ya recortados con strip() (la contraseña va sin recortar).
    excluir_user / excluir_cliente: id propio, para no marcar como duplicado al editar el perfil.
    """
    from django.contrib.auth.models import User
    from Xportbike.models import Cliente

    err = {}

    def largo(campo):
        v = d.get(campo, '')
        mn, mx = LIMITES[campo]
        plural = campo in ('nombres', 'apellidos')      # "Los nombres son obligatorios", no "es obligatorio"
        if not v.strip():
            err[campo] = '%s %s.' % (ETIQUETAS[campo], 'son obligatorios' if plural else 'es obligatorio')
        elif len(v) < mn:
            err[campo] = '%s %s mínimo %d caracteres.' % (ETIQUETAS[campo], 'deben tener' if plural else 'debe tener', mn)
        elif len(v) > mx:
            err[campo] = '%s %s superar %d caracteres.' % (ETIQUETAS[campo], 'no pueden' if plural else 'no puede', mx)
        return campo not in err

    for c in campos:
        v = d.get(c, '')
        if c in ('nombres', 'apellidos'):
            if largo(c) and not RE_NOMBRE.match(v):
                err[c] = '%s solo pueden tener letras y espacios.' % ETIQUETAS[c]
        elif c == 'usuario':
            if largo(c):
                if not RE_USUARIO.match(v):
                    err[c] = 'El usuario solo puede tener letras, números, punto, guion y guion bajo.'
                else:
                    q = User.objects.filter(username__iexact=v)
                    if excluir_user:
                        q = q.exclude(id=excluir_user)
                    if q.exists():
                        err[c] = 'Ese nombre de usuario ya está en uso.'
        elif c == 'email':
            if largo(c):
                if not RE_EMAIL.match(v):
                    err[c] = 'Escriba un correo válido, por ejemplo nombre@dominio.com.'
                else:
                    q = User.objects.filter(email__iexact=v)
                    if excluir_user:
                        q = q.exclude(id=excluir_user)
                    if q.exists():
                        err[c] = 'Ese correo ya está registrado.'
        elif c == 'tipo_documento':
            if v not in dict(TIPOS_DOC):
                err[c] = 'Seleccione el tipo de documento.'
        elif c == 'documento':
            if largo(c):
                if not RE_DOC.match(v):
                    err[c] = 'El documento solo puede tener letras y números, sin espacios.'
                else:
                    q = Cliente.objects.filter(documento=v)
                    if excluir_cliente:
                        q = q.exclude(id=excluir_cliente)
                    if q.exists():
                        err[c] = 'Ese número de documento ya está registrado.'
        elif c == 'telefono':
            if largo(c) and not RE_TEL.match(v):
                err[c] = 'El teléfono solo puede tener números (y + al inicio).'
        elif c == 'direccion':
            largo(c)
        elif c == 'clave':
            e = errores_clave(v)
            if e:
                err[c] = e[0] if len(e) == 1 else 'La contraseña no cumple los requisitos de seguridad.'
        elif c == 'clave2':
            if v != d.get('clave', ''):
                err[c] = 'Las contraseñas no coinciden.'
    return err
