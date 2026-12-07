from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('Xportbike', '0002_procedimientos_clientes'),
    ]

    operations = [
        migrations.AddField(
            model_name='producto',
            name='modelo3d',
            field=models.CharField(blank=True, default='', max_length=80),
        ),
    ]
