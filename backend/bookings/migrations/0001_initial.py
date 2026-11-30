import django.core.validators
from django.db import migrations, models


class Migration(migrations.Migration):
    # Creates the initial booking table with guest-count and status constraints.

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='Booking',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('customer_name', models.CharField(max_length=150)),
                ('customer_email', models.EmailField(max_length=254)),
                ('customer_phone', models.CharField(max_length=32)),
                ('event_address', models.CharField(max_length=255)),
                ('event_at', models.DateTimeField(verbose_name='event date and time')),
                ('guest_count', models.PositiveIntegerField(validators=[django.core.validators.MinValueValidator(1)])),
                ('cuisine_type', models.CharField(max_length=100)),
                ('allergy_notes', models.TextField(blank=True)),
                ('status', models.CharField(choices=[('pending', 'Pending'), ('confirmed', 'Confirmed')], default='pending', max_length=9)),
            ],
            options={
                'constraints': [models.CheckConstraint(condition=models.Q(('guest_count__gte', 1)), name='bookings_guest_count_at_least_one'), models.CheckConstraint(condition=models.Q(('status__in', ['pending', 'confirmed'])), name='bookings_status_valid')],
            },
        ),
    ]
# VA
