from django.contrib.auth.models import User
from django.db import models

# utilizar camelcase


class Cliente(models.Model):
    nombre = models.CharField(max_length=100)
    documento = models.CharField(max_length=20, unique=True)
    telefono = models.CharField(max_length=20)
    email = models.CharField(max_length=50)
    direccion = models.CharField(max_length=150)
    estado = models.CharField(max_length=10)
    tipo_documento = models.CharField(max_length=5, null=True, blank=True)
    usuario = models.OneToOneField(User, on_delete=models.SET_NULL, null=True, blank=True)   # cuenta del cliente (si se registró en el sitio)

    # la conexion con la tabla
    class Meta:
        db_table = 'cliente'


class Producto(models.Model):
    nombre = models.CharField(max_length=60)
    categoria = models.CharField(max_length=30)
    precio = models.BigIntegerField()
    foto = models.CharField(max_length=100)
    cantidad = models.BigIntegerField()
    descripcion = models.CharField(max_length=250)
    fecha = models.CharField(max_length=10)
    modelo3d = models.CharField(max_length=80, blank=True, default='')

    class Meta:
        db_table = 'producto'


class Servicio(models.Model):
    nombre = models.CharField(max_length=80)
    descripcion = models.CharField(max_length=300)
    precio = models.BigIntegerField()
    foto = models.CharField(max_length=100)
    fecha = models.CharField(max_length=10)

    class Meta:
        db_table = 'servicio'


class Venta(models.Model):
    cliente = models.ForeignKey(Cliente, on_delete=models.PROTECT)
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT, null=True, blank=True)
    concepto = models.CharField(max_length=100, blank=True, default='')       # nombre del producto o servicio de un pedido web
    usuario = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    cantidad = models.BigIntegerField()
    total = models.BigIntegerField()
    fecha = models.CharField(max_length=10)
    estado = models.CharField(max_length=10)
    pedido = models.ForeignKey('Pedido', on_delete=models.CASCADE, null=True, blank=True, related_name='ventas')  # si viene de la web

    class Meta:
        db_table = 'venta'


class Categoria(models.Model):
    nombre = models.CharField(max_length=30, unique=True)

    class Meta:
        db_table = 'categoria'


class Pedido(models.Model):
    """Compra hecha por un cliente desde el sitio web (carrito)."""
    cliente = models.ForeignKey(Cliente, on_delete=models.PROTECT)
    usuario = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    fecha = models.DateTimeField(auto_now_add=True)
    total = models.BigIntegerField()
    estado = models.CharField(max_length=15, default='Pendiente')
    # --- pago (de demostración: no se cobra nada) ---
    metodo_pago = models.CharField(max_length=15, default='Efectivo')        # Efectivo, Tarjeta, Transferencia
    estado_pago = models.CharField(max_length=12, default='Pendiente')       # Pendiente, Pagado, Reembolsado, Anulado
    referencia_pago = models.CharField(max_length=30, blank=True, default='')
    detalle_pago = models.CharField(max_length=60, blank=True, default='')   # ej. "Visa ···· 4242" (nunca el número completo)
    fecha_pago = models.DateTimeField(null=True, blank=True)
    # --- entrega ---
    entrega = models.CharField(max_length=12, default='Domicilio')           # Domicilio, Tienda, Taller (solo servicios)
    direccion_entrega = models.CharField(max_length=60, blank=True, default='')
    ciudad_entrega = models.CharField(max_length=40, blank=True, default='')
    telefono_contacto = models.CharField(max_length=15, blank=True, default='')

    class Meta:
        db_table = 'pedido'


class DetallePedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name='detalles')
    producto = models.ForeignKey(Producto, on_delete=models.SET_NULL, null=True, blank=True)
    servicio = models.ForeignKey(Servicio, on_delete=models.SET_NULL, null=True, blank=True)
    nombre = models.CharField(max_length=100)
    cantidad = models.BigIntegerField()
    precio = models.BigIntegerField()
    subtotal = models.BigIntegerField()

    class Meta:
        db_table = 'detalle_pedido'


class Mensaje(models.Model):
    """Mensajes enviados desde el formulario de contacto."""
    nombre = models.CharField(max_length=60)
    email = models.CharField(max_length=60)
    asunto = models.CharField(max_length=80)
    mensaje = models.TextField(max_length=1000)
    fecha = models.DateTimeField(auto_now_add=True)
    leido = models.BooleanField(default=False)

    class Meta:
        db_table = 'mensaje_contacto'
