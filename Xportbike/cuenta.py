"""Cuenta de usuario y compras: inicio de sesión, registro, perfil, carrito, pedidos, mensajes y panel (dashboard)."""
import json
import re
import uuid
from datetime import date, datetime

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.contrib.auth.models import Group, User
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.db import IntegrityError, transaction
from django.db.models import Count, F, Sum
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.utils import timezone
from django.utils.encoding import force_bytes, force_str
from django.utils.http import url_has_allowed_host_and_scheme, urlsafe_base64_decode, urlsafe_base64_encode
from django.views.decorators.http import require_POST

from Xportbike.models import Categoria, Cliente, DetallePedido, Mensaje, Pedido, Producto, Servicio, Venta
from Xportbike.seguridad import ADMIN, LIMITES, RE_EMAIL, STAFF, TIPOS_DOC, errores_clave, requiere_rol, rol_de, validar_campos

ESTADOS_PEDIDO = ('Pendiente', 'Confirmado', 'Enviado', 'Entregado', 'Cancelado')


def _destino_seguro(request, destino, por_defecto):
    if destino and url_has_allowed_host_and_scheme(destino, allowed_hosts={request.get_host()}):
        return destino
    return por_defecto


# =====================================================================
#  INICIO DE SESIÓN / REGISTRO
# =====================================================================
def logint(request):
    if request.user.is_authenticated:
        return redirect('/Panel')
    ctx = {}
    if request.method == "POST":
        usu = request.POST.get('usu', '').strip()
        pas = request.POST.get('pass', '')
        error = None
        if not usu:
            error = 'Escriba su correo electrónico o nombre de usuario.'
        elif not pas:
            error = 'Escriba su contraseña.'
        elif len(usu) > 40 or len(pas) > 64:
            error = 'Los datos ingresados no son correctos.'
        else:
            nombre = usu
            if '@' in usu:                                   # se puede entrar con el correo o con el usuario
                u = User.objects.filter(email__iexact=usu).first()
                if u:
                    nombre = u.username
            user = authenticate(request, username=nombre, password=pas)
            if user is not None:
                login(request, user)
                return redirect(_destino_seguro(request, request.GET.get('next', ''), '/Panel'))
            error = 'Los datos ingresados no son correctos. Verifique e intente de nuevo.'   # sin revelar cuál falló
        ctx = {'mensajeerror': error, 'usu': usu}
    return render(request, 'Usuarios/login.html', ctx)


CAMPOS_REGISTRO = ('tipo_documento', 'documento', 'nombres', 'apellidos', 'usuario', 'email', 'telefono', 'direccion')


def Registeruse(request):
    if request.user.is_authenticated:
        return redirect('/Panel')
    ctx = {'L': LIMITES, 'tipos': TIPOS_DOC}
    if request.method == "POST":
        d = {c: request.POST.get(c, '').strip() for c in CAMPOS_REGISTRO}
        d['clave'] = request.POST.get('clave', '')
        d['clave2'] = request.POST.get('clave2', '')
        e = validar_campos(d, CAMPOS_REGISTRO + ('clave', 'clave2'))
        if request.POST.get('terminos') != '1':
            e['terminos'] = 'Debe aceptar los términos y condiciones y el tratamiento de datos personales.'
        if not e:
            try:
                with transaction.atomic():
                    u = User.objects.create_user(d['usuario'], d['email'], d['clave'])
                    u.first_name, u.last_name = d['nombres'], d['apellidos']
                    u.save()
                    u.groups.add(Group.objects.get_or_create(name='Cliente')[0])
                    Cliente.objects.create(
                        nombre=(d['nombres'] + ' ' + d['apellidos'])[:100], documento=d['documento'],
                        tipo_documento=d['tipo_documento'], telefono=d['telefono'], email=d['email'],
                        direccion=d['direccion'], estado='Activo', usuario=u)
                messages.success(request, 'Cuenta creada correctamente. Ya puede iniciar sesión.')
                return redirect('/User/login')
            except IntegrityError:
                e['usuario'] = 'No se pudo crear la cuenta: el usuario, el correo o el documento ya existen.'
        d.pop('clave', None)
        d.pop('clave2', None)
        ctx.update({'v': d, 'e': e})
    return render(request, 'Usuarios/registro.html', ctx)


