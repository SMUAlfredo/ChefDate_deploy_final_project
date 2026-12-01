import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    # Adds an optional link from a booking to its preferred catalog chef.

    dependencies = [
        ('bookings', '0001_initial'),
        ('catalog', '0001_initial_catalog'),
    ]

    operations = [
        migrations.AddField(
            model_name='booking',
            name='preferred_chef',
            field=models.ForeignKey(blank=True, editable=False, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='preferred_bookings', to='catalog.chef'),
        ),
    ]
# VA
