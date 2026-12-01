import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    # Adds a table for the price breakdown recorded with each booking.

    dependencies = [
        ('bookings', '0002_preferred_chef'),
    ]

    operations = [
        migrations.CreateModel(
            name='BookingPriceSnapshot',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('chef_price_cad', models.DecimalField(decimal_places=2, max_digits=10)),
                ('add_on_charges', models.JSONField(default=list)),
                ('subtotal_cad', models.DecimalField(decimal_places=2, max_digits=11)),
                ('platform_fee_cad', models.DecimalField(decimal_places=2, max_digits=11)),
                ('total_cad', models.DecimalField(decimal_places=2, max_digits=11)),
                ('booking', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='price_snapshot', to='bookings.booking')),
            ],
        ),
    ]
# VA
