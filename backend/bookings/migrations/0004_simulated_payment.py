import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    # Adds a table for the simulated payment amount and outcome per booking.

    dependencies = [
        ('bookings', '0003_booking_price_snapshot'),
    ]

    operations = [
        migrations.CreateModel(
            name='SimulatedPayment',
            fields=[
                ('booking', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, primary_key=True, related_name='simulated_payment', serialize=False, to='bookings.booking')),
                ('amount_cad', models.DecimalField(decimal_places=2, max_digits=11)),
                ('outcome', models.CharField(choices=[('succeeded', 'Succeeded')], max_length=9)),
            ],
        ),
    ]
# VA
