from decimal import Decimal

from django.test import Client, TestCase
from django.urls import reverse

from catalog.models import Chef, Cuisine

from ..models import Booking


class BookingQuoteTests(TestCase):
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
        self.quote_url = reverse('booking-quote')
        token = self.client.get(reverse('booking-csrf')).json()['csrfToken']
        self.csrf_headers = {'X-CSRFToken': token}

    def post_quote(self, payload):
        return self.client.post(
            self.quote_url, payload, content_type='application/json', headers=self.csrf_headers,
        )

    def test_quote_with_both_add_ons_uses_server_prices_without_creating_booking(self):
        count_before = Booking.objects.count()
        response = self.post_quote({
            'preferred_chef_slug': self.chef.slug,
            'add_on_slugs': ['cleaning', 'waitstaff'],
            'total_cad': '1.00',
            'tax_cad': '0.00',
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {
            'currency': 'CAD',
            'chef_price_cad': '165.00',
            'add_on_charges': [
                {'slug': 'cleaning', 'price_cad': '50.00'},
                {'slug': 'waitstaff', 'price_cad': '80.00'},
            ],
            'subtotal_cad': '295.00',
            'platform_fee_cad': '44.25',
            'tax_cad': '47.50',
            'total_cad': '386.75',
        })
        self.assertEqual(Booking.objects.count(), count_before)

    def test_omitted_or_empty_array_quotes_only_the_chef(self):
        for add_ons in ({}, {'add_on_slugs': []}):
            with self.subTest(add_ons=add_ons):
                response = self.post_quote({'preferred_chef_slug': self.chef.slug} | add_ons)

                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json(), {
                    'currency': 'CAD',
                    'chef_price_cad': '165.00',
                    'add_on_charges': [],
                    'subtotal_cad': '165.00',
                    'platform_fee_cad': '24.75',
                    'tax_cad': '26.57',
                    'total_cad': '216.32',
                })

    def test_missing_or_unknown_chef_returns_field_errors(self):
        for payload, code in (({}, 'required'), ({'preferred_chef_slug': 'missing-chef'}, 'unknown_chef')):
            with self.subTest(payload=payload):
                response = self.post_quote(payload)

                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json(), {'errors': {'preferred_chef_slug': [code]}})

    def test_quote_prices_extra_guests_with_both_add_ons(self):
        response = self.post_quote({
            'preferred_chef_slug': self.chef.slug,
            'add_on_slugs': ['cleaning', 'waitstaff'],
            'guest_count': 6,
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['chef_price_cad'], '181.50')
        self.assertEqual(response.json()['subtotal_cad'], '311.50')
        self.assertEqual(response.json()['platform_fee_cad'], '46.73')
        self.assertEqual(response.json()['tax_cad'], '50.15')
        self.assertEqual(response.json()['total_cad'], '408.38')
        self.assertFalse(Booking.objects.exists())

    def test_invalid_guest_counts_return_field_errors(self):
        cases = ((None, 'invalid_type'), ('6', 'invalid_type'), (0, 'min_value'), (10000000, 'max_value'))
        for guests, code in cases:
            with self.subTest(guests=guests):
                response = self.post_quote({'preferred_chef_slug': self.chef.slug, 'guest_count': guests})
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json(), {'errors': {'guest_count': [code]}})

    def test_invalid_add_ons_return_field_errors(self):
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
                response = self.post_quote({'preferred_chef_slug': self.chef.slug, 'add_on_slugs': slugs})

                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json(), {'errors': {'add_on_slugs': [code]}})
        self.assertFalse(Booking.objects.exists())

    def test_requires_post_and_csrf(self):
        self.assertEqual(self.client.get(self.quote_url).status_code, 405)
        response = self.client.post(
            self.quote_url, {'preferred_chef_slug': self.chef.slug}, content_type='application/json',
        )
        self.assertEqual(response.status_code, 403)

    def test_malformed_or_non_object_json_is_rejected(self):
        for body, code in (('{', 'invalid_json'), ('[]', 'expected_json_object')):
            with self.subTest(body=body):
                response = self.post_quote(body)

                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json(), {'error': code})
# VA
