from secrets import token_urlsafe

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.management import call_command
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from catalog.models import Chef

from .models import Booking, BookingStatus


class StaffAssignmentTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_demo_catalog', verbosity=0)
        cls.chef = Chef.objects.order_by('pk').first()
        cls.booking = Booking.objects.create(
            customer_name='Demo Guest',
            customer_email='guest@example.invalid',
            customer_phone='+1 902 555 0100',
            event_address='42 Example Street',
            event_at=timezone.now(),
            guest_count=6,
            cuisine_type=cls.chef.cuisine.name,
        )
        cls.coordinator = cls.staff_with_permission('change_booking')
        cls.viewer = cls.staff_with_permission('view_booking')

    @staticmethod
    def staff_with_permission(codename):
        user = get_user_model().objects.create_user(username=codename, is_staff=True)
        user.user_permissions.add(Permission.objects.get(
            content_type__app_label='bookings', codename=codename,
        ))
        return user

    def setUp(self):
        self.client = Client(enforce_csrf_checks=True)
        self.url = reverse('admin:bookings_booking_change', args=[self.booking.pk])
        self.data = {
            'customer_name': self.booking.customer_name,
            'customer_email': self.booking.customer_email,
            'customer_phone': self.booking.customer_phone,
            'event_address': self.booking.event_address,
            'event_at_0': '2035-05-01',
            'event_at_1': '18:30',
            'guest_count': 6,
            'cuisine_type': self.booking.cuisine_type,
            'allergy_notes': '',
            'status': BookingStatus.CONFIRMED,
            'assigned_chef': self.chef.pk,
            '_save': 'Save',
        }

    def post_as(self, user, **changes):
        self.client.force_login(user)
        page = self.client.get(self.url)
        self.assertEqual(page.status_code, 200)
        return self.client.post(
            self.url, {**self.data, **changes},
            headers={'X-CSRFToken': self.client.cookies['csrftoken'].value},
        )

    def test_coordinator_assigns_and_confirms(self):
        response = self.post_as(self.coordinator)
        self.assertEqual(response.status_code, 302)
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, BookingStatus.CONFIRMED)
        self.assertEqual(self.booking.assigned_chef, self.chef)
        self.assertIsNone(self.booking.preferred_chef)

    def test_confirmation_requires_chef(self):
        response = self.post_as(self.coordinator, assigned_chef='')
        self.assertContains(response, 'Assign a chef before confirming this booking.')
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, BookingStatus.PENDING)

    def test_view_only_and_anonymous_users_cannot_assign(self):
        self.assertEqual(self.client.get(self.url).status_code, 302)
        csrf = self.client.get(reverse('booking-csrf')).json()['csrfToken']
        response = self.client.post(self.url, self.data, headers={'X-CSRFToken': csrf})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.post_as(self.viewer).status_code, 403)
        self.booking.refresh_from_db()
        self.assertIsNone(self.booking.assigned_chef)
        self.assertEqual(self.booking.status, BookingStatus.PENDING)

    def test_admin_login_redirects_to_the_reservation_list(self):
        password = token_urlsafe()
        admin = get_user_model().objects.create_superuser(
            username='reservation_admin', password=password,
        )
        confirmed = Booking.objects.create(
            customer_name='Second Demo Guest',
            event_at=timezone.now(),
            guest_count=2,
            status=BookingStatus.CONFIRMED,
            assigned_chef=self.chef,
        )
        url = reverse('admin:bookings_booking_changelist')
        login = self.client.get(url, follow=True)
        self.assertContains(login, 'ChefDate Staff Sign-In')
        self.assertContains(login, 'Back to ChefDate')
        self.assertContains(login, 'bookings/staff_login.css')
        self.assertNotContains(login, self.booking.customer_name)

        data = {'username': admin.username, 'next': url}
        headers = {'X-CSRFToken': self.client.cookies['csrftoken'].value}
        rejected = self.client.post(
            reverse('admin:login'), {**data, 'password': token_urlsafe()}, headers=headers,
        )
        self.assertContains(rejected, 'Please enter the correct username and password')
        response = self.client.post(
            reverse('admin:login'), {**data, 'password': password}, headers=headers,
        )
        self.assertRedirects(response, url)
        page = self.client.get(url)
        self.assertContains(page, self.booking.customer_name)
        self.assertContains(page, confirmed.customer_name)

    def test_reservation_list_denies_customers_and_staff_without_booking_permissions(self):
        url = reverse('admin:bookings_booking_changelist')
        for is_staff in (False, True):
            with self.subTest(is_staff=is_staff):
                user = get_user_model().objects.create_user(
                    username=f'demo-user-{is_staff}', is_staff=is_staff,
                )
                self.client.force_login(user)
                response = self.client.get(url)
                self.assertEqual(response.status_code, 403 if is_staff else 302)
                self.assertNotIn(self.booking.customer_name.encode(), response.content)

    def test_confirmation_requires_csrf_token(self):
        self.client.force_login(self.coordinator)
        self.assertEqual(self.client.post(self.url, self.data).status_code, 403)
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, BookingStatus.PENDING)
