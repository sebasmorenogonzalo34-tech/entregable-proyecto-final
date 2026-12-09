import copy
import json
import os
import re
import uuid
from datetime import date

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.models import Group, User
from django.core.exceptions import ValidationError
from django.core.files.storage import FileSystemStorage
from django.core.serializers import serialize
from django.contrib.auth.views import redirect_to_login
from django.core.validators import validate_email
from django.db import DatabaseError, IntegrityError, connection, transaction
from django.db.models import ProtectedError, Sum
from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.clickjacking import xframe_options_sameorigin
from django.views.decorators.http import require_POST

from Xportbike.models import Categoria, Cliente, Mensaje, Producto, Servicio, Venta
from Xportbike.seguridad import ADMIN, ROLES, STAFF, errores_clave, requiere_rol, rol_de
from Xportbike.info_productos import ICONO_CATEGORIA, PALETA_CATEGORIA, paneles_producto
from Xportbike.modelos3d import MODELOS

CATEGORIAS = ['Motos', 'Cascos', 'Indumentaria', 'Repuestos', 'Accesorios']
EXT_IMG = ('.jpg', '.jpeg', '.png', '.gif', '.webp')
MAX_IMG = 3 * 1024 * 1024  # 3 MB


# =====================================================================
#  Funciones auxiliares (validaciones e imágenes)
# =====================================================================
def a_entero(txt, minimo=0):
    """Devuelve el número entero o None si no es válido / es menor al mínimo."""
    try:
        n = int(str(txt).strip())
    except (ValueError, TypeError):
        return None
    return n if n >= minimo else None


def fecha_ok(txt):
    try:
        date.fromisoformat(txt)
        return True
    except (ValueError, TypeError):
        return False


def email_ok(txt):
    try:
        validate_email(txt)
        return True
    except ValidationError:
        return False


def validar_imagen(archivo):
    """None si la imagen es válida, de lo contrario el mensaje de error."""
    ext = os.path.splitext(archivo.name)[1].lower()
    if ext not in EXT_IMG:
        return 'La foto debe ser JPG, PNG, GIF o WEBP.'
    if archivo.size > MAX_IMG:
        return 'La foto no debe superar los 3 MB.'
    return None


def almacen(carpeta):
    # location dentro FileSystemStorage(location) ubicacion diferente
    return FileSystemStorage(location=os.path.join(str(settings.MEDIA_ROOT), carpeta),
                             base_url=settings.MEDIA_URL + carpeta + '/')


def guardar_imagen(archivo, carpeta):
    """Guarda la foto en Public/Img/<carpeta> y devuelve el nombre del archivo."""
    ext = os.path.splitext(archivo.name)[1].lower()
    return almacen(carpeta).save(uuid.uuid4().hex[:16] + ext, archivo)


def borrar_imagen(nombre, carpeta):
    if nombre:
        almacen(carpeta).delete(nombre)


# ---------- Modelos 3D subidos desde el panel (Public/Modelos/subidos/subido_<id>.glb) ----------
MAX_GLB = 30 * 1024 * 1024  # 30 MB
CARPETA_GLB = os.path.join(str(settings.STATICFILES_DIRS[0]), 'Modelos', 'subidos')


def es_subido(slug):
    return bool(re.fullmatch(r'subido_[0-9a-f]{12}', slug or ''))


def modelo_de(slug):
    """Datos del modelo 3D: uno de los 13 predefinidos o uno subido desde el panel (ficha genérica)."""
    if slug in MODELOS:
        return MODELOS[slug]
    if es_subido(slug) and os.path.isfile(os.path.join(CARPETA_GLB, slug + '.glb')):
        return {'archivo': 'subidos/%s.glb' % slug, 'marca': '', 'nombre': '', 'anio': '',
                'centro': [0, 0, 0], 'objetivo': [0, 0, 0], 'orbita_inicial': '30deg 75deg auto', 'partes': []}
    return None


def validar_glb(archivo):
    """None si el archivo es un .glb válido, de lo contrario el mensaje de error."""
    if os.path.splitext(archivo.name)[1].lower() != '.glb':
        return 'El modelo 3D debe ser un archivo .glb.'
    if archivo.size > MAX_GLB:
        return 'El modelo 3D no debe superar los 30 MB.'
    archivo.seek(0)
    cabecera = archivo.read(12)
    archivo.seek(0)
    if len(cabecera) < 12 or cabecera[:4] != b'glTF' or int.from_bytes(cabecera[4:8], 'little') != 2:
        return 'El archivo no es un modelo GLB válido.'
    return None


def guardar_glb(archivo):
    """Guarda el .glb y devuelve su identificador (se guarda en producto.modelo3d)."""
    slug = 'subido_' + uuid.uuid4().hex[:12]
    os.makedirs(CARPETA_GLB, exist_ok=True)
    with open(os.path.join(CARPETA_GLB, slug + '.glb'), 'wb') as f:
        for trozo in archivo.chunks():
            f.write(trozo)
    return slug


def borrar_glb(slug):
    if es_subido(slug):
        ruta = os.path.join(CARPETA_GLB, slug + '.glb')
        if os.path.isfile(ruta):
            os.remove(ruta)


def modelo_valido(slug, actual=''):
    """El modelo elegido debe ser uno predefinido o el subido que el producto ya tiene."""
    return not slug or slug in MODELOS or (es_subido(slug) and slug == actual)


