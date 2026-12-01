from collections.abc import Iterable
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP

from catalog.add_ons import ADD_ONS
from catalog.models import Chef


PLATFORM_FEE_RATE = Decimal('0.15')
TAX_RATE = Decimal('0.14')
BASE_GUEST_COUNT = 5
EXTRA_GUEST_RATE = Decimal('0.10')
CENT = Decimal('0.01')
MAX_CHEF_PRICE = Decimal('99999999.99')


class GuestCountPricingError(ValueError):
    # Signals that the chef price adjusted for guest count exceeds the amount that can be stored.
    pass


@dataclass(frozen=True)
class BookingPrice:
    # Carries the immutable CAD price breakdown returned by the server calculation.
    chef_price_cad: Decimal
    add_on_charges_cad: tuple[tuple[str, Decimal], ...]
    subtotal_cad: Decimal
    platform_fee_cad: Decimal
    tax_cad: Decimal
    total_cad: Decimal


def calculate_booking_price(
    chef: Chef, add_on_slugs: Iterable[str], guest_count: int = BASE_GUEST_COUNT,
) -> BookingPrice:
    # Calculate the CAD guest adjustment, one charge per add-on, platform fee, and tax.
    add_on_charges = {}
    for slug in add_on_slugs:
        if not isinstance(slug, str) or slug not in ADD_ONS:
            raise ValueError('Unknown add-on slug.')
        if slug in add_on_charges:
            raise ValueError('Duplicate add-on slug.')
        add_on_charges[slug] = ADD_ONS[slug].price_cad

    extra_guests = max(guest_count - BASE_GUEST_COUNT, 0)
    chef_price = chef.base_price_cad * (1 + EXTRA_GUEST_RATE * extra_guests)
    if chef_price >= MAX_CHEF_PRICE + CENT / 2:
        raise GuestCountPricingError('The chef price is too large to save.')
    chef_price = chef_price.quantize(CENT, rounding=ROUND_HALF_UP)
    subtotal = sum(add_on_charges.values(), chef_price)
    fee = (subtotal * PLATFORM_FEE_RATE).quantize(CENT, rounding=ROUND_HALF_UP)
    pre_tax_total = subtotal + fee
    tax = (pre_tax_total * TAX_RATE).quantize(CENT, rounding=ROUND_HALF_UP)
    return BookingPrice(chef_price, tuple(add_on_charges.items()), subtotal, fee, tax, pre_tax_total + tax)


def serialize_add_on_charges(price: BookingPrice) -> list[dict[str, str]]:
    # Format the selected service charges for JSON responses and stored snapshots.
    return [
        {'slug': slug, 'price_cad': format(amount, '.2f')}
        for slug, amount in price.add_on_charges_cad
    ]
# VA
