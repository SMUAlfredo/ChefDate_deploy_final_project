from hashlib import sha256
import re
from secrets import token_urlsafe


BOOKING_CODE_PATTERN = re.compile(r'[A-Za-z0-9_-]{32}')


def new_booking_code():
    """Generate a private booking code and the digest that can be stored."""
    code = token_urlsafe(24)
    return code, booking_code_digest(code)


def booking_code_digest(code):
    """Validate the code shape and return the digest used for a booking lookup."""
    if not isinstance(code, str):
        return None
    code = code.strip()
    if not BOOKING_CODE_PATTERN.fullmatch(code):
        return None
    return sha256(code.encode('ascii')).hexdigest()