def con_mensaje(request, errores):
    """Registra los errores como mensajes (SweetAlert) y devuelve el texto para <h5>."""
    for e in errores:
        messages.error(request, e)
    return ' | '.join(errores)


# Color de cada parte de la moto (matiz HSL): al seleccionarla, la tarjeta cambia de color con una transición
TONOS_PARTES = {'motor': 8, 'rueda_del': 215, 'rueda_tras': 250, 'faro': 45, 'horquilla': 175,
                'manubrio': 275, 'tanque': 320, 'asiento': 140, 'escape': 24, 'medidas': 195}
DIAPOSITIVAS = ['motor', 'rueda_del', 'faro', 'horquilla', 'tanque', 'escape', 'medidas']   # las que salen en la tarjeta deslizable


# ---------- Fotos reales de las motos (carpeta Public/Img/motos/<modelo>/) ----------
EXT_FOTO = ('.jpg', '.jpeg', '.png', '.webp')


def fotos_moto(slug):
    """Rutas estáticas de las fotos de una moto, en orden (1.jpg, 2.jpg...). La primera es la portada."""
    if not slug:
        return []
    carpeta = os.path.join(str(settings.STATICFILES_DIRS[0]), 'Img', 'motos', slug)
    if not os.path.isdir(carpeta):
        return []
    nombres = [n for n in os.listdir(carpeta) if n.lower().endswith(EXT_FOTO) and not n.lower().startswith('render.')]
    nombres.sort(key=lambda n: [int(t) if t.isdigit() else t.lower() for t in re.split(r'(\d+)', n)])
    return ['Img/motos/%s/%s' % (slug, n) for n in nombres]


def fotos_producto(p):
    """Fotos extra de un producto que no es moto: carpeta Img/productos/<nombre de la foto sin extensión>/ (1.webp, 2.webp...)."""
    if p.modelo3d or not p.foto:
        return []
    stem = os.path.splitext(p.foto)[0]
    carpeta = os.path.join(str(settings.STATICFILES_DIRS[0]), 'Img', 'productos', stem)
    if not os.path.isdir(carpeta):
        return []
    nombres = [n for n in os.listdir(carpeta) if n.lower().endswith(EXT_FOTO)]
    nombres.sort(key=lambda n: [int(t) if t.isdigit() else t.lower() for t in re.split(r'(\d+)', n)])
    return ['Img/productos/%s/%s' % (stem, n) for n in nombres]


# Color de fondo de cada moto (matiz, intensidad 0-100): sale del color real de la moto
PALETA_MOTO = {
    '2008_kawasaki_ninja_zx-10r-em': (140, 45),             # negra con detalles verdes
    '2011_yamaha_xj6f': (352, 100),                         # roja
    '2017_suzuki_gsx-r_600': (212, 100),                    # azul Suzuki
    '2021_kawasaki_ninja_h2r': (135, 55),                   # negra con verde
    '2023_honda_crf1100l_africa_twin': (356, 85),           # roja/azul/blanca
    '2024_ducati_streetfighter_v4_s': (4, 100),             # rojo Ducati
    '2025_yamaha_mt-09_sp_v4': (22, 100),                   # naranja
    'aprilia_rsv4': (218, 40),                              # blanca: fondo gris azulado
    'bmw_s1000_rr': (346, 90),                              # roja y negra
    'honda_cbr650r': (0, 30),                               # negra
    'honda_nr750_1994': (10, 100),                          # roja clásica
    'mv_agusta_brutale_1000_serie_oro_2019': (36, 85),      # roja con dorado
    'yamaha_yzf-r1_race': (228, 40),                        # negra/plata
}
# fotos tomadas sobre fondo blanco: se mezclan con el color de la tarjeta para que el blanco desaparezca
FOTOS_FONDO_BLANCO = {'2011_yamaha_xj6f'}
OFFSET_PARTES = {'motor': 0, 'rueda_del': -14, 'rueda_tras': 14, 'faro': 26, 'horquilla': -26, 'manubrio': 10,
                 'tanque': 20, 'asiento': -10, 'escape': 0, 'medidas': -18}


def paleta_moto(slug):
    return PALETA_MOTO.get(slug, (4, 100))


def render_moto(slug):
    """Imagen recortada de la moto (se genera una vez en /Renders desde el modelo 3D)."""
    if slug and os.path.isfile(os.path.join(str(settings.STATICFILES_DIRS[0]), 'Img', 'motos', slug, 'render.png')):
        return 'Img/motos/%s/render.png' % slug
    return None


TIPO_MOTO = {'brutale': 'naked', 'mt-09': 'naked', 'streetfighter': 'naked', 'africa_twin': 'multi', 'xj6f': 'multi'}


def tipo_moto(slug):
    for k, t in TIPO_MOTO.items():
        if k in slug:
            return t
    return 'deportiva'


def preparar(p):
    """Agrega al producto: .fotos (galería), .img (imagen para tarjetas, None si es una moto sin foto) y .marca."""
    p.fotos = fotos_moto(p.modelo3d) or fotos_producto(p)
    p.recorte = bool(p.fotos) and not p.modelo3d      # fotos de producto con fondo transparente
    p.render = render_moto(p.modelo3d)
    p.hue, p.sat = paleta_moto(p.modelo3d) if p.modelo3d else PALETA_CATEGORIA.get(p.categoria, (4, 80))
    p.tipo = tipo_moto(p.modelo3d) if p.modelo3d else ''
    p.icono = ICONO_CATEGORIA.get(p.categoria, 'bi-box-seam')
    p.multiplicar = p.modelo3d in FOTOS_FONDO_BLANCO
    p.marca = (modelo_de(p.modelo3d) or {}).get('marca', '')
    p.archivo = (modelo_de(p.modelo3d) or {}).get('archivo', '')   # modelo .glb (para precargarlo al pasar el mouse)
    if p.fotos:
        p.img = p.fotos[0]
    elif p.modelo3d and p.foto.startswith('moto_'):
        p.img = None                      # solo hay render 3D: no se muestra en el inicio
    else:
        p.img = 'Img/productos/' + p.foto  # foto subida desde el panel o producto sin 3D
    return p


