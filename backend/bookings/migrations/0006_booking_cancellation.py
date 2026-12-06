from django.db import migrations, models


class Migration(migrations.Migration):
    # Allow cancellations and preserve earlier bookings with an empty reason.

    dependencies = [
        ('bookings', '0005_booking_code_and_owner'),
    ]

    operations = [
        migrations.RemoveConstraint(
            model_name='booking',
            name='bookings_status_valid',
        ),
        migrations.AddField(
            model_name='booking',
            name='cancellation_reason',
            field=models.CharField(blank=True, editable=False, max_length=250),
        ),
        migrations.AlterField(
            model_name='booking',
            name='status',
            field=models.CharField(choices=[('pending', 'Pending'), ('confirmed', 'Confirmed'), ('cancelled', 'Cancelled')], default='pending', max_length=9),
        ),
        migrations.AddConstraint(
            model_name='booking',
            constraint=models.CheckConstraint(condition=models.Q(('status__in', ['pending', 'confirmed', 'cancelled'])), name='bookings_status_valid'),
        ),
    ]
