"""Rutas de Xportbike (sin el módulo administrativo de Django)."""
from django.urls import path

from Xportbike.views import Inicio, Serviciosweb, Productosweb, Contacto, Quienes, Motodetalle, Renders, RenderGuardar
from Xportbike.cuenta import home, logint, Registeruse, Disponible, logoutuser, Perfil, Recuperar, Restablecer
from Xportbike.cuenta import Carrito, CarritoAgregar, CarritoActualizar, CarritoQuitar, CarritoVaciar, CarritoPago, CarritoComprar
from Xportbike.cuenta import Pedidos, PedidoEstado, PedidoPago, Mensajes, MensajeAccion
from Xportbike.views import Cliinsertar, Climostrar, Clieditar, Clieliminar
from Xportbike.views import Produinsertar, Produmostrar, Produeditar, Produeliminar, Produdetalle
from Xportbike.views import Servinsertar, Servmostrar, Serveditar, Serveliminar
from Xportbike.views import Ventinsertar, Ventmostrar, Venteditar, Venteliminar
from Xportbike.views import Usuinsertar, Usumostrar, Usueditar, Usueliminar

urlpatterns = [
    # ---------- Sitio web (vista cliente final) ----------
    path('', Inicio),
    path('Servicios', Serviciosweb),
    path('Productos', Productosweb),
    path('Contactenos', Contacto),
    path('Quienes-somos', Quienes),
    path('Carrito', Carrito),
    path('Carrito/agregar', CarritoAgregar),
    path('Carrito/actualizar', CarritoActualizar),
    path('Carrito/quitar', CarritoQuitar),
    path('Carrito/vaciar', CarritoVaciar),
    path('Carrito/pago', CarritoPago),
    path('Carrito/comprar', CarritoComprar),
    path('Moto/<str:idpro>', Motodetalle),
    path('Renders', Renders),
    path('Renders/guardar/<str:slug>', RenderGuardar),

    # ---------- Login / sesión ----------
    path('User/login', logint),
    path('User/registro', Registeruse),
    path('User/salir', logoutuser),
    path('User/recuperar', Recuperar),
    path('User/restablecer/<uidb64>/<token>', Restablecer),
    path('User/disponible', Disponible),

    # ---------- Sitio administrativo ----------
    path('Panel', home),
    path('Panel/perfil', Perfil),
    path('Panel/pedidos', Pedidos),
    path('Panel/pedidos/estado', PedidoEstado),
    path('Panel/pedidos/pago', PedidoPago),
    path('Panel/mensajes', Mensajes),
    path('Panel/mensajes/accion', MensajeAccion),

    path('Cliente/insertar', Cliinsertar),
    path('Cliente/mostrar', Climostrar),
    path('Cliente/editar/<str:idcli>', Clieditar),
    path('Cliente/eliminar', Clieliminar),

    path('Producto/insertar', Produinsertar),
    path('Producto/mostrar', Produmostrar),
    path('Producto/editar/<str:idpro>', Produeditar),
    path('Producto/eliminar', Produeliminar),
    path('Producto/detalle', Produdetalle),
    path('Producto/api', Produdetalle),

    path('Servicio/insertar', Servinsertar),
    path('Servicio/mostrar', Servmostrar),
    path('Servicio/editar/<str:idserv>', Serveditar),
    path('Servicio/eliminar', Serveliminar),

    path('Venta/insertar', Ventinsertar),
    path('Venta/mostrar', Ventmostrar),
    path('Venta/editar/<str:idven>', Venteditar),
    path('Venta/eliminar', Venteliminar),

    path('Usuario/insertar', Usuinsertar),
    path('Usuario/mostrar', Usumostrar),
    path('Usuario/editar/<str:idusu>', Usueditar),
    path('Usuario/eliminar', Usueliminar),
]