# =====================================================================
#  SITIO WEB - vista cliente final (público)
# =====================================================================
def Inicio(request):
    servicios = Servicio.objects.order_by('-id')[:3]
    productos = [preparar(p) for p in Producto.objects.filter(modelo3d='').order_by('-id')[:8]]   # las motos con 3D ya salen arriba, en "Explora en 3D"
    motos3d = [preparar(p) for p in Producto.objects.exclude(modelo3d='').order_by('id')]
    motos3d.sort(key=lambda m: 0 if m.fotos else 1)      # primero las que ya tienen foto (el orden se conserva)
    galeria = [m for m in motos3d if m.fotos]
    marcas = []
    vistas = set()
    for m in motos3d:                                  # marcas de las motos que se venden, sin repetir
        if m.marca and m.marca not in vistas:
            vistas.add(m.marca)
            slug = m.marca.lower().replace(' ', '_')
            hay_logo = os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Public', 'Img', 'marcas', slug + '.png'))
            marcas.append({'nombre': m.marca, 'logo': 'Img/marcas/%s.png' % slug if hay_logo else ''})
    return render(request, 'Sitio/inicio.html', {'servicios': servicios, 'productos': productos, 'motos3d': motos3d, 'galeria': galeria, 'marcas': marcas, 'precarga': False})


def Serviciosweb(request):
    servicios = Servicio.objects.order_by('-id')
    return render(request, 'Sitio/servicios.html', {'servicios': servicios})


def Productosweb(request):
    cat = request.GET.get('cat', '')
    productos = Producto.objects.order_by('-id')
    if cat in CATEGORIAS:
        productos = productos.filter(categoria=cat)
    else:
        cat = ''
    return render(request, 'Sitio/productos.html',
                  {'productos': [preparar(p) for p in productos], 'categorias': CATEGORIAS, 'cat': cat})


def Contacto(request):
    if not request.user.is_authenticated:
        if request.method == "POST":
            messages.error(request, 'Para enviar un mensaje debe iniciar sesión o crear una cuenta.')
            return redirect_to_login('/Contactenos', '/User/login')
        return render(request, 'Sitio/contacto.html')
    if request.method == "POST":
        d = {c: request.POST.get(c, '').strip() for c in ('nombre', 'email', 'asunto', 'mensaje')}
        errores = []
        if not (3 <= len(d['nombre']) <= 60):
            errores.append('El nombre debe tener entre 3 y 60 caracteres.')
        if not (len(d['email']) <= 60 and email_ok(d['email'])):
            errores.append('Escriba un correo válido (máximo 60 caracteres).')
        if not (3 <= len(d['asunto']) <= 80):
            errores.append('El asunto debe tener entre 3 y 80 caracteres.')
        if not (10 <= len(d['mensaje']) <= 1000):
            errores.append('El mensaje debe tener entre 10 y 1000 caracteres.')
        if errores:
            messages.error(request, ' '.join(errores))
            return render(request, 'Sitio/contacto.html', {'v': d})
        Mensaje.objects.create(**d)
        messages.success(request, 'Mensaje enviado. Le responderemos muy pronto.')
        return redirect('/Contactenos')
    previo = {'nombre': (request.user.get_full_name() or request.user.username)[:60],
              'email': (request.user.email or '')[:60]}
    return render(request, 'Sitio/contacto.html', {'v': previo})


def Quienes(request):
    return render(request, 'Sitio/quienes.html')


@xframe_options_sameorigin          # la ficha se muestra dentro de la misma página (iframe del mismo sitio)
def Motodetalle(request, idpro):
    """Detalle de un producto; si tiene modelo 3D se muestra el visor interactivo."""
    producto = Producto.objects.filter(id=a_entero(idpro, 1) or 0).first()
    if producto is None:
        messages.error(request, 'El producto no existe.')
        return redirect('/Productos')
    producto = preparar(producto)
    otras = [preparar(p) for p in Producto.objects.exclude(id=producto.id).exclude(modelo3d='').order_by('?')[:3]]
    modelo = copy.deepcopy(modelo_de(producto.modelo3d))
    diapos = []
    if modelo:
        modelo['hue0'] = producto.hue
        modelo['sat0'] = producto.sat
        por_id = {}
        for parte in modelo['partes']:
            parte['hue'] = (producto.hue + OFFSET_PARTES.get(parte['id'], 0)) % 360
            por_id[parte['id']] = parte
        for i, pid in enumerate([d for d in DIAPOSITIVAS if d in por_id]):
            parte = por_id[pid]
            datos = parte['datos']
            diapos.append({
                'id': pid, 'titulo': parte['titulo'], 'icono': parte['icono'], 'hue': parte['hue'], 'n': i + 1,
                'etiqueta': datos[0][0] if datos else '', 'principal': datos[0][1] if datos else '',
                'resto': datos[1:5], 'foto': producto.fotos[i % len(producto.fotos)] if producto.fotos else None,
            })
    info = [] if modelo else paneles_producto(producto)
    for i, d in enumerate(info):
        d['hue'] = (producto.hue + (0, 14, -14, 26)[i % 4]) % 360
    if not modelo:
        otras = [preparar(p) for p in Producto.objects.exclude(id=producto.id).filter(categoria=producto.categoria).order_by('?')[:3]] or otras
    return render(request, 'Sitio/moto.html',
                  {'meta_desc': (producto.descripcion or '')[:155], 'producto': producto, 'modelo': modelo, 'otras': otras, 'diapos': diapos, 'info': info,
                   'precarga': False, 'embed': request.GET.get('embed') == '1',
                   'qs': '?embed=1' if request.GET.get('embed') == '1' else ''})


