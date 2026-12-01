from decimal import Decimal

from django.test import SimpleTestCase

from catalog.models import Chef

from ..pricing import BookingPrice, calculate_booking_price


class BookingPriceTests(SimpleTestCase):
    def setUp(self):
        self.chef = Chef(base_price_cad=Decimal('165.00'))

    def test_prices_chef_without_add_ons(self):
        self.assertEqual(calculate_booking_price(self.chef, []), BookingPrice(
            chef_price_cad=Decimal('165.00'),
            add_on_charges_cad=(),
            subtotal_cad=Decimal('165.00'),
            platform_fee_cad=Decimal('24.75'),
            tax_cad=Decimal('26.57'),
            total_cad=Decimal('216.32'),
        ))

    def test_prices_chef_with_both_add_ons(self):
        self.assertEqual(calculate_booking_price(self.chef, ['cleaning', 'waitstaff']), BookingPrice(
            chef_price_cad=Decimal('165.00'),
            add_on_charges_cad=(('cleaning', Decimal('50.00')), ('waitstaff', Decimal('80.00'))),
            subtotal_cad=Decimal('295.00'),
            platform_fee_cad=Decimal('44.25'),
            tax_cad=Decimal('47.50'),
            total_cad=Decimal('386.75'),
        ))

    def test_rounds_half_cent_fee_up(self):
        chef = Chef(base_price_cad=Decimal('165.10'))
        price = calculate_booking_price(chef, [])

        self.assertEqual(price.platform_fee_cad, Decimal('24.77'))
        self.assertEqual(price.tax_cad, Decimal('26.58'))
        self.assertEqual(price.total_cad, Decimal('216.45'))

    def test_extra_guests_each_add_ten_percent_of_base_chef_price(self):
        cases = ((5, '165.00'), (6, '181.50'), (7, '198.00'))
        for guests, expected_chef_price in cases:
            with self.subTest(guests=guests):
                price = calculate_booking_price(self.chef, ['cleaning'], guests)
                self.assertEqual(price.chef_price_cad, Decimal(expected_chef_price))
                self.assertEqual(price.add_on_charges_cad, (('cleaning', Decimal('50.00')),))

    def test_rounds_adjusted_chef_price_to_cents_before_the_fee(self):
        chef = Chef(base_price_cad=Decimal('165.05'))
        price = calculate_booking_price(chef, [], 6)

        self.assertEqual(price.chef_price_cad, Decimal('181.56'))
        self.assertEqual(price.platform_fee_cad, Decimal('27.23'))

    def test_rejects_unknown_add_on(self):
        with self.assertRaisesRegex(ValueError, 'Unknown add-on slug'):
            calculate_booking_price(self.chef, ['cleaning', 'unknown'])

    def test_rejects_duplicate_add_on(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate add-on slug'):
            calculate_booking_price(self.chef, ['cleaning', 'waitstaff', 'cleaning'])
# VA
