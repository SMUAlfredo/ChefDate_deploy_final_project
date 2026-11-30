from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import TestCase
from django.urls import reverse

from catalog.models import Chef, Cuisine

from .models import Booking, BookingStatus, SimulatedPayment


class ChefPayoutTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        users = get_user_model().objects
        cls.customer = users.create_user('customer')
        cls.staff = users.create_user('staff', is_staff=True)
        cls.reviewer = users.create_user('reviewer', is_staff=True)
        cls.reviewer.user_permissions.add(*Permission.objects.filter(
            content_type__app_label='bookings',
            codename__in=('view_booking', 'view_bookingpricesnapshot', 'view_simulatedpayment'),
        ))
        cuisine = Cuisine.objects.create(slug='italian', name='Italian')
        cls.chef = Chef.objects.create(
            slug='demo-chef', name='<Demo Chef>', cuisine=cuisine,
            base_price_cad=Decimal('165.00'), rating=Decimal('4.5'),
        )

    def make_booking(self, *, paid=True, confirmed=True):
        response = self.client.post(reverse('booking-create'), {
            'customer_name': 'Private Demo Guest',
            'customer_email': 'guest@example.test',
            'customer_phone': '902-555-0101',
            'event_address': '1 Sample Street',
            'event_at': '2030-05-28T18:00:00Z',
            'guest_count': 5,
            'cuisine_type': 'Italian',
            'preferred_chef_slug': self.chef.slug,
            'add_on_slugs': ['cleaning'],
            'simulate_payment': paid,
        }, content_type='application/json')
        self.assertEqual(response.status_code, 201)
        booking = Booking.objects.get(pk=response.json()['id'])
        if confirmed:
            booking.status = BookingStatus.CONFIRMED
            booking.save(update_fields=['status'])
        return booking

    def test_anonymous_customers_and_staff_without_permissions_are_denied(self):
        url = reverse('chef-payouts')
        self.assertRedirects(self.client.get(url), f'/admin/login/?next={url}', fetch_redirect_response=False)
        self.client.force_login(self.customer)
        self.assertEqual(self.client.get(url).status_code, 302)
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(url).status_code, 403)

    def test_authorized_staff_see_only_matching_confirmed_simulations(self):
        eligible = self.make_booking()
        pending = self.make_booking(confirmed=False)
        unpaid = self.make_booking(paid=False)
        mismatched = self.make_booking()
        SimulatedPayment.objects.filter(booking=mismatched).update(amount_cad=Decimal('1.00'))
        self.chef.base_price_cad = Decimal('200.00')
        self.chef.save(update_fields=['base_price_cad'])
        self.client.force_login(self.reviewer)

        url = reverse('chef-payouts')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertIn('no-store', response['Cache-Control'])
        self.assertContains(response, f'#{eligible.pk}')
        self.assertContains(response, '&lt;Demo Chef&gt;')
        self.assertContains(response, '165.00')
        for booking in (pending, unpaid, mismatched):
            self.assertNotContains(response, f'#{booking.pk}')
        self.assertNotContains(response, 'Private Demo Guest')
        self.assertNotContains(response, 'guest@example.test')
        self.assertEqual(self.client.post(url).status_code, 405)
        changelist = self.client.get(reverse('admin:bookings_booking_changelist'))
        self.assertContains(changelist, f'href="{url}"')