# ---------- Generador de imágenes de las motos (se usa una sola vez, solo con DEBUG) ----------
def Renders(request):
    """Abre cada modelo 3D, toma una imagen con fondo transparente y la guarda en Public/Img/motos/<moto>/render.png"""
    if not settings.DEBUG:
        return HttpResponse(status=404)
    lista = [{'slug': k, 'archivo': v['archivo'], 'nombre': v['marca'] + ' ' + v['nombre'], 'orbita': v['orbita_inicial'],
              'existe': bool(render_moto(k))} for k, v in MODELOS.items()]
    return render(request, 'Sitio/renders.html', {'lista': lista})


@require_POST
def RenderGuardar(request, slug):
    if not settings.DEBUG or slug not in MODELOS or 'img' not in request.FILES:
        return HttpResponse(status=400)
    carpeta = os.path.join(str(settings.STATICFILES_DIRS[0]), 'Img', 'motos', slug)
    os.makedirs(carpeta, exist_ok=True)
    with open(os.path.join(carpeta, 'render.png'), 'wb') as f:
        for trozo in request.FILES['img'].chunks():
            f.write(trozo)
    return HttpResponse('ok')


# =====================================================================
#  MÓDULO CLIENTES  (procedimientos almacenados: connection.cursor())
# =====================================================================
CAMPOS_CLI = ('nombre', 'documento', 'telefono', 'email', 'direccion')


def validar_cliente(d):
    errores = []
    if not all(d[c] for c in CAMPOS_CLI):
        return ['Señor usuario falta datos']
    if len(d['nombre']) < 3 or len(d['nombre']) > 100:
        errores.append('El nombre debe tener entre 3 y 100 caracteres.')
    if not re.match(r'^[0-9A-Za-z-]{5,20}$', d['documento']):
        errores.append('El documento debe tener entre 5 y 20 caracteres (letras, números o guion).')
    if not re.match(r'^[0-9+\s()-]{7,20}$', d['telefono']):
        errores.append('El teléfono no es válido.')
    if not email_ok(d['email']) or len(d['email']) > 50:
        errores.append('El correo electrónico no es válido.')
    if len(d['direccion']) > 150:
        errores.append('La dirección no puede superar 150 caracteres.')
    return errores


@requiere_rol(*STAFF)
def Cliinsertar(request):
    if request.method == "POST":  # validar que viene por post
        d = {c: request.POST.get(c, '').strip() for c in CAMPOS_CLI}
        errores = validar_cliente(d)
        if not errores:
            try:
                with connection.cursor() as insertar:
                    # nombre del procedimiento almacenado
                    insertar.execute("call p_insertarcliente(%s,%s,%s,%s,%s)", [d[c] for c in CAMPOS_CLI])
                messages.success(request, 'Cliente registrado correctamente.')
                return redirect('/Cliente/mostrar')
            except IntegrityError:
                errores.append('Ya existe un cliente con ese documento.')
            except DatabaseError:
                errores.append('No se pudo guardar el cliente, intente de nuevo.')
        d['mensa'] = con_mensaje(request, errores)
        return render(request, 'Clientes/insertar.html', d)
    return render(request, 'Clientes/insertar.html')


@requiere_rol(*STAFF)
def Climostrar(request):
    with connection.cursor() as mostrar:
        mostrar.execute("call p_mostrarclientes()")
        # nombre del procedimiento almacenado
        datos = mostrar.fetchall()
    return render(request, 'Clientes/mostrar.html', {'mostrar': datos})


@requiere_rol(*STAFF)
def Clieditar(request, idcli):
    if a_entero(idcli, 1) is None:
        messages.error(request, 'Cliente no válido.')
        return redirect('/Cliente/mostrar')
    if request.method == "POST":
        d = {c: request.POST.get(c, '').strip() for c in CAMPOS_CLI}
        errores = validar_cliente(d)
        if not errores:
            try:
                with connection.cursor() as editar:
                    editar.execute("call p_editarcliente(%s,%s,%s,%s,%s,%s)",
                                   [d[c] for c in CAMPOS_CLI] + [idcli])
                messages.success(request, 'Cliente actualizado correctamente.')
                return redirect('/Cliente/mostrar')
            except IntegrityError:
                errores.append('Ya existe otro cliente con ese documento.')
            except DatabaseError:
                errores.append('No se pudo actualizar el cliente, intente de nuevo.')
        con_mensaje(request, errores)
        cli = (idcli, d['nombre'], d['documento'], d['telefono'], d['email'], d['direccion'])
        return render(request, 'Clientes/editar.html', {'cli': cli, 'mensa': ' | '.join(errores)})
    with connection.cursor() as consulta:
        consulta.execute("call p_consucliente(%s)", [idcli])
        cli = consulta.fetchone()
    if cli is None:
        messages.error(request, 'El cliente no existe.')
        return redirect('/Cliente/mostrar')
    return render(request, 'Clientes/editar.html', {'cli': cli})


