from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from catalog.models import Chef, Cuisine

from ..models import Booking, BookingStatus
from ..status_access import booking_code_digest


class BookingStatusTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cuisine = Cuisine.objects.create(name='Indian', slug='indian')
        cls.chef = Chef.objects.create(
            cuisine=cuisine, name='Demo Chef', slug='demo-status-chef',
            base_price_cad=Decimal('165.00'), rating=Decimal('4.5'),
        )
        cls.first_user = get_user_model().objects.create_user(username='first-guest')
        cls.second_user = get_user_model().objects.create_user(username='second-guest')

    def post_json(self, browser, route, payload):
        token = browser.get(reverse('booking-csrf')).json()['csrfToken']
        return browser.post(
            reverse(route), payload, content_type='application/json', headers={'X-CSRFToken': token},
        )

    def create_booking(self, browser, **changes):
        data = {
            'customer_name': 'Sample Guest',
            'customer_email': 'guest@example.test',
            'customer_phone': '902-555-0101',
            'event_address': '1 Sample Street',
            'event_at': '2027-05-28T18:00:00Z',
            'guest_count': 5,
            'cuisine_type': 'Indian',
            'preferred_chef_slug': self.chef.slug,
            'allergy_notes': 'Sample note',
            'simulate_payment': True,
        }
        response = self.post_json(browser, 'booking-create', data | changes)
        self.assertEqual(response.status_code, 201)
        self.assertIn('no-store', response['Cache-Control'])
        return response.json()['id'], response['X-Booking-Code']

    def test_guest_can_use_private_code_in_another_browser(self):
        booking_id, code = self.create_booking(Client(enforce_csrf_checks=True))
        booking = Booking.objects.get(pk=booking_id)
        self.assertIsNone(booking.owner_id)
        self.assertEqual(booking.booking_code_digest, booking_code_digest(code))
        self.assertNotEqual(booking.booking_code_digest, code)

        browser = Client(enforce_csrf_checks=True)
        result = self.post_json(browser, 'booking-status-lookup', {'code': f' {code} '})
        self.assertEqual(result.status_code, 200)
        self.assertIn('no-store', result['Cache-Control'])
        self.assertEqual(result.json(), {
            'id': booking_id,
            'status': 'pending',
            'event_at': '2027-05-28T18:00:00Z',
            'guest_count': 5,
            'cuisine_type': 'Indian',
            'preferred_chef_name': self.chef.name,
            'total_cad': format(booking.price_snapshot.total_cad, '.2f'),
        })

        Booking.objects.filter(pk=booking_id).update(status=BookingStatus.CONFIRMED)
        self.assertEqual(self.post_json(browser, 'booking-status-lookup', {'code': code}).json()['status'], 'confirmed')

    def test_invalid_codes_and_booking_ids_are_denied(self):
        booking_id, code = self.create_booking(Client())
        browser = Client(enforce_csrf_checks=True)
        account_status = browser.get(reverse('booking-status'), {'id': booking_id})
        self.assertEqual(account_status.status_code, 401)
        self.assertIn('no-store', account_status['Cache-Control'])
        altered_code = ('A' if code[0] != 'A' else 'B') + code[1:]
        for input_code in (None, booking_id, str(booking_id), altered_code):
            result = self.post_json(browser, 'booking-status-lookup', {'code': input_code})
            self.assertEqual(result.status_code, 404)
            self.assertEqual(result.json(), {'error': 'booking_status_unavailable'})
            self.assertIn('no-store', result['Cache-Control'])

        self.assertEqual(browser.get(reverse('booking-status-lookup'), {'code': code}).status_code, 405)
        self.assertEqual(browser.post(
            reverse('booking-status-lookup'), {'code': code}, content_type='application/json',
        ).status_code, 403)

    def test_authenticated_checkout_and_status_use_the_session_owner(self):
        first, second = Client(enforce_csrf_checks=True), Client(enforce_csrf_checks=True)
        first.force_login(self.first_user)
        second.force_login(self.second_user)
        early_id, early_code = self.create_booking(first)
        other_id, other_code = self.create_booking(second)
        recent_id, recent_code = self.create_booking(first, guest_count=6)
        guest_id, guest_code = self.create_booking(Client())
        self.assertEqual(len({early_code, other_code, recent_code, guest_code}), 4)
        self.assertEqual(Booking.objects.get(pk=recent_id).owner_id, self.first_user.pk)
        self.assertEqual(Booking.objects.get(pk=other_id).owner_id, self.second_user.pk)

        result = first.get(reverse('booking-status'), {'id': other_id, 'owner': self.second_user.pk})
        self.assertEqual(result.status_code, 200)
        self.assertIn('no-store', result['Cache-Control'])
        self.assertEqual([item['id'] for item in result.json()['bookings']], [recent_id, early_id])
        self.assertNotContains(result, early_code)
        self.assertNotContains(result, guest_code)
        self.assertNotIn(guest_id, [item['id'] for item in result.json()['bookings']])
        other_result = second.get(reverse('booking-status'))
        self.assertEqual([item['id'] for item in other_result.json()['bookings']], [other_id])
# VA
