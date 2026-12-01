import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    # Adds a table that stores one JPEG per cuisine.

    dependencies = [
        ('catalog', '0001_initial_catalog'),
    ]

    operations = [
        migrations.CreateModel(
            name='CuisinePhoto',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('jpeg', models.BinaryField()),
                ('cuisine', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, to='catalog.cuisine')),
            ],
        ),
    ]
# VA