def Disponible(request):
    """Consulta en tiempo real: ¿el usuario, correo o documento ya existe? (la usa auth.js al escribir)."""
    campo = request.GET.get('campo', '')
    valor = request.GET.get('valor', '').strip()
    if not valor or len(valor) > 150:
        return JsonResponse({'disponible': True})
    if campo == 'usuario':
        existe = User.objects.filter(username__iexact=valor).exists()
    elif campo == 'email':
        existe = User.objects.filter(email__iexact=valor).exists()
    elif campo == 'documento':
        existe = Cliente.objects.filter(documento=valor).exists()
    else:
        return JsonResponse({'disponible': True})
    return JsonResponse({'disponible': not existe})


def Recuperar(request):
    """¿Olvidó su contraseña? Pide el correo y envía un enlace de un solo uso (válido 1 hora).
    La respuesta es siempre la misma, exista o no el correo, para no revelar qué correos están registrados."""
    if request.user.is_authenticated:
        return redirect('/Panel')
    ctx = {}
    if request.method == "POST":
        email = request.POST.get('email', '').strip()
        if not email:
            ctx = {'error': 'Escriba su correo electrónico.'}
        elif len(email) > LIMITES['email'][1] or not RE_EMAIL.match(email):
            ctx = {'error': 'Escriba un correo electrónico válido.', 'email': email}
        else:
            u = User.objects.filter(email__iexact=email, is_active=True).first()
            ctx = {'enviado': True, 'email': email}
            if u:
                uid = urlsafe_base64_encode(force_bytes(u.pk))
                enlace = request.build_absolute_uri('/User/restablecer/%s/%s' % (uid, default_token_generator.make_token(u)))
                send_mail('Recupere su contraseña - Xportbike',
                          'Hola %s,\n\nPara crear una nueva contraseña entre a este enlace (vale 1 hora y sirve una sola vez):\n%s\n\n'
                          'Si usted no lo pidió, ignore este mensaje: su contraseña no cambia.\n\nXportbike'
                          % (u.first_name or u.username, enlace),
                          settings.DEFAULT_FROM_EMAIL, [u.email], fail_silently=True)
                if getattr(settings, 'RECUPERAR_MOSTRAR_ENLACE', False):      # solo para demostraciones sin servidor de correo
                    ctx['enlace_demo'] = enlace
    return render(request, 'Usuarios/recuperar.html', ctx)


def Restablecer(request, uidb64, token):
    """Pantalla a la que lleva el enlace del correo: permite escribir la nueva contraseña."""
    try:
        u = User.objects.get(pk=force_str(urlsafe_base64_decode(uidb64)))
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        u = None
    if u is None or not u.is_active or not default_token_generator.check_token(u, token):
        return render(request, 'Usuarios/restablecer.html', {'invalido': True})
    ctx = {'L': LIMITES}
    if request.method == "POST":
        clave, clave2 = request.POST.get('clave', ''), request.POST.get('clave2', '')
        errores = errores_clave(clave)
        if not errores and clave != clave2:
            errores = ['Las contraseñas no coinciden.']
        if not errores and u.check_password(clave):
            errores = ['La nueva contraseña debe ser distinta a la anterior.']
        if not errores:
            u.set_password(clave)
            u.save()                      # al cambiar la contraseña, este enlace deja de servir
            messages.success(request, 'Contraseña actualizada. Ya puede iniciar sesión.')
            return redirect('/User/login')
        ctx['errores'] = errores
    return render(request, 'Usuarios/restablecer.html', ctx)


def logoutuser(request):
    logout(request)
    return redirect('/User/login')


