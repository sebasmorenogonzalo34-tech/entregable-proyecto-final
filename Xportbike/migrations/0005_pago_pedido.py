from django.db import migrations, models


def estado_pago_inicial(apps, schema_editor):
    """Pedidos anteriores al sistema de pagos: los entregados cuentan como pagados y los cancelados como anulados."""
    Pedido = apps.get_model('Xportbike', 'Pedido')
    Pedido.objects.filter(estado='Entregado').update(estado_pago='Pagado')
    Pedido.objects.filter(estado='Cancelado').update(estado_pago='Anulado')


class Migration(migrations.Migration):

    dependencies = [
        ('Xportbike', '0004_roles_pedidos'),
    ]

    operations = [
        migrations.AddField(model_name='pedido', name='metodo_pago',
                            field=models.CharField(default='Efectivo', max_length=15)),
        migrations.AddField(model_name='pedido', name='estado_pago',
                            field=models.CharField(default='Pendiente', max_length=12)),
        migrations.AddField(model_name='pedido', name='referencia_pago',
                            field=models.CharField(blank=True, default='', max_length=30)),
        migrations.AddField(model_name='pedido', name='detalle_pago',
                            field=models.CharField(blank=True, default='', max_length=60)),
        migrations.AddField(model_name='pedido', name='fecha_pago',
                            field=models.DateTimeField(blank=True, null=True)),
        migrations.RunPython(estado_pago_inicial, migrations.RunPython.noop),
    ]
