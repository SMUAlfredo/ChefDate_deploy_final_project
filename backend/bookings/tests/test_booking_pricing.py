from decimal import Decimal
from unittest.mock import patch

from django.db import IntegrityError
from django.test import Client, TestCase
from django.urls import reverse

from catalog.add_ons import ADD_ONS, AddOn
from catalog.models import Chef, Cuisine

from ..models import Booking, BookingPriceSnapshot, BookingStatus


class BookingPricingTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cuisine = Cuisine.objects.create(slug='indian', name='Indian')
        cls.chef = Chef.objects.create(
            slug='demo-neha-sen',
            name='Demo Chef',
            cuisine=cuisine,
            base_price_cad=Decimal('165.00'),
            rating=Decimal('4.5'),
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

    def test_saves_both_add_ons_and_prices_from_the_catalog(self):
        response = self.post_booking(
            preferred_chef_slug=self.chef.slug, add_on_slugs=['cleaning', 'waitstaff'], total_cad='1.00',
        )

        self.assertEqual(response.status_code, 201)
        booking = Booking.objects.get()
        self.assertEqual(response.json(), {'id': booking.pk})
        self.assertEqual(booking.status, BookingStatus.PENDING)
        self.assertEqual(booking.preferred_chef, self.chef)
        snapshot = booking.price_snapshot
        self.assertEqual(snapshot.chef_price_cad, Decimal('165.00'))
        self.assertEqual(snapshot.add_on_charges, [
            {'slug': 'cleaning', 'price_cad': '50.00'},
            {'slug': 'waitstaff', 'price_cad': '80.00'},
        ])
        self.assertEqual(snapshot.subtotal_cad, Decimal('295.00'))
        self.assertEqual(snapshot.platform_fee_cad, Decimal('44.25'))
        self.assertEqual(snapshot.total_cad, Decimal('386.75'))

    def test_saved_prices_survive_catalog_changes(self):
        response = self.post_booking(preferred_chef_slug=self.chef.slug, add_on_slugs=['cleaning'])
        self.assertEqual(response.status_code, 201)

        Chef.objects.filter(pk=self.chef.pk).update(base_price_cad=Decimal('999.00'))
        with patch.dict(ADD_ONS, {'cleaning': AddOn('Cleaning', Decimal('99.00'))}):
            snapshot = BookingPriceSnapshot.objects.get(booking_id=response.json()['id'])
            self.assertEqual(snapshot.chef_price_cad, Decimal('165.00'))
            self.assertEqual(snapshot.add_on_charges, [{'slug': 'cleaning', 'price_cad': '50.00'}])
            self.assertEqual(snapshot.total_cad, Decimal('281.87'))

    def test_saves_the_adjusted_price_for_extra_guests(self):
        response = self.post_booking(
            preferred_chef_slug=self.chef.slug, add_on_slugs=['cleaning', 'waitstaff'], guest_count=6,
        )

        self.assertEqual(response.status_code, 201)
        snapshot = BookingPriceSnapshot.objects.get(booking_id=response.json()['id'])
        self.assertEqual(snapshot.chef_price_cad, Decimal('181.50'))
        self.assertEqual(snapshot.subtotal_cad, Decimal('311.50'))
        self.assertEqual(snapshot.platform_fee_cad, Decimal('46.73'))
        self.assertEqual(snapshot.total_cad, Decimal('408.38'))

    def test_unrepresentable_price_is_rejected_without_a_booking(self):
        response = self.post_booking(preferred_chef_slug=self.chef.slug, guest_count=10000000)

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json(), {'errors': {'guest_count': ['max_value']}})
        self.assertFalse(Booking.objects.exists())

    def test_invalid_add_ons_return_field_errors_without_saving(self):
        cases = (
            (None, 'invalid_type'),
            ('cleaning', 'invalid_type'),
            ({'cleaning': 1}, 'invalid_type'),
            ([1], 'invalid_type'),
            (['unknown'], 'invalid_selection'),
            (['cleaning', 'cleaning'], 'invalid_selection'),
        )
        for slugs, code in cases:
            with self.subTest(slugs=slugs):
                response = self.post_booking(preferred_chef_slug=self.chef.slug, add_on_slugs=slugs)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json(), {'errors': {'add_on_slugs': [code]}})
        self.assertFalse(Booking.objects.exists())
        self.assertFalse(BookingPriceSnapshot.objects.exists())

    def test_add_ons_require_a_valid_chef(self):
        cases = (
            ({}, 'required'),
            ({'preferred_chef_slug': 'missing-chef'}, 'unknown_chef'),
            ({'preferred_chef_slug': self.chef.slug, 'cuisine_type': 'Italian'}, 'cuisine_mismatch'),
        )
        for selections, code in cases:
            with self.subTest(selections=selections):
                response = self.post_booking(add_on_slugs=['cleaning'], **selections)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json(), {'errors': {'preferred_chef_slug': [code]}})
        self.assertFalse(Booking.objects.exists())

    def test_chef_only_request_saves_a_snapshot_when_add_ons_are_omitted(self):
        response = self.post_booking(preferred_chef_slug=self.chef.slug)

        self.assertEqual(response.status_code, 201)
        snapshot = BookingPriceSnapshot.objects.get(booking_id=response.json()['id'])
        self.assertEqual(snapshot.add_on_charges, [])
        self.assertEqual(snapshot.total_cad, Decimal('216.32'))

    def test_requests_without_a_chef_keep_the_original_behavior(self):
        for selections in ({}, {'add_on_slugs': []}):
            with self.subTest(selections=selections):
                response = self.post_booking(**selections)

                self.assertEqual(response.status_code, 201)
                booking = Booking.objects.get(pk=response.json()['id'])
                self.assertEqual(booking.status, BookingStatus.PENDING)
                self.assertIsNone(booking.preferred_chef_id)
        self.assertFalse(BookingPriceSnapshot.objects.exists())

    def test_snapshot_failure_rolls_back_the_booking(self):
        with patch.object(BookingPriceSnapshot.objects, 'create', side_effect=IntegrityError):
            with self.assertRaises(IntegrityError):
                self.post_booking(preferred_chef_slug=self.chef.slug, add_on_slugs=['cleaning'])

        self.assertFalse(Booking.objects.exists())
# VA