@requiere_rol(*STAFF)
@require_POST
def Clieliminar(request):
    idcli = request.POST.get('idcli')
    if a_entero(idcli, 1) is None:
        messages.error(request, 'Cliente no válido.')
        return redirect('/Cliente/mostrar')
    try:
        with connection.cursor() as eliminar:
            eliminar.execute("call p_eliminarcliente(%s)", [idcli])
            # nombre del procedimiento almacenado
        messages.success(request, 'Cliente eliminado correctamente.')
    except IntegrityError:
        messages.error(request, 'No se puede eliminar: el cliente tiene ventas registradas.')
    except DatabaseError:
        messages.error(request, 'No se pudo eliminar el cliente.')
    return redirect('/Cliente/mostrar')


# =====================================================================
#  MÓDULO PRODUCTOS  (ORM + FileSystemStorage para la foto)
# =====================================================================
def lista_modelos():
    """(slug, texto) de los modelos 3D disponibles para el formulario de productos."""
    return [(k, '%s %s %s' % (v['marca'], v['nombre'], v['anio'])) for k, v in MODELOS.items()]


def leer_producto(request):
    d = {c: request.POST.get(c, '').strip()
         for c in ('nombre', 'categoria', 'precio', 'cantidad', 'descripcion', 'fecha')}
    return d


def validar_producto(d):
    if not all(d.values()):
        return ['Señor usuario falta datos']
    errores = []
    if len(d['nombre']) < 3 or len(d['nombre']) > 60:
        errores.append('El nombre debe tener entre 3 y 60 caracteres.')
    if d['categoria'] not in CATEGORIAS:
        errores.append('Seleccione una categoría válida.')
    if a_entero(d['precio'], 1) is None:
        errores.append('El precio debe ser un número entero mayor a 0.')
    if a_entero(d['cantidad'], 0) is None:
        errores.append('La cantidad debe ser un número entero (0 o más).')
    if len(d['descripcion']) > 250:
        errores.append('La descripción no puede superar 250 caracteres.')
    if not fecha_ok(d['fecha']):
        errores.append('La fecha no es válida.')
    return errores


@requiere_rol(*STAFF)
def Produinsertar(request):
    contexto = {'categorias': CATEGORIAS, 'hoy': date.today().isoformat(), 'modelos': lista_modelos()}
    if request.method == "POST":  # validar que viene por post
        d = leer_producto(request)
        foto = request.FILES.get('foto')
        modelo3d = request.POST.get('modelo3d', '').strip()
        glb = request.FILES.get('glb')
        errores = validar_producto(d)
        if not modelo_valido(modelo3d):
            errores.append('El modelo 3D seleccionado no es válido.')
        if glb is not None:
            e = validar_glb(glb)
            if e:
                errores.append(e)
        if foto is None:
            errores.append('Debe seleccionar la foto del producto.')
        else:
            e = validar_imagen(foto)
            if e:
                errores.append(e)
        if not errores:
            producto = Producto()
            producto.nombre = d['nombre']
            producto.categoria = d['categoria']
            Categoria.objects.get_or_create(nombre=d['categoria'])
            producto.precio = int(d['precio'])
            producto.foto = guardar_imagen(foto, 'productos')  # archivo de la foto
            producto.cantidad = int(d['cantidad'])
            producto.descripcion = d['descripcion']
            producto.fecha = d['fecha']
            producto.modelo3d = guardar_glb(glb) if glb is not None else modelo3d   # el archivo subido tiene prioridad
            producto.save()
            messages.success(request, 'Producto registrado correctamente.')
            return redirect('/Producto/mostrar')
        contexto.update(d)
        contexto['sel_modelo'] = modelo3d
        contexto['mensa'] = con_mensaje(request, errores)
    return render(request, 'Productos/insertarpro.html', contexto)


@requiere_rol(*STAFF)
def Produmostrar(request):
    mostrar = Producto.objects.all().order_by('-id')
    return render(request, 'Productos/mostrarpro.html', {'mostrar': mostrar})


@requiere_rol(*STAFF)
def Produeditar(request, idpro):
    produc = Producto.objects.filter(id=a_entero(idpro, 1) or 0).first()
    if produc is None:
        messages.error(request, 'El producto no existe.')
        return redirect('/Producto/mostrar')
    contexto = {'produc': produc, 'categorias': CATEGORIAS, 'modelos': lista_modelos()}
    if request.method == "POST":
        d = leer_producto(request)
        foto = request.FILES.get('foto')
        modelo3d = request.POST.get('modelo3d', '').strip()
        glb = request.FILES.get('glb')
        errores = validar_producto(d)
        if not modelo_valido(modelo3d, produc.modelo3d):
            errores.append('El modelo 3D seleccionado no es válido.')
        if glb is not None:
            e = validar_glb(glb)
            if e:
                errores.append(e)
        if foto is not None:
            e = validar_imagen(foto)
            if e:
                errores.append(e)
        if not errores:
            nuevo = guardar_glb(glb) if glb is not None else modelo3d   # el archivo subido tiene prioridad
            if nuevo != produc.modelo3d:
                borrar_glb(produc.modelo3d)                              # ya no se usa el modelo subido anterior
            produc.modelo3d = nuevo
            if foto is not None:
                borrar_imagen(produc.foto, 'productos')
                produc.foto = guardar_imagen(foto, 'productos')
            produc.nombre = d['nombre']
            produc.categoria = d['categoria']
            Categoria.objects.get_or_create(nombre=d['categoria'])
            produc.precio = int(d['precio'])
            produc.cantidad = int(d['cantidad'])
            produc.descripcion = d['descripcion']
            produc.fecha = d['fecha']
            produc.save()
            messages.success(request, 'Producto actualizado correctamente.')
            return redirect('/Producto/mostrar')
        contexto['mensa'] = con_mensaje(request, errores)
        # se muestran los datos digitados sin modificar el registro guardado
        for c in ('nombre', 'categoria', 'descripcion', 'fecha'):
            setattr(produc, c, d[c])
        produc.precio = d['precio']
        produc.cantidad = d['cantidad']
    return render(request, 'Productos/editarpro.html', contexto)


