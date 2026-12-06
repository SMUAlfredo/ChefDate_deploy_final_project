from datetime import datetime, timezone
from io import StringIO
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.management import call_command, CommandError
from django.test import Client, TestCase
from django.urls import reverse

from ..models import Booking, BookingStatus
from ..status_access import new_booking_code


class StaffBookingTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        users = get_user_model().objects
        cls.customer = users.create_user(username='customer')
        cls.staff = users.create_user(username='view-only', is_staff=True)
        cls.staff.user_permissions.add(Permission.objects.get(
            content_type__app_label='bookings', codename='view_booking',
        ))
        cls.password = 'Synthetic-only-admin-625!'
        with patch.dict('os.environ', {'CHEFDATE_ADMIN_PASSWORD': cls.password}):
            call_command('create_booking_admin', username='booking-admin', no_input=True, stdout=StringIO())
        cls.admin = users.get(username='booking-admin')

    def make_booking(self, owner=None, status=BookingStatus.PENDING):
        code, digest = new_booking_code()
        booking = Booking.objects.create(
            owner=owner, booking_code_digest=digest, status=status,
            customer_name='Sample Guest', customer_email='guest@example.test',
            customer_phone='902-555-0101', event_address='1 Sample Street',
            event_at=datetime(2027, 5, 28, 18, tzinfo=timezone.utc),
            guest_count=5, cuisine_type='Indian', allergy_notes='Sample note',
        )
        return booking, code

    def post_json(self, browser, route, data):
        token = browser.get(reverse('booking-csrf')).json()['csrfToken']
        return browser.post(reverse(route), data, content_type='application/json', headers={'X-CSRFToken': token})

    def test_admin_signs_in_and_sees_only_pending_allowlisted_bookings(self):
        pending, code = self.make_booking()
        self.make_booking(status=BookingStatus.CONFIRMED)
        self.make_booking(status=BookingStatus.CANCELLED)
        browser = Client(enforce_csrf_checks=True)
        token = browser.get(reverse('booking-csrf')).json()['csrfToken']
        signed_in = browser.post(reverse('account-sign-in'), {
            'username': self.admin.username, 'password': self.password,
        }, headers={'X-CSRFToken': token})
        self.assertEqual(signed_in.json(), {'username': self.admin.username, 'can_manage_bookings': True})
        self.assertFalse(self.admin.is_superuser)
        self.assertTrue(browser.get(reverse('account-session')).json()['can_manage_bookings'])
        result = browser.get(reverse('staff-pending-bookings'))
        self.assertEqual(result.status_code, 200)
        self.assertIn('no-store', result['Cache-Control'])
        self.assertNotContains(result, code)
        self.assertEqual(result.json()['bookings'], [{
            'id': pending.pk, 'customer_name': 'Sample Guest', 'event_at': '2027-05-28T18:00:00Z',
            'guest_count': 5, 'cuisine_type': 'Indian',
        }])

    def test_read_and_write_permissions_and_csrf(self):
        booking, _ = self.make_booking()
        payload = {'booking_ids': [booking.pk], 'status': 'confirmed'}
        browser = Client(enforce_csrf_checks=True)
        for user, status in ((None, 401), (self.customer, 403), (self.staff, 403)):
            with self.subTest(status=status, user=user):
                if user:
                    browser.force_login(user)
                    self.assertNotIn('can_manage_bookings', browser.get(reverse('account-session')).json())
                self.assertEqual(browser.get(reverse('staff-pending-bookings')).status_code, status)
                self.assertEqual(self.post_json(browser, 'staff-booking-decision', payload).status_code, status)
        browser.force_login(self.admin)
        self.assertEqual(browser.post(reverse('staff-booking-decision'), payload, content_type='application/json').status_code, 403)
        booking.refresh_from_db()
        self.assertEqual(booking.status, BookingStatus.PENDING)

    def test_bulk_confirmation_and_cancellation_are_visible_to_customers(self):
        first, _ = self.make_booking(self.customer)
        second, guest_code = self.make_booking()
        third, _ = self.make_booking(self.customer)
        admin = Client(enforce_csrf_checks=True)
        admin.force_login(self.admin)
        confirmed = self.post_json(admin, 'staff-booking-decision', {
            'booking_ids': [first.pk], 'status': 'confirmed',
        })
        self.assertEqual(confirmed.json(), {'updated': 1})
        cancelled = self.post_json(admin, 'staff-booking-decision', {
            'booking_ids': [second.pk, third.pk], 'status': 'cancelled', 'reason': '  Chef unavailable.  ',
        })
        self.assertEqual(cancelled.json(), {'updated': 2})
        self.assertEqual(admin.get(reverse('staff-pending-bookings')).json(), {'bookings': []})
        customer = Client(enforce_csrf_checks=True)
        customer.force_login(self.customer)
        bookings = customer.get(reverse('booking-status')).json()['bookings']
        self.assertEqual([row['id'] for row in bookings], [third.pk, first.pk])
        self.assertEqual(bookings[0]['cancellation_reason'], 'Chef unavailable.')
        self.assertEqual(bookings[0]['status'], 'cancelled')
        self.assertEqual(bookings[1]['status'], 'confirmed')
        self.assertNotIn('cancellation_reason', bookings[1])
        guest = Client(enforce_csrf_checks=True)
        result = self.post_json(guest, 'booking-status-lookup', {'code': guest_code}).json()
        self.assertEqual(result['status'], 'cancelled')
        self.assertEqual(result['cancellation_reason'], 'Chef unavailable.')

    def test_invalid_or_stale_selection_leaves_pending_booking_unchanged(self):
        pending, _ = self.make_booking()
        confirmed, _ = self.make_booking(status=BookingStatus.CONFIRMED)
        browser = Client(enforce_csrf_checks=True)
        browser.force_login(self.admin)
        for overrides in (
            {'booking_ids': [True]}, {'booking_ids': []}, {'status': 'pending'},
            {'reason': 'X' * 251}, {'reason': '\x00'}, {'reason': '\ud800'},
        ):
            data = {'booking_ids': [pending.pk], 'status': 'cancelled'} | overrides
            self.assertEqual(self.post_json(browser, 'staff-booking-decision', data).status_code, 400)
        stale = self.post_json(browser, 'staff-booking-decision', {
            'booking_ids': [pending.pk, confirmed.pk], 'status': 'cancelled',
        })
        self.assertEqual(stale.status_code, 409)
        pending.refresh_from_db()
        self.assertEqual(pending.status, BookingStatus.PENDING)

    def test_provisioning_does_not_promote_an_existing_customer(self):
        with self.assertRaisesMessage(CommandError, 'Choose a new username.'):
            call_command('create_booking_admin', username=self.customer.username, no_input=True)
        self.customer.refresh_from_db()
        self.assertFalse(self.customer.is_staff)
