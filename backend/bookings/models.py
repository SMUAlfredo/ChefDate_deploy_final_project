from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class BookingStatus(models.TextChoices):
    # Defines the reservation states stored by Django and shown to customers.
    PENDING = 'pending', 'Pending'
    CONFIRMED = 'confirmed', 'Confirmed'
    CANCELLED = 'cancelled', 'Cancelled'


class Booking(models.Model):
    # Stores the reservation details, status, optional account owner, and guest lookup code digest.
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='chefdate_bookings',
        null=True,
        blank=True,
        editable=False,
    )
    booking_code_digest = models.CharField(max_length=64, unique=True, null=True, editable=False)
    customer_name = models.CharField(max_length=150)
    customer_email = models.EmailField()
    customer_phone = models.CharField(max_length=32)
    event_address = models.CharField(max_length=255)
    event_at = models.DateTimeField('event date and time')
    guest_count = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    cuisine_type = models.CharField(max_length=100)
    preferred_chef = models.ForeignKey(
        'catalog.Chef',
        on_delete=models.SET_NULL,
        related_name='preferred_bookings',
        null=True,
        blank=True,
        editable=False,
    )
    allergy_notes = models.TextField(blank=True)
    status = models.CharField(
        max_length=9,
        choices=BookingStatus.choices,
        default=BookingStatus.PENDING,
    )
    cancellation_reason = models.CharField(max_length=250, blank=True, editable=False)
    confirmation_message = models.CharField(max_length=250, blank=True, editable=False, default='', db_default='')

    class Meta:
        # Enforces the minimum guest count and valid booking statuses in the database.
        constraints = [
            models.CheckConstraint(
                condition=models.Q(guest_count__gte=1),
                name='bookings_guest_count_at_least_one',
            ),
            models.CheckConstraint(
                condition=models.Q(status__in=BookingStatus.values),
                name='bookings_status_valid',
            ),
        ]

    def __str__(self):
        # Identify the booking without displaying customer contact information.
        return f'Booking #{self.pk}' if self.pk else 'New booking'


class BookingPriceSnapshot(models.Model):
    # Preserves the charges and total recorded when a booking is created.
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='price_snapshot')
    chef_price_cad = models.DecimalField(max_digits=10, decimal_places=2)
    add_on_charges = models.JSONField(default=list)
    subtotal_cad = models.DecimalField(max_digits=11, decimal_places=2)
    platform_fee_cad = models.DecimalField(max_digits=11, decimal_places=2)
    total_cad = models.DecimalField(max_digits=11, decimal_places=2)


class SimulatedPayment(models.Model):
    # Records one simulated checkout amount and outcome per booking.
    class Outcome(models.TextChoices):
        # Defines the checkout outcomes accepted by the simulated payment model.
        SUCCEEDED = 'succeeded', 'Succeeded'

    booking = models.OneToOneField(
        Booking, on_delete=models.CASCADE, primary_key=True, related_name='simulated_payment',
    )
    amount_cad = models.DecimalField(max_digits=11, decimal_places=2)
    outcome = models.CharField(max_length=9, choices=Outcome.choices)

# VA
