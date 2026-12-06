BOOKING_MANAGEMENT_PERMISSIONS = ('bookings.view_booking', 'bookings.change_booking')


def can_manage_bookings(user):
    return user.is_active and user.is_staff and user.has_perms(BOOKING_MANAGEMENT_PERMISSIONS)