# =====================================================================
#  MI PERFIL (cada usuario gestiona su información)
# =====================================================================
@login_required
def Perfil(request):
    u = request.user
    rol = rol_de(u)
    cli = Cliente.objects.filter(usuario=u).first()
    es_cliente = rol == 'Cliente'
    if request.method == "POST":
        d = {c: request.POST.get(c, '').strip() for c in CAMPOS_REGISTRO if c != 'usuario'}
        d['clave'] = request.POST.get('clave', '')
        d['clave2'] = request.POST.get('clave2', '')
        campos = ['nombres', 'apellidos', 'email']
        if es_cliente:
            campos += ['tipo_documento', 'documento', 'telefono', 'direccion']
        if d['clave'] or d['clave2']:
            campos += ['clave', 'clave2']
        e = validar_campos(d, campos, excluir_user=u.id, excluir_cliente=cli.id if cli else None)
        if not e:
            try:
                with transaction.atomic():
                    u.first_name, u.last_name, u.email = d['nombres'], d['apellidos'], d['email']
                    if d['clave']:
                        u.set_password(d['clave'])
                    u.save()
                    if es_cliente:
                        datos = dict(nombre=(d['nombres'] + ' ' + d['apellidos'])[:100], documento=d['documento'],
                                     tipo_documento=d['tipo_documento'], telefono=d['telefono'], email=d['email'],
                                     direccion=d['direccion'])
                        if cli:
                            for k, val in datos.items():
                                setattr(cli, k, val)
                            cli.save()
                        else:
                            Cliente.objects.create(estado='Activo', usuario=u, **datos)
                if d['clave']:
                    update_session_auth_hash(request, u)         # no se cierra la sesión al cambiar la clave
                messages.success(request, 'Su información se actualizó correctamente.')
                return redirect('/Panel/perfil')
            except IntegrityError:
                e['documento'] = 'Ese documento ya está registrado.'
        v = d
    else:
        e = {}
        v = {'nombres': u.first_name, 'apellidos': u.last_name, 'email': u.email}
        if cli:
            v.update({'tipo_documento': cli.tipo_documento or '', 'documento': cli.documento,
                      'telefono': cli.telefono, 'direccion': cli.direccion})
    return render(request, 'Panel/perfil.html', {'v': v, 'e': e, 'L': LIMITES, 'tipos': TIPOS_DOC,
                                                 'es_cliente': es_cliente, 'cli': cli})


# =====================================================================
#  CARRITO (guardado en la sesión) Y COMPRA
# =====================================================================
def _carrito(request):
    return request.session.get('carrito', {})


def _items(request):
    """Productos y servicios del carrito con precio y subtotal actuales."""
    from Xportbike.views import preparar
    items = []
    for clave, cant in list(_carrito(request).items()):
        tipo, _, idx = clave.partition('-')
        try:
            cant = int(cant)
            idx = int(idx)
        except ValueError:
            continue
        if tipo == 'p':
            o = Producto.objects.filter(id=idx).first()
            if o is None:
                continue
            img = preparar(o).img
            stock = o.cantidad
        elif tipo == 's':
            o = Servicio.objects.filter(id=idx).first()
            if o is None:
                continue
            img = 'Img/servicios/' + o.foto
            stock = None
        else:
            continue
        items.append({'clave': clave, 'tipo': tipo, 'obj': o, 'nombre': o.nombre, 'precio': o.precio, 'cantidad': cant,
                      'subtotal': o.precio * cant, 'img': img, 'stock': stock})
    return items


def _solo_clientes(request):
    if rol_de(request.user) != 'Cliente':
        messages.info(request, 'Las compras las realizan los clientes. Ingrese con una cuenta de cliente.')
        return False
    return True


@login_required
def Carrito(request):
    items = _items(request)
    problemas = _problemas_stock(items)
    for i in items:
        i['sin_stock'] = i in problemas
    return render(request, 'Sitio/carrito.html', {'items': items, 'total': sum(i['subtotal'] for i in items), 'hay_problemas': bool(problemas)})


@require_POST
def CarritoAgregar(request):
    if not request.user.is_authenticated:
        messages.info(request, 'Inicie sesión o cree una cuenta para comprar.')
        return redirect('/User/login?next=/Carrito')
    if not _solo_clientes(request):
        return redirect('/Panel')
    tipo = request.POST.get('tipo', '')
    try:
        idx = int(request.POST.get('id', ''))
        cant = max(1, min(int(request.POST.get('cantidad', '1')), 99))
    except ValueError:
        return redirect('/Carrito')
    if tipo == 'p':
        o = Producto.objects.filter(id=idx).first()
    elif tipo == 's':
        o = Servicio.objects.filter(id=idx).first()
    else:
        o = None
    if o is None:
        messages.error(request, 'El artículo no existe.')
        return redirect('/Carrito')
    carrito = dict(_carrito(request))
    clave = '%s-%d' % (tipo, idx)
    nueva = carrito.get(clave, 0) + cant
    if tipo == 'p':
        if o.cantidad <= 0:
            messages.error(request, 'Este producto está agotado.')
            return redirect('/Carrito')
        if nueva > o.cantidad:
            nueva = o.cantidad
            messages.warning(request, 'Solo hay %d unidades disponibles de %s.' % (o.cantidad, o.nombre))
    carrito[clave] = nueva
    request.session['carrito'] = carrito
    messages.success(request, '%s se agregó al carrito.' % o.nombre)
    return redirect('/Carrito')


