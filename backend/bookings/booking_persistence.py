from django.db import transaction

from .models import BookingPriceSnapshot
from .pricing import serialize_add_on_charges


@transaction.atomic
def save_booking(form, price):
    booking = form.save()
    if price is not None:
        BookingPriceSnapshot.objects.create(
            booking=booking,
            chef_price_cad=price.chef_price_cad,
            add_on_charges=serialize_add_on_charges(price),
            subtotal_cad=price.subtotal_cad,
            platform_fee_cad=price.platform_fee_cad,
            total_cad=price.total_cad,
        )
    return booking
