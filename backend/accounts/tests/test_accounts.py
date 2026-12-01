from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import Client, TestCase

from ..views import ATTEMPT_LIMIT


class AccountTests(TestCase):
    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)
        self.client = Client(enforce_csrf_checks=True)
        self.password = 'Synthetic-demo-password-423!'
        self.registration = {
            'username': 'demo_guest',
            'email': 'guest@example.com',
            'password1': self.password,
            'password2': self.password,
        }

    def post(self, action, fields=None):
        token = self.client.get('/api/bookings/csrf/').json()['csrfToken']
        return self.client.post(f'/api/account/{action}/', fields or {}, HTTP_X_CSRFTOKEN=token)

    def test_signup_logout_and_login(self):
        self.assertEqual(self.client.get('/api/account/').status_code, 401)
        response = self.post('register', self.registration)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json(), {'username': 'demo_guest'})
        self.assertIn('no-store', response['Cache-Control'])
        user = get_user_model().objects.get(username='demo_guest')
        self.assertNotEqual(user.password, self.password)
        self.assertTrue(user.check_password(self.password))
        self.assertFalse(user.is_staff)
        self.assertTrue(response.cookies['sessionid']['httponly'])
        self.assertEqual(self.client.get('/api/account/').json(), {'username': 'demo_guest'})
        self.assertEqual(self.post('sign-out').status_code, 200)
        self.assertEqual(self.client.get('/api/account/').status_code, 401)
        self.assertEqual(self.post('sign-in', {'username': user.username, 'password': self.password}).status_code, 200)

    def test_invalid_signup_and_credentials(self):
        response = self.post('register', {**self.registration, 'password2': 'mismatch'})
        self.assertEqual(response.status_code, 400)
        self.assertIn('password2', response.json()['errors'])
        self.assertFalse(get_user_model().objects.exists())
        response = self.post('sign-in', {'username': 'missing', 'password': self.password})
        self.assertEqual(response.status_code, 400)
        self.assertIn('__all__', response.json()['errors'])
        self.assertEqual(self.client.get('/api/account/').status_code, 401)

    def test_writes_require_post_and_csrf(self):
        for action in ('register', 'sign-in', 'sign-out'):
            with self.subTest(action=action):
                path = f'/api/account/{action}/'
                self.assertEqual(self.client.get(path).status_code, 405)
                self.assertEqual(self.client.post(path).status_code, 403)

    def test_login_attempts_are_limited(self):
        fields = {'username': '', 'password': ''}
        for _ in range(ATTEMPT_LIMIT):
            self.assertEqual(self.post('sign-in', fields).status_code, 400)
        self.assertEqual(self.post('sign-in', fields).status_code, 429)
# VA
