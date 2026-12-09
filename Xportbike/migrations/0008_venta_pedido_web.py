import django.db.models.deletion
from django.db import migrations, models


def reflejar_pedidos(apps, schema_editor):
    """Los pedidos web ya pagados aparecen también en Ventas."""
    Pedido = apps.get_model('Xportbike', 'Pedido')
    Venta = apps.get_model('Xportbike', 'Venta')
    for p in Pedido.objects.filter(estado_pago='Pagado').exclude(estado='Cancelado'):
        fecha = p.fecha.strftime('%Y-%m-%d')
        for d in p.detalles.all():
            Venta.objects.create(cliente_id=p.cliente_id, producto_id=d.producto_id, concepto=d.nombre,
                                 usuario_id=p.usuario_id, cantidad=d.cantidad, total=d.subtotal,
                                 fecha=fecha, estado='Pagada', pedido_id=p.id)


class Migration(migrations.Migration):

    dependencies = [
        ('Xportbike', '0007_servicios_fotos'),
    ]

    operations = [
        migrations.AlterField(model_name='venta', name='producto',
                              field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, to='Xportbike.producto')),
        migrations.AddField(model_name='venta', name='concepto',
                            field=models.CharField(blank=True, default='', max_length=100)),
        migrations.AddField(model_name='venta', name='pedido',
                            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE,
                                                    related_name='ventas', to='Xportbike.pedido')),
        migrations.RunPython(reflejar_pedidos, migrations.RunPython.noop),
    ]