@login_required
@require_POST
def CarritoActualizar(request):
    carrito = dict(_carrito(request))
    clave = request.POST.get('clave', '')
    try:
        cant = int(request.POST.get('cantidad', '1'))
    except ValueError:
        cant = 1
    if clave in carrito:
        if clave.startswith('p-'):
            p = Producto.objects.filter(id=clave[2:] or 0).first()
            if p and cant > p.cantidad:
                cant = p.cantidad
                messages.warning(request, 'Solo hay %d unidades disponibles.' % p.cantidad)
        if cant < 1:
            carrito.pop(clave)
        else:
            carrito[clave] = min(cant, 99)
    request.session['carrito'] = carrito
    return redirect('/Carrito')


@login_required
@require_POST
def CarritoQuitar(request):
    carrito = dict(_carrito(request))
    carrito.pop(request.POST.get('clave', ''), None)
    request.session['carrito'] = carrito
    return redirect('/Carrito')


@login_required
@require_POST
def CarritoVaciar(request):
    request.session['carrito'] = {}
    return redirect('/Carrito')


# ---------- Pago (DE DEMOSTRACIÓN: no se cobra nada ni se guarda el número de la tarjeta) ----------
METODOS = (('Tarjeta', 'Tarjeta crédito / débito', 'bi-credit-card-2-front'),
           ('Transferencia', 'Transferencia bancaria (PSE)', 'bi-bank'),
           ('Efectivo', 'Efectivo (contra entrega o en tienda)', 'bi-cash-stack'))
BANCOS = ('Bancolombia', 'Davivienda', 'Banco de Bogotá', 'BBVA', 'Nequi', 'Daviplata')
RE_TITULAR = re.compile(r"^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ' .-]{3,40}$")


class SinStock(Exception):
    def __init__(self, clave, nombre, disponibles):
        super().__init__(nombre)
        self.clave, self.nombre, self.disponibles = clave, nombre, disponibles


def _marca_tarjeta(numero):
    if numero.startswith('4'):
        return 'Visa'
    if re.match(r'^(5[1-5]|2[2-7])', numero):
        return 'Mastercard'
    if re.match(r'^3[47]', numero):
        return 'American Express'
    return 'Tarjeta'


def _validar_pago(post):
    """Devuelve (errores, valores, detalle). El número de la tarjeta y el CVV NUNCA se guardan: solo marca y últimos 4 dígitos."""
    metodo = post.get('metodo', '')
    v = {'metodo': metodo, 'tipo_tarjeta': post.get('tipo_tarjeta', 'Crédito'), 'titular': post.get('titular', '').strip(),
         'numero': post.get('numero', '').strip(), 'venc': post.get('venc', '').strip(), 'banco': post.get('banco', '')}
    e, detalle = {}, ''
    if metodo not in [m[0] for m in METODOS]:
        e['metodo'] = 'Seleccione un método de pago.'
    elif metodo == 'Tarjeta':
        numero = re.sub(r'[\s-]', '', v['numero'])
        if v['tipo_tarjeta'] not in ('Crédito', 'Débito'):
            e['tipo_tarjeta'] = 'Seleccione crédito o débito.'
        if not RE_TITULAR.match(v['titular']):
            e['titular'] = 'Escriba el nombre del titular (3 a 40 letras).'
        if not re.fullmatch(r'\d{8,19}', numero):
            e['numero'] = 'Escriba un número de tarjeta (solo dígitos, de 8 a 19). Es una demostración: sirve cualquier número.'
        m = re.fullmatch(r'(0[1-9]|1[0-2])\s*/\s*(\d{2})', v['venc'])
        if not m:
            e['venc'] = 'Use el formato MM/AA (ej. 12/30).'
        if not re.fullmatch(r'\d{3,4}', post.get('cvv', '').strip()):
            e['cvv'] = 'El código de seguridad tiene 3 o 4 dígitos.'
        if not e:
            detalle = '%s %s **** %s' % (v['tipo_tarjeta'], _marca_tarjeta(numero), numero[-4:])
    elif metodo == 'Transferencia':
        if v['banco'] not in BANCOS:
            e['banco'] = 'Seleccione su banco.'
        else:
            detalle = 'PSE - ' + v['banco']
    else:
        detalle = 'Contra entrega o en tienda'
    return e, v, detalle


