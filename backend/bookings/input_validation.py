import re
from unicodedata import category

from django.core.exceptions import ValidationError

from catalog.add_ons import ADD_ONS

MAX_GUEST_COUNT = 2_147_483_647
GUESTS_PER_ADD_ON = 5
PHONE_FORMAT = re.compile(r"\+?(?:[0-9]|\([0-9]+\))(?:[0-9]|\([0-9]+\)|[ .-](?=[0-9(]))*")


def validate_text(value, *, multiline=False):
    allowed_controls = "\t\r\n" if multiline else ""
    if any(category(character) in {'Cc', 'Cs'} and character not in allowed_controls for character in value):
        raise ValidationError('Remove unsupported control characters.', code='invalid_characters')
    return value


def validate_name(value):
    validate_text(value)
    if not any(character.isalpha() for character in value) or any(character.isdecimal() for character in value):
        raise ValidationError('Enter a name with letters and without digits.', code='invalid_name')
    return value


def validate_phone(value):
    digits = sum(character in '0123456789' for character in value)
    if not 7 <= digits <= 15 or not PHONE_FORMAT.fullmatch(value):
        raise ValidationError('Enter a valid phone number with 7 to 15 digits.', code='invalid_phone')
    return value


def validate_add_ons(quantities, guest_count):
    if not isinstance(quantities, dict):
        raise ValidationError('Enter add-ons as an object.', code='invalid_type')
    maximum = (guest_count + GUESTS_PER_ADD_ON - 1) // GUESTS_PER_ADD_ON if guest_count else None
    if any(
        slug not in ADD_ONS or type(quantity) is not int or quantity < 1
        or (maximum is not None and quantity > maximum)
        for slug, quantity in quantities.items()
    ):
        raise ValidationError('Choose valid add-ons and quantities for the guest count.', code='invalid_add_ons')
