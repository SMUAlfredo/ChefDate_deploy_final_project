from django.db import transaction
from django.http import JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_GET, require_POST

from .json_request import read_json_object
from .models import Booking, BookingStatus
from .staff_access import can_manage_bookings


def access_error(user):
    if not user.is_authenticated:
        return JsonResponse({'error': 'sign_in_required'}, status=401)
    if not can_manage_bookings(user):
        return JsonResponse({'error': 'booking_admin_required'}, status=403)
    return None


def pending_bookings():
    return Booking.objects.filter(status=BookingStatus.PENDING)


@require_GET
@never_cache
def list_pending_bookings(request):
    if (error := access_error(request.user)) is not None:
        return error
    bookings = pending_bookings().order_by('event_at', 'pk').values(
        'id', 'customer_name', 'event_at', 'guest_count', 'cuisine_type',
    )
    return JsonResponse({'bookings': list(bookings)})


def parse_decision(data):
    booking_ids = data.get('booking_ids')
    status = data.get('status')
    reason = data.get('reason', '')
    if not isinstance(booking_ids, list) or not booking_ids:
        return None
    if any(type(pk) is not int or not 0 < pk <= 2**53 - 1 for pk in booking_ids):
        return None
    if status not in (BookingStatus.CONFIRMED, BookingStatus.CANCELLED):
        return None
    if not isinstance(reason, str) or any(0xD800 <= ord(char) <= 0xDFFF for char in reason):
        return None
    reason = reason.strip()
    if len(reason) > 250 or '\x00' in reason or (reason and status != BookingStatus.CANCELLED):
        return None
    return set(booking_ids), status, reason


@require_POST
@csrf_protect
@never_cache
def decide_bookings(request):
    if (error := access_error(request.user)) is not None:
        return error
    data = read_json_object(request)
    if isinstance(data, JsonResponse):
        return data
    decision = parse_decision(data)
    if decision is None:
        return JsonResponse({'error': 'invalid_booking_decision'}, status=400)

    booking_ids, status, reason = decision
    with transaction.atomic():
        updated = pending_bookings().filter(pk__in=booking_ids).update(
            status=status, cancellation_reason=reason,
        )
        if updated != len(booking_ids):
            transaction.set_rollback(True)
            return JsonResponse({'error': 'bookings_no_longer_pending'}, status=409)
    return JsonResponse({'updated': updated})
