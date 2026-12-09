from django.db import migrations, models


def entrega_inicial(apps, schema_editor):
    """Pedidos anteriores: se toma la dirección y el teléfono del cliente."""
    Pedido = apps.get_model('Xportbike', 'Pedido')
    for p in Pedido.objects.select_related('cliente'):
        p.direccion_entrega = (p.cliente.direccion or '')[:60]
        p.telefono_contacto = (p.cliente.telefono or '')[:15]
        p.save(update_fields=['direccion_entrega', 'telefono_contacto'])


class Migration(migrations.Migration):

    dependencies = [
        ('Xportbike', '0005_pago_pedido'),
    ]

    operations = [
        migrations.AddField(model_name='pedido', name='entrega',
                            field=models.CharField(default='Domicilio', max_length=12)),
        migrations.AddField(model_name='pedido', name='direccion_entrega',
                            field=models.CharField(blank=True, default='', max_length=60)),
        migrations.AddField(model_name='pedido', name='ciudad_entrega',
                            field=models.CharField(blank=True, default='', max_length=40)),
        migrations.AddField(model_name='pedido', name='telefono_contacto',
                            field=models.CharField(blank=True, default='', max_length=15)),
        migrations.RunPython(entrega_inicial, migrations.RunPython.noop),
    ]