@requiere_rol(*STAFF)
@require_POST
def Produeliminar(request):
    producto = Producto.objects.filter(id=a_entero(request.POST.get('idpro'), 1) or 0).first()
    if producto is None:
        messages.error(request, 'El producto no existe.')
        return redirect('/Producto/mostrar')
    foto = producto.foto
    glb = producto.modelo3d
    try:
        producto.delete()
    except ProtectedError:
        messages.error(request, 'No se puede eliminar: el producto tiene ventas registradas.')
        return redirect('/Producto/mostrar')
    borrar_imagen(foto, 'productos')
    borrar_glb(glb)
    messages.success(request, 'Producto eliminado correctamente.')
    return redirect('/Producto/mostrar')


@requiere_rol(*STAFF)
def Produdetalle(request):
    """API: devuelve el producto en JSON para el modal de detalle."""
    idpro = None
    if request.method == "POST":
        try:
            idpro = json.loads(request.body or b'{}').get('idpro')
        except (ValueError, AttributeError):
            idpro = None
    n = a_entero(idpro, 1)
    datos = Producto.objects.filter(id=n) if n else Producto.objects.none()
    return HttpResponse(serialize('json', datos), content_type='application/json')


# =====================================================================
#  MÓDULO SERVICIOS  (alimenta la página pública de servicios)
# =====================================================================
def leer_servicio(request):
    return {c: request.POST.get(c, '').strip() for c in ('nombre', 'descripcion', 'precio', 'fecha')}


def validar_servicio(d):
    if not all(d.values()):
        return ['Señor usuario falta datos']
    errores = []
    if len(d['nombre']) < 3 or len(d['nombre']) > 80:
        errores.append('El nombre debe tener entre 3 y 80 caracteres.')
    if len(d['descripcion']) > 300:
        errores.append('La descripción no puede superar 300 caracteres.')
    if a_entero(d['precio'], 0) is None:
        errores.append('El precio debe ser un número entero (0 o más).')
    if not fecha_ok(d['fecha']):
        errores.append('La fecha no es válida.')
    return errores


@requiere_rol(*STAFF)
def Servinsertar(request):
    contexto = {'hoy': date.today().isoformat()}
    if request.method == "POST":
        d = leer_servicio(request)
        foto = request.FILES.get('foto')
        errores = validar_servicio(d)
        if foto is None:
            errores.append('Debe seleccionar la imagen del servicio.')
        else:
            e = validar_imagen(foto)
            if e:
                errores.append(e)
        if not errores:
            servicio = Servicio(nombre=d['nombre'], descripcion=d['descripcion'],
                                precio=int(d['precio']), fecha=d['fecha'],
                                foto=guardar_imagen(foto, 'servicios'))
            servicio.save()
            messages.success(request, 'Servicio registrado correctamente. Ya aparece en el sitio web.')
            return redirect('/Servicio/mostrar')
        contexto.update(d)
        contexto['mensa'] = con_mensaje(request, errores)
    return render(request, 'Servicios/insertar.html', contexto)


@requiere_rol(*STAFF)
def Servmostrar(request):
    return render(request, 'Servicios/mostrar.html', {'mostrar': Servicio.objects.order_by('-id')})


@requiere_rol(*STAFF)
def Serveditar(request, idserv):
    serv = Servicio.objects.filter(id=a_entero(idserv, 1) or 0).first()
    if serv is None:
        messages.error(request, 'El servicio no existe.')
        return redirect('/Servicio/mostrar')
    contexto = {'serv': serv}
    if request.method == "POST":
        d = leer_servicio(request)
        foto = request.FILES.get('foto')
        errores = validar_servicio(d)
        if foto is not None:
            e = validar_imagen(foto)
            if e:
                errores.append(e)
        if not errores:
            if foto is not None:
                borrar_imagen(serv.foto, 'servicios')
                serv.foto = guardar_imagen(foto, 'servicios')
            serv.nombre = d['nombre']
            serv.descripcion = d['descripcion']
            serv.precio = int(d['precio'])
            serv.fecha = d['fecha']
            serv.save()
            messages.success(request, 'Servicio actualizado correctamente.')
            return redirect('/Servicio/mostrar')
        contexto['mensa'] = con_mensaje(request, errores)
        serv.nombre, serv.descripcion, serv.precio, serv.fecha = d['nombre'], d['descripcion'], d['precio'], d['fecha']
    return render(request, 'Servicios/editar.html', contexto)


