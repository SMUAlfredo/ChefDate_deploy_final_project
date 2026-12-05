from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class AddOn:
    # Represents a fixed-price catalog extra with a display name and CAD amount.
    name: str
    price_cad: Decimal


ADD_ONS = {
    'cleaning': AddOn('Cleaning', Decimal('50.00')),
    'waitstaff': AddOn('Waitstaff', Decimal('80.00')),
}
# VA
