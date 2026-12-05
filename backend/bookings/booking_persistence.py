from django.db import transaction

from .models import BookingPriceSnapshot, SimulatedPayment
from .pricing import serialize_add_on_charges
from .status_access import new_booking_code


@transaction.atomic
def save_booking(form, price, *, owner=None, simulate_payment=False):
    # Atomically save the booking, its private-code digest, and applicable price and payment records.
    if simulate_payment and price is None:
        raise ValueError('A server price is required to simulate payment.')

    booking = form.save(commit=False)
    booking_code, booking.booking_code_digest = new_booking_code()
    booking.owner = owner
    booking.save()
    if price is not None:
        BookingPriceSnapshot.objects.create(
            booking=booking,
            chef_price_cad=price.chef_price_cad,
            add_on_charges=serialize_add_on_charges(price),
            subtotal_cad=price.subtotal_cad,
            platform_fee_cad=price.platform_fee_cad,
            total_cad=price.total_cad,
        )
    if simulate_payment:
        SimulatedPayment.objects.create(
            booking=booking,
            amount_cad=price.total_cad,
            outcome=SimulatedPayment.Outcome.SUCCEEDED,
        )
    return booking, booking_code
# VA