@requiere_rol(*STAFF)
@require_POST
def Serveliminar(request):
    serv = Servicio.objects.filter(id=a_entero(request.POST.get('idserv'), 1) or 0).first()
    if serv is None:
        messages.error(request, 'El servicio no existe.')
        return redirect('/Servicio/mostrar')
    foto = serv.foto
    serv.delete()
    borrar_imagen(foto, 'servicios')
    messages.success(request, 'Servicio eliminado correctamente.')
    return redirect('/Servicio/mostrar')


# =====================================================================
#  MÓDULO VENTAS  (descuenta / devuelve el inventario del producto)
# =====================================================================
@requiere_rol(*STAFF)
def Ventinsertar(request):
    contexto = {
        'clientes': Cliente.objects.order_by('nombre'),
        'productos': Producto.objects.filter(cantidad__gt=0).order_by('nombre'),
        'hoy': date.today().isoformat(),
    }
    if request.method == "POST":
        idcli = request.POST.get('cliente', '')
        idpro = request.POST.get('producto', '')
        cant = request.POST.get('cantidad', '').strip()
        fecha = request.POST.get('fecha', '').strip()
        errores = []
        if not (idcli and idpro and cant and fecha):
            errores.append('Señor usuario falta datos')
        else:
            if a_entero(cant, 1) is None:
                errores.append('La cantidad debe ser un número entero mayor a 0.')
            if not fecha_ok(fecha):
                errores.append('La fecha no es válida.')
        cliente = Cliente.objects.filter(id=a_entero(idcli, 1) or 0).first()
        if idcli and cliente is None:
            errores.append('El cliente seleccionado no existe.')
        if not errores:
            try:
                with transaction.atomic():
                    producto = Producto.objects.select_for_update().filter(id=a_entero(idpro, 1) or 0).first()
                    if producto is None:
                        raise ValueError('El producto seleccionado no existe.')
                    cantidad = int(cant)
                    if cantidad > producto.cantidad:
                        raise ValueError('Stock insuficiente: solo hay %s unidades de "%s".'
                                         % (producto.cantidad, producto.nombre))
                    producto.cantidad -= cantidad
                    producto.save(update_fields=['cantidad'])
                    Venta.objects.create(cliente=cliente, producto=producto, usuario=request.user,
                                         cantidad=cantidad, total=cantidad * producto.precio,
                                         fecha=fecha, estado='Pagada')
                messages.success(request, 'Venta registrada correctamente.')
                return redirect('/Venta/mostrar')
            except ValueError as ex:
                errores.append(str(ex))
        contexto.update({'sel_cliente': idcli, 'sel_producto': idpro, 'cantidad': cant, 'fecha': fecha})
        contexto['mensa'] = con_mensaje(request, errores)
    return render(request, 'Ventas/insertar.html', contexto)


@requiere_rol(*STAFF)
def Ventmostrar(request):
    mostrar = Venta.objects.select_related('cliente', 'producto', 'usuario').order_by('-id')
    total = mostrar.aggregate(t=Sum('total'))['t'] or 0
    return render(request, 'Ventas/mostrar.html', {'mostrar': mostrar, 'total': total})


@requiere_rol(*STAFF)
def Venteditar(request, idven):
    venta = Venta.objects.select_related('cliente', 'producto').filter(id=a_entero(idven, 1) or 0).first()
    if venta is None:
        messages.error(request, 'La venta no existe.')
        return redirect('/Venta/mostrar')
    if venta.pedido_id:
        messages.error(request, 'Esta venta viene de un pedido web: se gestiona en Pedidos web.')
        return redirect('/Venta/mostrar')
    contexto = {'venta': venta, 'clientes': Cliente.objects.order_by('nombre')}
    if request.method == "POST":
        idcli = request.POST.get('cliente', '')
        cant = request.POST.get('cantidad', '').strip()
        fecha = request.POST.get('fecha', '').strip()
        errores = []
        if not (idcli and cant and fecha):
            errores.append('Señor usuario falta datos')
        else:
            if a_entero(cant, 1) is None:
                errores.append('La cantidad debe ser un número entero mayor a 0.')
            if not fecha_ok(fecha):
                errores.append('La fecha no es válida.')
        cliente = Cliente.objects.filter(id=a_entero(idcli, 1) or 0).first()
        if idcli and cliente is None:
            errores.append('El cliente seleccionado no existe.')
        if not errores:
            try:
                with transaction.atomic():
                    producto = Producto.objects.select_for_update().get(id=venta.producto_id)
                    nueva = int(cant)
                    disponible = producto.cantidad + venta.cantidad
                    if nueva > disponible:
                        raise ValueError('Stock insuficiente: máximo %s unidades para esta venta.' % disponible)
                    unitario = venta.total // venta.cantidad if venta.cantidad else producto.precio
                    producto.cantidad = disponible - nueva
                    producto.save(update_fields=['cantidad'])
                    venta.cliente = cliente
                    venta.cantidad = nueva
                    venta.total = nueva * unitario
                    venta.fecha = fecha
                    venta.save()
                messages.success(request, 'Venta actualizada correctamente.')
                return redirect('/Venta/mostrar')
            except ValueError as ex:
                errores.append(str(ex))
        contexto['mensa'] = con_mensaje(request, errores)
        contexto.update({'sel_cliente': idcli, 'cantidad': cant, 'fecha': fecha})
    return render(request, 'Ventas/editar.html', contexto)


