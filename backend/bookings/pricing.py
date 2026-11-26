from collections.abc import Iterable
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP

from catalog.add_ons import ADD_ONS
from catalog.models import Chef


PLATFORM_FEE_RATE = Decimal('0.15')
CENT = Decimal('0.01')


@dataclass(frozen=True)
class BookingPrice:
    chef_price_cad: Decimal
    add_on_charges_cad: tuple[tuple[str, Decimal], ...]
    subtotal_cad: Decimal
    platform_fee_cad: Decimal
    total_cad: Decimal


def calculate_booking_price(chef: Chef, add_on_slugs: Iterable[str]) -> BookingPrice:
    """Price a booking in CAD. Each selected add-on is charged once."""
    add_on_charges = {}
    for slug in add_on_slugs:
        if not isinstance(slug, str) or slug not in ADD_ONS:
            raise ValueError('Unknown add-on slug.')
        if slug in add_on_charges:
            raise ValueError('Duplicate add-on slug.')
        add_on_charges[slug] = ADD_ONS[slug].price_cad

    chef_price = chef.base_price_cad
    subtotal = sum(add_on_charges.values(), chef_price)
    fee = (subtotal * PLATFORM_FEE_RATE).quantize(CENT, rounding=ROUND_HALF_UP)
    return BookingPrice(chef_price, tuple(add_on_charges.items()), subtotal, fee, subtotal + fee)


def serialize_add_on_charges(price: BookingPrice) -> list[dict[str, str]]:
    return [
        {'slug': slug, 'price_cad': format(amount, '.2f')}
        for slug, amount in price.add_on_charges_cad
    ]
