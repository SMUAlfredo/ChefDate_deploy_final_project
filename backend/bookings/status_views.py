from django.db.models import F
from django.http import JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_POST

from .json_request import read_json_object
from .models import Booking, BookingStatus
from .status_access import booking_code_digest


def status_details(bookings):
    # Select only the booking details allowed in customer status responses.
    return bookings.values(
        'id', 'status', 'event_at', 'guest_count', 'cuisine_type', 'cancellation_reason', 'confirmation_message',
        preferred_chef_name=F('preferred_chef__name'),
        total_cad=F('price_snapshot__total_cad'),
    )


def customer_status(details):
    if details['status'] != BookingStatus.CANCELLED or not details['cancellation_reason']:
        del details['cancellation_reason']
    if details['status'] != BookingStatus.CONFIRMED or not details['confirmation_message']:
        del details['confirmation_message']
    return details


@require_GET
@never_cache
def booking_status(request):
    # List bookings owned by the currently authenticated account.
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'sign_in_required'}, status=401)

    bookings = Booking.objects.filter(owner=request.user).order_by('-pk')
    return JsonResponse({'bookings': [customer_status(details) for details in status_details(bookings)]})


@require_POST
@never_cache
def lookup_booking_status(request):
    # Return one limited booking record to the holder of its private code.
    data = read_json_object(request)
    if isinstance(data, JsonResponse):
        return data

    digest = booking_code_digest(data.get('code'))
    details = status_details(Booking.objects.filter(booking_code_digest=digest)).first() if digest else None
    if details is None:
        return JsonResponse({'error': 'booking_status_unavailable'}, status=404)
    return JsonResponse(customer_status(details))
# VA
