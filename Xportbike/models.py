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
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT)
    usuario = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    cantidad = models.BigIntegerField()
    total = models.BigIntegerField()
    fecha = models.CharField(max_length=10)
    estado = models.CharField(max_length=10)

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
