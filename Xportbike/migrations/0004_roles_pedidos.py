import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models

ROLES = ('Administrador', 'Empleado', 'Cliente')
CATEGORIAS = ('Motos', 'Cascos', 'Indumentaria', 'Repuestos', 'Accesorios')


def crear_datos_base(apps, schema_editor):
    """Crea los 3 roles (grupos) y las categorías iniciales."""
    Group = apps.get_model('auth', 'Group')
    Categoria = apps.get_model('Xportbike', 'Categoria')
    Producto = apps.get_model('Xportbike', 'Producto')
    for r in ROLES:
        Group.objects.get_or_create(name=r)
    nombres = set(CATEGORIAS) | set(Producto.objects.values_list('categoria', flat=True))
    for n in nombres:
        if n:
            Categoria.objects.get_or_create(nombre=n)
    # Los usuarios que ya existían usaban el panel completo: pasan a Empleado (los superusuarios son Administrador)
    User = apps.get_model('auth', 'User')
    empleado = Group.objects.get(name='Empleado')
    for u in User.objects.filter(is_superuser=False):
        u.groups.add(empleado)


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('auth', '0012_alter_user_first_name_max_length'),
        ('Xportbike', '0003_producto_modelo3d'),
    ]

    operations = [
        migrations.AddField(
            model_name='cliente', name='tipo_documento',
            field=models.CharField(blank=True, max_length=5, null=True)),
        migrations.AddField(
            model_name='cliente', name='usuario',
            field=models.OneToOneField(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to=settings.AUTH_USER_MODEL)),
        migrations.CreateModel(
            name='Categoria',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nombre', models.CharField(max_length=30, unique=True)),
            ],
            options={'db_table': 'categoria'}),
        migrations.CreateModel(
            name='Pedido',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('fecha', models.DateTimeField(auto_now_add=True)),
                ('total', models.BigIntegerField()),
                ('estado', models.CharField(default='Pendiente', max_length=15)),
                ('cliente', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='Xportbike.cliente')),
                ('usuario', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to=settings.AUTH_USER_MODEL)),
            ],
            options={'db_table': 'pedido'}),
        migrations.CreateModel(
            name='DetallePedido',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nombre', models.CharField(max_length=100)),
                ('cantidad', models.BigIntegerField()),
                ('precio', models.BigIntegerField()),
                ('subtotal', models.BigIntegerField()),
                ('pedido', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='detalles', to='Xportbike.pedido')),
                ('producto', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='Xportbike.producto')),
                ('servicio', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='Xportbike.servicio')),
            ],
            options={'db_table': 'detalle_pedido'}),
        migrations.CreateModel(
            name='Mensaje',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nombre', models.CharField(max_length=60)),
                ('email', models.CharField(max_length=60)),
                ('asunto', models.CharField(max_length=80)),
                ('mensaje', models.TextField(max_length=1000)),
                ('fecha', models.DateTimeField(auto_now_add=True)),
                ('leido', models.BooleanField(default=False)),
            ],
            options={'db_table': 'mensaje_contacto'}),
        migrations.RunPython(crear_datos_base, migrations.RunPython.noop),
    ]
