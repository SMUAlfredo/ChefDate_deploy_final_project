from django.urls import path

from .quote_views import quote_booking
from .staff_views import decide_bookings, list_pending_bookings, pending_booking_details
from .status_views import booking_status, lookup_booking_status
from .views import booking_csrf_token, create_booking

urlpatterns = [
    path('', create_booking, name='booking-create'),
    path('csrf/', booking_csrf_token, name='booking-csrf'),
    path('quote/', quote_booking, name='booking-quote'),
    path('status/', booking_status, name='booking-status'),
    path('status/lookup/', lookup_booking_status, name='booking-status-lookup'),
    path('staff/pending/', list_pending_bookings, name='staff-pending-bookings'),
    path('staff/pending/<int:booking_id>/', pending_booking_details, name='staff-pending-booking-details'),
    path('staff/decision/', decide_bookings, name='staff-booking-decision'),
]
# VA
