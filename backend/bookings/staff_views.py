from django.db import transaction
from django.db.models import Case, F, Value, When
from django.http import JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_GET, require_POST

from catalog.add_ons import ADD_ONS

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


@require_GET
@never_cache
def pending_booking_details(request, booking_id):
    if (error := access_error(request.user)) is not None:
        return error
    details = pending_bookings().filter(pk=booking_id).values(
        'customer_email', 'customer_phone', 'event_address', 'allergy_notes',
        preferred_chef_name=F('preferred_chef__name'),
        chef_price_cad=F('price_snapshot__chef_price_cad'),
        subtotal_cad=F('price_snapshot__subtotal_cad'),
        platform_fee_cad=F('price_snapshot__platform_fee_cad'),
        total_cad=F('price_snapshot__total_cad'),
        add_on_charges=F('price_snapshot__add_on_charges'),
        simulated_payment_outcome=F('simulated_payment__outcome'),
    ).first()
    if details is None:
        return JsonResponse({'error': 'pending_booking_unavailable'}, status=404)

    details['add_ons'] = []
    for charge in details.pop('add_on_charges') or []:
        slug = charge['slug']
        service = ADD_ONS.get(slug)
        details['add_ons'].append({'name': service.name if service else slug, 'price_cad': charge['price_cad']})
    if details['total_cad'] is not None:
        details['tax_cad'] = details['total_cad'] - details['subtotal_cad'] - details['platform_fee_cad']
    else:
        details['tax_cad'] = None
    return JsonResponse(details)


def clean_reason(reason):
    if not isinstance(reason, str):
        return None
    reason = reason.strip()
    if len(reason) > 250 or '\x00' in reason or any(0xD800 <= ord(char) <= 0xDFFF for char in reason):
        return None
    return reason


def parse_decision(data):
    booking_ids = data.get('booking_ids')
    status = data.get('status')
    if not isinstance(booking_ids, list) or not booking_ids:
        return None
    if any(type(pk) is not int or not 0 < pk <= 2**53 - 1 for pk in booking_ids):
        return None
    if status not in (BookingStatus.CONFIRMED, BookingStatus.CANCELLED):
        return None
    booking_ids = set(booking_ids)
    if 'reasons' not in data:
        reason = clean_reason(data.get('reason', ''))
        return (booking_ids, status, reason) if reason is not None else None

    reasons = data['reasons']
    if 'reason' in data or not isinstance(reasons, dict):
        return None
    selected_ids = {str(pk): pk for pk in booking_ids}
    if reasons.keys() - selected_ids.keys():
        return None
    messages = {selected_ids[key]: clean_reason(value) for key, value in reasons.items()}
    if None in messages.values():
        return None

    cases = [When(pk=pk, then=Value(message)) for pk, message in messages.items() if message]
    return booking_ids, status, Case(*cases, default=Value('')) if cases else ''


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
    message_field = 'confirmation_message' if status == BookingStatus.CONFIRMED else 'cancellation_reason'
    messages = {'confirmation_message': '', 'cancellation_reason': ''}
    messages[message_field] = reason
    with transaction.atomic():
        updated = pending_bookings().filter(pk__in=booking_ids).update(
            status=status, **messages,
        )
        if updated != len(booking_ids):
            transaction.set_rollback(True)
            return JsonResponse({'error': 'bookings_no_longer_pending'}, status=409)
    return JsonResponse({'updated': updated})
