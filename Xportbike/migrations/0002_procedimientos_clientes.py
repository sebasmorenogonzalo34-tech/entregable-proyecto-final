from django.db import migrations

from Xportbike.procedimientos import PROCEDIMIENTOS


def crear(apps, schema_editor):
    if schema_editor.connection.vendor != 'mysql':
        return  # MySQL / MariaDB únicamente
    with schema_editor.connection.cursor() as cursor:
        for nombre, sql in PROCEDIMIENTOS.items():
            cursor.execute('DROP PROCEDURE IF EXISTS ' + nombre)
            cursor.execute(sql)


def borrar(apps, schema_editor):
    if schema_editor.connection.vendor != 'mysql':
        return
    with schema_editor.connection.cursor() as cursor:
        for nombre in PROCEDIMIENTOS:
            cursor.execute('DROP PROCEDURE IF EXISTS ' + nombre)


class Migration(migrations.Migration):

    dependencies = [
        ('Xportbike', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(crear, borrar),
    ]
