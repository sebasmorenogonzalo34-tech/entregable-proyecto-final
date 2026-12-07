"""Cuenta de usuario y compras: inicio de sesión, registro, perfil, carrito, pedidos, mensajes y panel (dashboard)."""
import json
from datetime import date, datetime

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group, User
from django.db import IntegrityError, transaction
from django.db.models import Count, Sum
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from Xportbike.models import Categoria, Cliente, DetallePedido, Mensaje, Pedido, Producto, Servicio, Venta
from Xportbike.seguridad import ADMIN, LIMITES, STAFF, TIPOS_DOC, requiere_rol, rol_de, validar_campos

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
    return render(request, 'Sitio/carrito.html', {'items': items, 'total': sum(i['subtotal'] for i in items)})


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


@login_required
@require_POST
def CarritoComprar(request):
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
    try:
        with transaction.atomic():
            total = 0
            filas = []
            for it in items:
                if it['tipo'] == 'p':
                    p = Producto.objects.select_for_update().get(id=it['obj'].id)
                    if it['cantidad'] > p.cantidad:
                        raise ValueError('No hay suficientes unidades de %s (disponibles: %d).' % (p.nombre, p.cantidad))
                    p.cantidad -= it['cantidad']
                    p.save(update_fields=['cantidad'])
                    filas.append(dict(producto=p, nombre=p.nombre, cantidad=it['cantidad'], precio=p.precio,
                                      subtotal=p.precio * it['cantidad']))
                else:
                    s = it['obj']
                    filas.append(dict(servicio=s, nombre=s.nombre, cantidad=it['cantidad'], precio=s.precio,
                                      subtotal=s.precio * it['cantidad']))
                total += filas[-1]['subtotal']
            ped = Pedido.objects.create(cliente=cli, usuario=request.user, total=total, estado='Pendiente')
            DetallePedido.objects.bulk_create([DetallePedido(pedido=ped, **f) for f in filas])
    except ValueError as err:
        messages.error(request, str(err))
        return redirect('/Carrito')
    request.session['carrito'] = {}
    messages.success(request, 'Pedido #%d registrado por $ %s. Pronto nos pondremos en contacto.' % (ped.id, format(total, ',').replace(',', '.')))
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
    return render(request, 'Panel/pedidos.html', {'pedidos': q[:100], 'estados': ESTADOS_PEDIDO, 'filtro': estado})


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
    else:
        with transaction.atomic():
            if nuevo == 'Cancelado':                         # se devuelven las unidades al inventario
                for d in ped.detalles.all():
                    if d.producto_id:
                        Producto.objects.filter(id=d.producto_id).update(cantidad=d.producto.cantidad + d.cantidad)
            ped.estado = nuevo
            ped.save(update_fields=['estado'])
        messages.success(request, 'Pedido #%d: estado actualizado a %s.' % (ped.id, nuevo))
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


def _pedidos_mes(y, m):
    ini, fin = _rango_mes(y, m)
    return Pedido.objects.filter(fecha__gte=ini, fecha__lt=fin).exclude(estado='Cancelado').aggregate(t=Sum('total'))['t'] or 0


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
            ventas_m.append(Venta.objects.filter(fecha__startswith='%d-%02d' % (y, m)).aggregate(t=Sum('total'))['t'] or 0)
            pedidos_m.append(_pedidos_mes(y, m))
        cats = list(Producto.objects.values('categoria').annotate(n=Count('id')).order_by('-n'))
        est = {e['estado']: e['n'] for e in Pedido.objects.values('estado').annotate(n=Count('id'))}
        datos = {'meses': etiquetas, 'ventas': ventas_m, 'pedidos': pedidos_m,
                 'cat_nombres': [c['categoria'] for c in cats], 'cat_n': [c['n'] for c in cats],
                 'est_nombres': list(ESTADOS_PEDIDO), 'est_n': [est.get(e, 0) for e in ESTADOS_PEDIDO]}
        mes = date.today().strftime('%Y-%m')
        ctx.update({
            'n_clientes': Cliente.objects.count(), 'n_productos': Producto.objects.count(),
            'n_servicios': Servicio.objects.count(), 'n_ventas': Venta.objects.count(),
            'n_usuarios': User.objects.count(), 'n_pendientes': Pedido.objects.filter(estado='Pendiente').count(),
            'n_mensajes': Mensaje.objects.filter(leido=False).count(),
            'total_mes': (Venta.objects.filter(fecha__startswith=mes).aggregate(t=Sum('total'))['t'] or 0)
                         + _pedidos_mes(date.today().year, date.today().month),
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
