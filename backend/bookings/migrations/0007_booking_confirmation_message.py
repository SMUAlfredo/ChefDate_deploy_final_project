from django.db import migrations, models


class Migration(migrations.Migration):
    # Earlier app versions can still insert bookings during a rolling release.
    dependencies = [('bookings', '0006_booking_cancellation')]

    operations = [
        migrations.AddField(
            model_name='booking',
            name='confirmation_message',
            field=models.CharField(blank=True, db_default='', default='', editable=False, max_length=250),
        ),
    ]
