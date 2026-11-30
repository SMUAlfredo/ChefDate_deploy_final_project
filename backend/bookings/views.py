from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_POST

from .add_on_validation import read_add_on_slugs
from .booking_persistence import save_booking
from .forms import BookingForm
from .json_request import read_json_object
from .payment_validation import read_simulate_payment
from .pricing import GuestCountPricingError, calculate_booking_price


@require_GET
@never_cache
def booking_csrf_token(request):
    """Give the same-origin frontend a CSRF token for its protected requests."""
    return JsonResponse({'csrfToken': get_token(request)})


@require_POST
@never_cache
def create_booking(request):
    """Validate checkout and return the booking ID and private code after saving."""
    data = read_json_object(request)
    if isinstance(data, JsonResponse):
        return data

    try:
        add_on_slugs = read_add_on_slugs(data)
    except ValidationError as error:
        return JsonResponse({'errors': {'add_on_slugs': [error.code]}}, status=400)

    form = BookingForm(data)
    try:
        simulate_payment = read_simulate_payment(data, form.fields.keys())
    except ValidationError as error:
        return JsonResponse({'errors': {'simulate_payment': [error.code]}}, status=400)

    errors = form.json_field_errors()
    if errors:
        return JsonResponse({'errors': errors}, status=400)

    if not form.is_valid():
        return JsonResponse({'errors': form.error_codes()}, status=400)

    chef = form.instance.preferred_chef
    if chef is None and (add_on_slugs or simulate_payment):
        return JsonResponse({'errors': {'preferred_chef_slug': ['required']}}, status=400)

    try:
        price = calculate_booking_price(chef, add_on_slugs, form.cleaned_data['guest_count']) if chef else None
    except GuestCountPricingError:
        return JsonResponse({'errors': {'guest_count': ['max_value']}}, status=400)
    except ValueError:
        return JsonResponse({'errors': {'add_on_slugs': ['invalid_selection']}}, status=400)

    owner = request.user if request.user.is_authenticated else None
    booking, booking_code = save_booking(form, price, owner=owner, simulate_payment=simulate_payment)
    response = JsonResponse({'id': booking.pk}, status=201)
    response['X-Booking-Code'] = booking_code
    return response
# VA
