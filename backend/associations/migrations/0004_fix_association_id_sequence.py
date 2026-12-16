"""
Fix the associations_association id sequence to avoid IntegrityError on inserts.
The sequence was out of sync with existing rows that were inserted with explicit ids.
"""

from django.db import migrations, connection


def reset_association_sequence(apps, schema_editor):
    """Reset the association id sequence to the max existing id."""
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT setval(
                pg_get_serial_sequence('associations_association', 'id'),
                COALESCE(MAX(id), 0)
            )
            FROM associations_association
        """)


class Migration(migrations.Migration):
    dependencies = [
        ('associations', '0003_alter_association_options'),
    ]

    operations = [
        migrations.RunPython(reset_association_sequence, migrations.RunPython.noop),
    ]
