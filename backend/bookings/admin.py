from django.contrib import admin

from catalog.add_ons import ADD_ONS

from .admin_forms import BookingAdminForm
from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    form = BookingAdminForm
    list_display = ('id', 'customer_name', 'event_at', 'guest_count', 'status', 'assigned_chef')
    list_filter = ('status', 'event_at')
    list_select_related = ('assigned_chef',)
    ordering = ('-status', 'event_at', 'id')
    readonly_fields = ('preferred_chef', 'requested_add_ons')
    fieldsets = (
        ('Assignment', {
            'fields': ('status', 'preferred_chef', 'assigned_chef'),
            'description': 'Check chef availability before confirming the booking.',
        }),
        ('Event details', {
            'fields': ('event_address', 'event_at', 'guest_count', 'cuisine_type', 'allergy_notes', 'requested_add_ons'),
        }),
        ('Contact details', {'fields': ('customer_name', 'customer_email', 'customer_phone')}),
    )

    @admin.display(description='Requested add-ons', empty_value='None')
    def requested_add_ons(self, booking):
        if booking and booking.add_on_quantities:
            return ', '.join(
                f'{ADD_ONS[slug].name if slug in ADD_ONS else slug} × {quantity}'
                for slug, quantity in booking.add_on_quantities.items()
            )
# VA
