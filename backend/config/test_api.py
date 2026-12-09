from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient

class EmptyStateTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_health_is_public(self):
        response = self.client.get('/api/health/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'status': 'ok'})

    def test_login_has_no_seeded_users(self):
        self.assertEqual(User.objects.count(), 0)
        response = self.client.post('/api/auth/login/', {'identifier': 'nobody', 'password': 'bad'}, format='json')
        self.assertEqual(response.status_code, 401)

    def test_registration_creates_operator_and_returns_login_token(self):
        response = self.client.post('/api/auth/register/', {
            'fullName': 'Test Operator',
            'username': 'fleetoperator',
            'email': 'operator@example.com',
            'password': 'R4nd0m!Ships2026',
            'confirmPassword': 'R4nd0m!Ships2026',
        }, format='json')

        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.json()['token'])
        self.assertEqual(response.json()['user']['role'], 'Operator')
        user = User.objects.get(username='fleetoperator')
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertEqual(user.account_profile.department, '')

    def test_registration_rejects_mismatched_passwords_without_creating_user(self):
        response = self.client.post('/api/auth/register/', {
            'fullName': 'Test Operator',
            'username': 'fleetoperator',
            'email': 'operator@example.com',
            'password': 'R4nd0m!Ships2026',
            'confirmPassword': 'Different!2026',
        }, format='json')

        self.assertEqual(response.status_code, 400)
        self.assertEqual(User.objects.count(), 0)

    def test_vessel_collection_is_empty(self):
        user = User.objects.create_user(username='testoperator', password='test-password')
        self.client.force_authenticate(user)
        response = self.client.get('/api/vessels/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [])
