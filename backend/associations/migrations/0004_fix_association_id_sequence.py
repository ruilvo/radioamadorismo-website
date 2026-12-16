"""
Fix the associations_association id sequence to avoid IntegrityError on inserts.
The sequence was out of sync with existing rows that were inserted with explicit ids.

Run manually on the database if needed:
    SELECT setval(pg_get_serial_sequence('associations_association', 'id'), (SELECT MAX(id) FROM associations_association));
"""

from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ('associations', '0003_alter_association_options'),
    ]

    operations = [
        migrations.RunSQL(
            sql="""
                SELECT setval(
                    pg_get_serial_sequence('associations_association', 'id'),
                    (SELECT MAX(id) FROM associations_association)
                )
            """,
            reverse_sql=migrations.RunSQL.noop,
        ),
    ]