@requiere_rol(*STAFF)
@require_POST
def Venteliminar(request):
    try:
        with transaction.atomic():
            venta = Venta.objects.select_for_update().filter(id=a_entero(request.POST.get('idven'), 1) or 0).first()
            if venta is None:
                messages.error(request, 'La venta no existe.')
                return redirect('/Venta/mostrar')
            if venta.pedido_id:
                messages.error(request, 'Esta venta viene de un pedido web: cancele el pedido en Pedidos web.')
                return redirect('/Venta/mostrar')
            producto = Producto.objects.select_for_update().get(id=venta.producto_id)
            producto.cantidad += venta.cantidad  # se devuelve el inventario
            producto.save(update_fields=['cantidad'])
            venta.delete()
        messages.success(request, 'Venta eliminada y stock devuelto al inventario.')
    except DatabaseError:
        messages.error(request, 'No se pudo eliminar la venta.')
    return redirect('/Venta/mostrar')


# =====================================================================
#  MÓDULO USUARIO  (CRUD sobre django.contrib.auth.User)
# =====================================================================
def leer_usuario(request):
    return {c: request.POST.get(c, '').strip() for c in ('username', 'first_name', 'last_name', 'email')}


def asignar_rol(usuario, rol):
    """Deja al usuario en un solo grupo (rol)."""
    if rol not in ROLES:
        rol = 'Cliente'
    usuario.groups.remove(*Group.objects.filter(name__in=ROLES))
    usuario.groups.add(Group.objects.get_or_create(name=rol)[0])


@requiere_rol(*ADMIN)
def Usumostrar(request):
    lista = list(User.objects.order_by('username'))
    for u in lista:
        u.rol = rol_de(u)
    return render(request, 'Usuarios/mostrar.html', {'mostrar': lista})


@requiere_rol(*ADMIN)
def Usuinsertar(request):
    if request.method == "POST":
        d = leer_usuario(request)
        clave = request.POST.get('password', '')
        errores = []
        if not (all(d.values()) and clave):
            errores.append('Señor usuario falta datos')
        else:
            if not re.match(r'^[\w.@+-]{3,150}$', d['username']):
                errores.append('El usuario debe tener mínimo 3 caracteres (letras, números y . @ + - _).')
            elif User.objects.filter(username__iexact=d['username']).exists():
                errores.append('Ese nombre de usuario ya existe.')
            if not email_ok(d['email']):
                errores.append('El correo electrónico no es válido.')
            errores += errores_clave(clave)
        if not errores:
            u = User.objects.create_user(d['username'], d['email'], clave)
            u.first_name, u.last_name = d['first_name'], d['last_name']
            u.is_active = request.POST.get('is_active') == '1'
            u.save()
            asignar_rol(u, request.POST.get('rol', 'Cliente'))
            messages.success(request, 'Usuario creado correctamente.')
            return redirect('/Usuario/mostrar')
        d['mensa'] = con_mensaje(request, errores)
        d['roles'] = ROLES
        d['rol'] = request.POST.get('rol', 'Cliente')
        return render(request, 'Usuarios/insertar.html', d)
    return render(request, 'Usuarios/insertar.html', {'roles': ROLES, 'rol': 'Cliente'})


@requiere_rol(*ADMIN)
def Usueditar(request, idusu):
    usu = User.objects.filter(id=a_entero(idusu, 1) or 0).first()
    if usu is None:
        messages.error(request, 'El usuario no existe.')
        return redirect('/Usuario/mostrar')
    contexto = {'usu': usu, 'roles': ROLES, 'rol_actual': rol_de(usu)}
    if request.method == "POST":
        d = leer_usuario(request)
        clave = request.POST.get('password', '')
        activo = request.POST.get('is_active') == '1'
        errores = []
        if not (d['first_name'] and d['last_name'] and d['email']):
            errores.append('Señor usuario falta datos')
        else:
            if not email_ok(d['email']):
                errores.append('El correo electrónico no es válido.')
            if clave:
                errores += errores_clave(clave)
        if usu.id == request.user.id and not activo:
            errores.append('No puede desactivar su propio usuario.')
        if not errores:
            usu.first_name, usu.last_name, usu.email = d['first_name'], d['last_name'], d['email']
            usu.is_active = activo
            if clave:
                usu.set_password(clave)
            usu.save()
            if usu.id != request.user.id:                       # nadie se cambia a sí mismo el rol
                asignar_rol(usu, request.POST.get('rol', 'Cliente'))
            messages.success(request, 'Usuario actualizado correctamente.')
            if usu.id == request.user.id and clave:
                return redirect('/User/login')  # al cambiar su propia clave se cierra la sesión
            return redirect('/Usuario/mostrar')
        contexto['mensa'] = con_mensaje(request, errores)
        usu.first_name, usu.last_name, usu.email = d['first_name'], d['last_name'], d['email']
    return render(request, 'Usuarios/editar.html', contexto)


@requiere_rol(*ADMIN)
@require_POST
def Usueliminar(request):
    usu = User.objects.filter(id=a_entero(request.POST.get('idusu'), 1) or 0).first()
    if usu is None:
        messages.error(request, 'El usuario no existe.')
    elif usu.id == request.user.id:
        messages.error(request, 'No puede eliminar el usuario con el que inició sesión.')
    else:
        try:
            usu.delete()  # las ventas del usuario quedan sin vendedor (SET_NULL)
            messages.success(request, 'Usuario eliminado correctamente.')
        except DatabaseError:
            messages.error(request, 'No se pudo eliminar el usuario.')
    return redirect('/Usuario/mostrar')
