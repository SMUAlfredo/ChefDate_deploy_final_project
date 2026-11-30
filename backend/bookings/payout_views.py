from django.contrib import admin
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import F
from django.shortcuts import render
from django.views.decorators.http import require_safe

from .models import BookingPriceSnapshot, BookingStatus, SimulatedPayment


@require_safe
def chef_payouts(request):
    if not request.user.has_perms((
        'bookings.view_booking',
        'bookings.view_bookingpricesnapshot',
        'bookings.view_simulatedpayment',
    )):
        raise PermissionDenied

    estimates = (
        BookingPriceSnapshot.objects.filter(
            booking__status=BookingStatus.CONFIRMED,
            booking__preferred_chef__isnull=False,
            booking__simulated_payment__outcome=SimulatedPayment.Outcome.SUCCEEDED,
            booking__simulated_payment__amount_cad=F('total_cad'),
        )
        .order_by('-booking_id')
        .values(
            'booking_id',
            'chef_price_cad',
            chef_name=F('booking__preferred_chef__name'),
        )
    )
    page = Paginator(estimates, 50).get_page(request.GET.get('page'))
    return render(request, 'admin/bookings/booking/chef_payouts.html', {
        **admin.site.each_context(request),
        'title': 'Simulated chef payouts',
        'page': page,
    })