def _validar_entrega(post, hay_productos):
    """Entrega del pedido: a domicilio (dirección, ciudad y teléfono) o recoger en la tienda. Sin productos solo hay servicios: se atienden en el taller."""
    if not hay_productos:
        return {}, {'entrega': 'Taller'}
    entrega = post.get('entrega', 'Domicilio')
    v = {'entrega': entrega, 'direccion_entrega': post.get('direccion_entrega', '').strip(),
         'ciudad_entrega': post.get('ciudad_entrega', '').strip(), 'telefono_contacto': re.sub(r'[\s-]', '', post.get('telefono_contacto', ''))}
    e = {}
    if entrega not in ('Domicilio', 'Tienda'):
        e['entrega'] = 'Seleccione cómo quiere recibir su pedido.'
    elif entrega == 'Domicilio':
        mn, mx = LIMITES['direccion']
        if len(v['direccion_entrega']) < mn or len(v['direccion_entrega']) > mx:
            e['direccion_entrega'] = 'La dirección debe tener entre %d y %d caracteres.' % (mn, mx)
        if not re.fullmatch(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ' .-]{3,40}", v['ciudad_entrega']):
            e['ciudad_entrega'] = 'Escriba la ciudad (3 a 40 letras).'
        mn, mx = LIMITES['telefono']
        if not (re.fullmatch(r'\+?\d+', v['telefono_contacto']) and mn <= len(v['telefono_contacto']) <= mx):
            e['telefono_contacto'] = 'El teléfono debe tener entre %d y %d dígitos.' % (mn, mx)
    return e, v


def _problemas_stock(items):
    """Artículos del carrito que ya no tienen las unidades pedidas."""
    return [i for i in items if i['stock'] is not None and i['cantidad'] > i['stock']]


def _vista_pago(request, items, e=None, v=None):
    cli = Cliente.objects.filter(usuario=request.user).first()
    if not v:
        v = {'metodo': 'Tarjeta', 'tipo_tarjeta': 'Crédito', 'entrega': 'Domicilio',
             'direccion_entrega': (cli.direccion if cli else '')[:LIMITES['direccion'][1]], 'ciudad_entrega': '',
             'telefono_contacto': (cli.telefono if cli else '')[:LIMITES['telefono'][1]]}
    return render(request, 'Sitio/pago.html', {
        'items': items, 'total': sum(i['subtotal'] for i in items), 'metodos': METODOS, 'bancos': BANCOS,
        'e': e or {}, 'v': v, 'cli': cli, 'hay_productos': any(i['tipo'] == 'p' for i in items),
        'lim_dir': LIMITES['direccion'], 'lim_tel': LIMITES['telefono']})


@login_required
def CarritoPago(request):
    """Paso de pago: resumen del pedido y método de pago."""
    if not _solo_clientes(request):
        return redirect('/Panel')
    if not Cliente.objects.filter(usuario=request.user).exists():
        messages.error(request, 'Complete sus datos (documento, teléfono y dirección) antes de comprar.')
        return redirect('/Panel/perfil')
    items = _items(request)
    if not items:
        messages.error(request, 'Su carrito está vacío.')
        return redirect('/Carrito')
    if _problemas_stock(items):
        messages.warning(request, 'Hay artículos sin stock suficiente. Ajuste las cantidades para continuar.')
        return redirect('/Carrito')
    return _vista_pago(request, items)


@login_required
@require_POST
def CarritoComprar(request):
    """Confirma la compra: valida el pago, descuenta el stock y registra el pedido (todo en una transacción)."""
    if not _solo_clientes(request):
        return redirect('/Panel')
    cli = Cliente.objects.filter(usuario=request.user).first()
    if cli is None:
        messages.error(request, 'Complete sus datos (documento, teléfono y dirección) antes de comprar.')
        return redirect('/Panel/perfil')
    items = _items(request)
    if not items:
        messages.error(request, 'Su carrito está vacío.')
        return redirect('/Carrito')
    errores, valores, detalle = _validar_pago(request.POST)
    e_ent, v_ent = _validar_entrega(request.POST, any(i['tipo'] == 'p' for i in items))
    errores.update(e_ent)
    valores.update(v_ent)
    if errores:
        messages.error(request, 'Revise los datos del pago.')
        return _vista_pago(request, items, errores, valores)
    metodo = valores['metodo']
    pagado = metodo in ('Tarjeta', 'Transferencia')       # la demostración aprueba el pago al instante; el efectivo se cobra al entregar
    try:
        with transaction.atomic():
            total = 0
            filas = []
            for it in sorted(items, key=lambda x: (x['tipo'], x['obj'].id)):    # mismo orden de bloqueo siempre (evita bloqueos cruzados)
                if it['tipo'] == 'p':
                    p = Producto.objects.select_for_update().get(id=it['obj'].id)
                    if it['cantidad'] > p.cantidad:
                        raise SinStock(it['clave'], p.nombre, p.cantidad)
                    p.cantidad -= it['cantidad']
                    p.save(update_fields=['cantidad'])
                    filas.append(dict(producto=p, nombre=p.nombre, cantidad=it['cantidad'], precio=p.precio,
                                      subtotal=p.precio * it['cantidad']))
                else:
                    s = it['obj']
                    filas.append(dict(servicio=s, nombre=s.nombre, cantidad=it['cantidad'], precio=s.precio,
                                      subtotal=s.precio * it['cantidad']))
                total += filas[-1]['subtotal']
            ped = Pedido.objects.create(
                cliente=cli, usuario=request.user, total=total,
                estado='Confirmado' if pagado else 'Pendiente',
                metodo_pago=metodo, estado_pago='Pagado' if pagado else 'Pendiente', detalle_pago=detalle,
                referencia_pago=('APR-' + uuid.uuid4().hex[:8].upper()) if pagado else '',
                fecha_pago=timezone.now() if pagado else None,
                entrega=valores['entrega'],
                direccion_entrega={'Domicilio': valores.get('direccion_entrega', ''), 'Tienda': 'Recoge en la tienda',
                                   'Taller': 'Servicio en el taller'}[valores['entrega']],
                ciudad_entrega=valores.get('ciudad_entrega', '') if valores['entrega'] == 'Domicilio' else '',
                telefono_contacto=valores.get('telefono_contacto', '') if valores['entrega'] == 'Domicilio' else cli.telefono[:15])
            DetallePedido.objects.bulk_create([DetallePedido(pedido=ped, **f) for f in filas])
            _sincronizar_ventas(ped)
    except SinStock as err:
        carrito = dict(_carrito(request))                 # se ajusta el carrito a lo que realmente hay
        if err.disponibles > 0:
            carrito[err.clave] = err.disponibles
        else:
            carrito.pop(err.clave, None)
        request.session['carrito'] = carrito
        if err.disponibles > 0:
            messages.error(request, 'Alguien compró antes que usted: de "%s" solo quedan %d unidades. Ajustamos su carrito; revíselo y pague de nuevo.' % (err.nombre, err.disponibles))
        else:
            messages.error(request, '"%s" se agotó mientras compraba. Lo quitamos de su carrito.' % err.nombre)
        return redirect('/Carrito')
    request.session['carrito'] = {}
    valor = format(total, ',').replace(',', '.')
    if pagado:
        messages.success(request, 'Pago aprobado (modo demostración, no se realizó ningún cobro). Pedido #%d confirmado por $ %s.' % (ped.id, valor))
    else:
        messages.success(request, 'Pedido #%d registrado por $ %s. Pagará en efectivo al recibirlo o en la tienda.' % (ped.id, valor))
    return redirect('/Panel/pedidos')


# =====================================================================
#  PEDIDOS (el cliente ve los suyos; el personal ve y gestiona todos)
# =====================================================================
@login_required
def Pedidos(request):
    rol = rol_de(request.user)
    q = Pedido.objects.select_related('cliente').prefetch_related('detalles').order_by('-id')
    if rol == 'Cliente':
        q = q.filter(cliente__usuario=request.user)
    estado = request.GET.get('estado', '')
    if estado in ESTADOS_PEDIDO:
        q = q.filter(estado=estado)
    pago = request.GET.get('pago', '')
    if pago == 'Pendiente':                              # pedidos que todavía no se han cobrado
        q = q.filter(estado_pago='Pendiente').exclude(estado='Cancelado')
    return render(request, 'Panel/pedidos.html', {'pedidos': q[:100], 'estados': ESTADOS_PEDIDO, 'filtro': estado, 'filtro_pago': pago})


@login_required
@require_POST
def PedidoEstado(request):
    rol = rol_de(request.user)
    ped = Pedido.objects.filter(id=request.POST.get('id') or 0).prefetch_related('detalles').first()
    nuevo = request.POST.get('estado', '')
    if ped is None or nuevo not in ESTADOS_PEDIDO:
        messages.error(request, 'El pedido o el estado no son válidos.')
    elif rol == 'Cliente' and not (ped.cliente.usuario_id == request.user.id and ped.estado == 'Pendiente' and nuevo == 'Cancelado'):
        messages.error(request, 'Solo puede cancelar sus pedidos que estén pendientes.')
    elif ped.estado == 'Cancelado':
        messages.error(request, 'Un pedido cancelado ya no se puede modificar.')
    elif ped.estado == 'Entregado' and nuevo == 'Cancelado':
        messages.error(request, 'Un pedido ya entregado no se puede cancelar.')
    else:
        with transaction.atomic():
            ped = Pedido.objects.select_for_update().get(id=ped.id)          # evita cancelar dos veces a la vez
            if ped.estado == 'Cancelado':
                messages.error(request, 'Un pedido cancelado ya no se puede modificar.')
                return redirect('/Panel/pedidos')
            if nuevo == 'Cancelado':                         # se devuelven las unidades al inventario
                for d in ped.detalles.all():
                    if d.producto_id:
                        Producto.objects.filter(id=d.producto_id).update(cantidad=F('cantidad') + d.cantidad)
                ped.estado_pago = 'Reembolsado' if ped.estado_pago == 'Pagado' else 'Anulado'
            elif nuevo == 'Entregado' and ped.estado_pago == 'Pendiente':   # el efectivo se cobra al entregar
                ped.estado_pago = 'Pagado'
                ped.fecha_pago = timezone.now()
                ped.referencia_pago = ped.referencia_pago or ('EFE-%06d' % ped.id)
            ped.estado = nuevo
            ped.save(update_fields=['estado', 'estado_pago', 'fecha_pago', 'referencia_pago'])
            _sincronizar_ventas(ped)
        messages.success(request, 'Pedido #%d: estado actualizado a %s.' % (ped.id, nuevo))
    return redirect('/Panel/pedidos')


@requiere_rol(*STAFF)
@require_POST
def PedidoPago(request):
    """El personal registra que recibió el pago (efectivo)."""
    with transaction.atomic():
        ped = Pedido.objects.select_for_update().filter(id=request.POST.get('id') or 0).first()
        if ped is None:
            messages.error(request, 'El pedido no existe.')
        elif ped.estado == 'Cancelado' or ped.estado_pago != 'Pendiente':
            messages.error(request, 'Este pedido no tiene un pago pendiente.')
        else:
            ped.estado_pago = 'Pagado'
            ped.fecha_pago = timezone.now()
            ped.referencia_pago = ped.referencia_pago or ('EFE-%06d' % ped.id)
            if ped.estado == 'Pendiente':
                ped.estado = 'Confirmado'
            ped.save(update_fields=['estado', 'estado_pago', 'fecha_pago', 'referencia_pago'])
            _sincronizar_ventas(ped)
            messages.success(request, 'Pedido #%d: pago registrado como recibido.' % ped.id)
    return redirect('/Panel/pedidos')


# =====================================================================
#  MENSAJES DE CONTACTO (personal)
# =====================================================================
@requiere_rol(*STAFF)
def Mensajes(request):
    return render(request, 'Panel/mensajes.html', {'mensajes': Mensaje.objects.order_by('-id')[:100]})


@requiere_rol(*STAFF)
@require_POST
def MensajeAccion(request):
    m = Mensaje.objects.filter(id=request.POST.get('id') or 0).first()
    if m is None:
        messages.error(request, 'El mensaje no existe.')
    elif request.POST.get('accion') == 'eliminar':
        m.delete()
        messages.success(request, 'Mensaje eliminado.')
    else:
        m.leido = True
        m.save(update_fields=['leido'])
    return redirect('/Panel/mensajes')


# =====================================================================
#  PANEL (dashboard según el rol)
# =====================================================================
def _rango_mes(y, m):
    """Inicio y fin del mes (con zona horaria). Se evita __year/__month: MySQL necesita tablas de zonas horarias para eso."""
    ini = timezone.make_aware(datetime(y, m, 1))
    fin = timezone.make_aware(datetime(y + (m == 12), 1 if m == 12 else m + 1, 1))
    return ini, fin


def _sincronizar_ventas(ped):
    """Refleja el pedido en el módulo Ventas: un renglón por producto o servicio mientras esté pagado y no cancelado."""
    Venta.objects.filter(pedido=ped).delete()
    if ped.estado_pago == 'Pagado' and ped.estado != 'Cancelado':
        fecha = ped.fecha.strftime('%Y-%m-%d')
        for d in ped.detalles.all():
            Venta.objects.create(cliente=ped.cliente, producto_id=d.producto_id, concepto=d.nombre, usuario=ped.usuario,
                                 cantidad=d.cantidad, total=d.subtotal, fecha=fecha, estado='Pagada', pedido=ped)


def _pedidos_mes(y, m):
    ini, fin = _rango_mes(y, m)
    return Pedido.objects.filter(fecha__gte=ini, fecha__lt=fin).filter(estado_pago='Pagado').exclude(estado='Cancelado').aggregate(t=Sum('total'))['t'] or 0


def _meses(n=6):
    hoy = date.today()
    y, m = hoy.year, hoy.month
    lista = []
    for _ in range(n):
        lista.append((y, m))
        m -= 1
        if m == 0:
            y, m = y - 1, 12
    return lista[::-1]


@login_required
def home(request):
    rol = rol_de(request.user)
    ctx = {}
    datos = {}
    if rol in STAFF:
        meses = _meses()
        etiquetas, ventas_m, pedidos_m = [], [], []
        for y, m in meses:
            etiquetas.append('%02d/%d' % (m, y))
            ventas_m.append(Venta.objects.filter(pedido__isnull=True, fecha__startswith='%d-%02d' % (y, m)).aggregate(t=Sum('total'))['t'] or 0)
            pedidos_m.append(_pedidos_mes(y, m))
        cats = list(Producto.objects.values('categoria').annotate(n=Count('id')).order_by('-n'))
        est = {e['estado']: e['n'] for e in Pedido.objects.values('estado').annotate(n=Count('id'))}
        met = {m['metodo_pago']: m['n'] for m in Pedido.objects.exclude(estado='Cancelado').values('metodo_pago').annotate(n=Count('id'))}
        datos = {'met_nombres': [m[0] for m in METODOS], 'met_n': [met.get(m[0], 0) for m in METODOS], 'meses': etiquetas, 'ventas': ventas_m, 'pedidos': pedidos_m,
                 'cat_nombres': [c['categoria'] for c in cats], 'cat_n': [c['n'] for c in cats],
                 'est_nombres': list(ESTADOS_PEDIDO), 'est_n': [est.get(e, 0) for e in ESTADOS_PEDIDO]}
        mes = date.today().strftime('%Y-%m')
        ctx.update({
            'n_clientes': Cliente.objects.count(), 'n_productos': Producto.objects.count(),
            'n_servicios': Servicio.objects.count(), 'n_ventas': Venta.objects.count(),
            'n_usuarios': User.objects.count(), 'n_pendientes': Pedido.objects.filter(estado='Pendiente').count(),
            'n_mensajes': Mensaje.objects.filter(leido=False).count(),
            'total_mes': (Venta.objects.filter(pedido__isnull=True, fecha__startswith=mes).aggregate(t=Sum('total'))['t'] or 0)
                         + _pedidos_mes(date.today().year, date.today().month),
            'n_por_cobrar': Pedido.objects.filter(estado_pago='Pendiente').exclude(estado='Cancelado').count(),
            'total_por_cobrar': Pedido.objects.filter(estado_pago='Pendiente').exclude(estado='Cancelado').aggregate(t=Sum('total'))['t'] or 0,
            'agotados': Producto.objects.filter(cantidad=0).count(),
            'bajo_stock': Producto.objects.filter(cantidad__lt=5).order_by('cantidad')[:5],
            'ultimas': Venta.objects.select_related('cliente', 'producto').order_by('-id')[:5],
            'ultimos_pedidos': Pedido.objects.select_related('cliente').order_by('-id')[:5],
        })
    else:
        mis = Pedido.objects.filter(cliente__usuario=request.user)
        est = {e['estado']: e['n'] for e in mis.values('estado').annotate(n=Count('id'))}
        datos = {'est_nombres': list(ESTADOS_PEDIDO), 'est_n': [est.get(e, 0) for e in ESTADOS_PEDIDO]}
        ctx.update({
            'mis_n': mis.count(), 'mis_pendientes': mis.filter(estado='Pendiente').count(),
            'mis_gastado': mis.exclude(estado='Cancelado').aggregate(t=Sum('total'))['t'] or 0,
            'mis_ultimos': mis.order_by('-id')[:5],
            'perfil_completo': Cliente.objects.filter(usuario=request.user).exists(),
        })
    ctx['datos'] = datos
    return render(request, 'Panel/home.html', ctx)
