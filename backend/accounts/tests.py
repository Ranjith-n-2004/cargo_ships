from datetime import timedelta

from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import AccessToken


class SessionRecoveryTests(APITestCase):
    def test_expired_token_allows_new_login_but_cannot_write_cargo(self):
        user = User.objects.create_user('operator', password='demo-test-password')
        expired = AccessToken.for_user(user)
        expired.set_exp(lifetime=timedelta(minutes=-1))
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {expired}')
        self.assertEqual(self.client.post('/api/cargo/', {}).status_code, 401)
        url = '/api/auth/login/'
        credentials = {'identifier': user.username, 'password': 'demo-test-password'}
        self.assertEqual(self.client.post(url, {**credentials, 'password': 'wrong'}).status_code, 401)
        login = self.client.post(url, credentials)
        self.assertEqual(login.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + login.data['token'])
        self.assertEqual(self.client.get('/api/cargo/').status_code, 200)

    def test_cookie_renewal_is_bound_to_login_and_cleared_on_logout(self):
        User.objects.create_user('tester', password='demo-test-password')
        res = self.client.post('/api/auth/login/', {'identifier': 'tester', 'password': 'demo-test-password'})
        self.assertTrue(res.cookies['gfms_refresh']['httponly'])
        sid = AccessToken(res.data['token'])['sid']
        url = '/api/auth/refresh/'
        self.assertEqual(self.client.post(url, {'sid': 'wrong'}).status_code, 401)
        refreshed = self.client.post(url, {'sid': sid})
        self.assertEqual(refreshed.status_code, 200)
        self.assertEqual(AccessToken(refreshed.data['token'])['sid'], sid)
        self.assertEqual(self.client.post('/api/auth/logout/', {'sid': sid}).status_code, 204)
        self.assertEqual(self.client.post(url, {'sid': sid}).status_code, 401)
