from django.http import JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET

from bookings.models import Booking

HAS_CHEF_ASSIGNMENT = any(field.name == 'assigned_chef' for field in Booking._meta.fields)


@require_GET
@never_cache
def booking_status(request):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'sign_in_required'}, status=401)

    bookings = Booking.objects.filter(ownership__customer=request.user).order_by('-event_at', '-id')
    if HAS_CHEF_ASSIGNMENT:
        bookings = bookings.select_related('assigned_chef')

    return JsonResponse({'bookings': [
        {
            'id': booking.pk,
            'event_at': booking.event_at.isoformat(),
            'cuisine': booking.cuisine_type,
            'status': booking.get_status_display(),
            'chef': booking.assigned_chef.name if HAS_CHEF_ASSIGNMENT and booking.assigned_chef_id else None,
        }
        for booking in bookings
    ]})
