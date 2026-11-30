from django.contrib import admin

from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    # Configures the booking list shown to staff with Django Admin permissions.
    list_display = ('customer_name', 'event_at', 'guest_count', 'status')
# VA
