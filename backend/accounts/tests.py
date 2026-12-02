from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import Client, TestCase
from django.urls import reverse

from bookings.models import Booking, BookingStatus

from .models import BookingOwner


class CustomerAccountTests(TestCase):
    password = 'Synthetic demo password 842!'

    def setUp(self):
        cache.clear()
        self.client = Client(enforce_csrf_checks=True)
        self.profile_url = reverse('customer-profile')
        self.status_url = reverse('customer-booking-status')
        self.registration = {
            'username': 'demo-customer',
            'email': 'customer@example.invalid',
            'password1': self.password,
            'password2': self.password,
        }

    def csrf_headers(self):
        token = self.client.get(reverse('booking-csrf')).json()['csrfToken']
        return {'X-CSRFToken': token}

    def post_account(self, name, data=None):
        return self.client.post(reverse(name), data or {}, headers=self.csrf_headers())

    def post_booking(self, **extra_fields):
        payload = {
            'customer_name': 'Synthetic Customer',
            'customer_email': 'receipt@example.invalid',
            'customer_phone': '+1 902 555 0100',
            'event_address': '42 Example Street',
            'event_at': '2035-07-14T19:30:00-03:00',
            'guest_count': 6,
            'cuisine_type': 'Italian',
            'allergy_notes': 'Synthetic allergy',
            **extra_fields,
        }
        return self.client.post(
            reverse('booking-create'), payload, content_type='application/json', headers=self.csrf_headers(),
        )

    def test_registration_profile_logout_and_login(self):
        self.assertEqual(self.client.get(self.profile_url).status_code, 401)
        self.assertEqual(self.client.post(reverse('customer-register'), self.registration).status_code, 403)
        response = self.post_account('customer-register', self.registration)
        self.assertEqual(response.status_code, 201)
        profile = {'username': 'demo-customer', 'email': 'customer@example.invalid'}
        self.assertEqual(self.client.get(self.profile_url).json(), profile)
        user = get_user_model().objects.get(username=profile['username'])
        self.assertFalse(user.is_staff)
        self.assertNotEqual(user.password, self.password)
        self.assertEqual(self.client.post(reverse('customer-logout')).status_code, 403)
        self.assertEqual(self.post_account('customer-logout').status_code, 200)
        self.assertEqual(self.client.get(self.profile_url).status_code, 401)
        duplicate = self.post_account('customer-register', self.registration)
        self.assertIn('username', duplicate.json()['errors'])
        bad_login = self.post_account('customer-login', {'username': profile['username'], 'password': 'wrong'})
        self.assertEqual(bad_login.status_code, 400)
        self.assertEqual(self.client.get(self.profile_url).status_code, 401)
        self.assertEqual(self.post_account('customer-login', {
            'username': profile['username'], 'password': self.password,
        }).json(), profile)

    def test_profile_edits_require_own_session_csrf_and_current_password(self):
        url = reverse('customer-profile-update')
        data = {
            'username': 'updated-customer',
            'email': 'updated@example.invalid',
            'current_password': self.password,
        }
        self.assertEqual(self.client.post(url, data, headers=self.csrf_headers()).status_code, 401)
        self.assertEqual(self.post_account('customer-register', self.registration).status_code, 201)
        self.assertEqual(self.client.post(url, data).status_code, 403)
        customer = get_user_model().objects.get(username=self.registration['username'])
        other = get_user_model().objects.create_user(username='another-customer')
        booking_id = self.post_booking().json()['id']

        for field, value in (
            ('current_password', 'incorrect'),
            ('username', other.username),
            ('email', 'invalid-email'),
        ):
            with self.subTest(field=field):
                rejected = self.post_account('customer-profile-update', {**data, field: value})
                self.assertEqual(rejected.status_code, 400)
                self.assertIn(field, rejected.json()['errors'])
                customer.refresh_from_db()
                self.assertEqual(customer.username, self.registration['username'])
                self.assertEqual(customer.email, self.registration['email'])

        response = self.post_account('customer-profile-update', {
            **data, 'user_id': other.pk, 'is_staff': True,
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'username': data['username'], 'email': data['email']})
        self.assertEqual(self.client.get(self.profile_url).json(), response.json())
        customer.refresh_from_db()
        other.refresh_from_db()
        self.assertEqual(customer.username, data['username'])
        self.assertEqual(customer.email, data['email'])
        self.assertFalse(customer.is_staff)
        self.assertEqual(other.username, 'another-customer')
        self.assertEqual(self.client.get(self.status_url).json()['bookings'][0]['id'], booking_id)

    def test_booking_status_is_owned_by_session_and_updates(self):
        self.assertEqual(self.client.get(self.status_url).status_code, 401)
        guest = self.post_booking()
        self.assertEqual(guest.status_code, 201)
        self.assertFalse(BookingOwner.objects.filter(booking_id=guest.json()['id']).exists())

        other = get_user_model().objects.create_user(username='other-customer')
        self.assertEqual(self.post_account('customer-register', self.registration).status_code, 201)
        response = self.post_booking(customer_id=other.pk, owner=other.pk)
        self.assertEqual(response.status_code, 201)
        booking_id = response.json()['id']
        self.assertEqual(BookingOwner.objects.get(booking_id=booking_id).customer.username, 'demo-customer')
        status = self.client.get(self.status_url)
        self.assertEqual([item['id'] for item in status.json()['bookings']], [booking_id])
        self.assertEqual(status.json()['bookings'][0]['status'], 'Pending')
        self.assertNotContains(status, 'Synthetic allergy')
        self.assertNotContains(status, 'receipt@example.invalid')

        Booking.objects.filter(pk=booking_id).update(status=BookingStatus.CONFIRMED)
        self.assertEqual(self.client.get(self.status_url).json()['bookings'][0]['status'], 'Confirmed')

        self.client.force_login(other)
        self.assertEqual(self.client.get(self.status_url).json(), {'bookings': []})

    def test_repeated_invalid_logins_are_throttled(self):
        from .views import ATTEMPT_LIMIT

        headers = self.csrf_headers()
        url = reverse('customer-login')
        for _ in range(ATTEMPT_LIMIT):
            self.assertEqual(self.client.post(url, {}, headers=headers).status_code, 400)
        self.assertEqual(self.client.post(url, {}, headers=headers).status_code, 429)
