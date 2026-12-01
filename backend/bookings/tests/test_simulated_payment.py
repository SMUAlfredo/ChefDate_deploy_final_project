from decimal import Decimal
from unittest.mock import patch

from django.db import IntegrityError
from django.test import Client, TestCase
from django.urls import reverse

from catalog.models import Chef, Cuisine

from ..models import Booking, BookingPriceSnapshot, BookingStatus, SimulatedPayment


class SimulatedPaymentTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cuisine = Cuisine.objects.create(slug='indian', name='Indian')
        cls.chef = Chef.objects.create(
            slug='demo-neha-sen', name='Demo Chef', cuisine=cuisine,
            base_price_cad=Decimal('165.00'), rating=Decimal('4.5'),
        )

    def setUp(self):
        self.client = Client(enforce_csrf_checks=True)
        token = self.client.get(reverse('booking-csrf')).json()['csrfToken']
        self.csrf_headers = {'X-CSRFToken': token}

    def post_booking(self, **selections):
        payload = {
            'customer_name': 'Sample Guest',
            'customer_email': 'guest@example.test',
            'customer_phone': '902-555-0101',
            'event_address': '1 Sample Street',
            'event_at': '2027-05-28T18:00:00Z',
            'guest_count': 5,
            'cuisine_type': 'Indian',
        }
        return self.client.post(
            reverse('booking-create'), payload | selections,
            content_type='application/json', headers=self.csrf_headers,
        )

    def assert_no_booking_writes(self):
        self.assertFalse(Booking.objects.exists())
        self.assertFalse(BookingPriceSnapshot.objects.exists())
        self.assertFalse(SimulatedPayment.objects.exists())

    def test_records_the_server_total_and_leaves_booking_pending(self):
        response = self.post_booking(
            simulate_payment=True, preferred_chef_slug=self.chef.slug, add_on_slugs=['cleaning', 'waitstaff'],
        )

        self.assertEqual(response.status_code, 201)
        booking = Booking.objects.get()
        self.assertEqual(response.json(), {'id': booking.pk})
        self.assertEqual(booking.status, BookingStatus.PENDING)
        self.assertEqual(booking.price_snapshot.total_cad, Decimal('386.75'))
        self.assertEqual(booking.price_snapshot.add_on_charges, [
            {'slug': 'cleaning', 'price_cad': '50.00'},
            {'slug': 'waitstaff', 'price_cad': '80.00'},
        ])
        self.assertEqual(booking.simulated_payment.amount_cad, Decimal('386.75'))
        self.assertEqual(booking.simulated_payment.outcome, SimulatedPayment.Outcome.SUCCEEDED)

    def test_omitted_or_false_flag_preserves_booking_creation(self):
        for selections in ({}, {'simulate_payment': False}):
            with self.subTest(selections=selections):
                response = self.post_booking(**selections)
                self.assertEqual(response.status_code, 201)
                booking = Booking.objects.get(pk=response.json()['id'])
                self.assertEqual(booking.status, BookingStatus.PENDING)
                self.assertIsNone(booking.preferred_chef_id)

        priced_response = self.post_booking(simulate_payment=False, preferred_chef_slug=self.chef.slug)
        self.assertEqual(priced_response.status_code, 201)
        priced_booking = Booking.objects.get(pk=priced_response.json()['id'])
        self.assertEqual(priced_booking.price_snapshot.total_cad, Decimal('216.32'))
        self.assertFalse(SimulatedPayment.objects.exists())

    def test_rejects_non_boolean_simulation_flags(self):
        for flag in (None, 1, 'true'):
            with self.subTest(flag=flag):
                response = self.post_booking(simulate_payment=flag)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json(), {'errors': {'simulate_payment': ['invalid_type']}})

        self.assert_no_booking_writes()

    def test_invalid_selections_write_nothing(self):
        cases = (
            ({}, 'preferred_chef_slug', 'required'),
            ({'preferred_chef_slug': 'missing-chef'}, 'preferred_chef_slug', 'unknown_chef'),
            ({'preferred_chef_slug': self.chef.slug, 'add_on_slugs': ['unknown']}, 'add_on_slugs', 'invalid_selection'),
            ({'preferred_chef_slug': self.chef.slug, 'add_on_slugs': ['cleaning', 'cleaning']}, 'add_on_slugs', 'invalid_selection'),
        )
        for selections, field, code in cases:
            with self.subTest(selections=selections):
                response = self.post_booking(simulate_payment=True, **selections)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json(), {'errors': {field: [code]}})

        self.assert_no_booking_writes()

    def test_rejects_card_fields_and_client_totals_without_echoing_values(self):
        for field in ('card_number', 'expiry', 'cvv', 'tax_cad', 'total_cad'):
            with self.subTest(field=field):
                response = self.post_booking(
                    simulate_payment=True, preferred_chef_slug=self.chef.slug, **{field: 'sample value'},
                )
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json(), {'errors': {'simulate_payment': ['unexpected_fields']}})

        self.assert_no_booking_writes()

    def test_simulation_requires_csrf(self):
        response = self.client.post(
            reverse('booking-create'), {'simulate_payment': True}, content_type='application/json',
        )

        self.assertEqual(response.status_code, 403)
        self.assert_no_booking_writes()

    def test_payment_write_failure_rolls_back_booking_and_snapshot(self):
        def fail_payment(**values):
            booking = values['booking']
            self.assertTrue(Booking.objects.filter(pk=booking.pk).exists())
            self.assertEqual(BookingPriceSnapshot.objects.get(booking=booking).total_cad, values['amount_cad'])
            raise IntegrityError('Simulated test write failure')

        with patch.object(SimulatedPayment.objects, 'create', side_effect=fail_payment):
            with self.assertRaises(IntegrityError):
                self.post_booking(simulate_payment=True, preferred_chef_slug=self.chef.slug)

        self.assert_no_booking_writes()
# VA
