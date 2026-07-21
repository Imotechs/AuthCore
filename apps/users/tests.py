from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from users.models import User


class AuthTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.register_url = '/api/auth/register/'
        self.login_url = '/api/auth/login/'
        self.logout_url = '/api/auth/logout/'
        self.refresh_url = '/api/auth/refresh/'
        self.profile_url = '/api/auth/profile/'
        self.user_data = {
            'email': 'test@example.com',
            'password': 'Str0ng!Pass',
            'password_confirm': 'Str0ng!Pass',
            'first_name': 'Test',
            'last_name': 'User',
        }

    def test_register_success(self):
        resp = self.client.post(self.register_url, self.user_data, format='json')
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertEqual(resp.data['email'], 'test@example.com')
        self.assertTrue(User.objects.filter(email='test@example.com').exists())

    def test_register_password_mismatch(self):
        data = {**self.user_data, 'password_confirm': 'WrongPass123!'}
        resp = self.client.post(self.register_url, data, format='json')
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_weak_password(self):
        data = {**self.user_data, 'password': 'short', 'password_confirm': 'short'}
        resp = self.client.post(self.register_url, data, format='json')
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_duplicate_email(self):
        self.client.post(self.register_url, self.user_data, format='json')
        resp = self.client.post(self.register_url, self.user_data, format='json')
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_success(self):
        self.client.post(self.register_url, self.user_data, format='json')
        resp = self.client.post(self.login_url, {
            'email': 'test@example.com', 'password': 'Str0ng!Pass',
        }, format='json')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertIn('access', resp.data)
        self.assertIn('refresh', resp.data)
        self.assertIn('user', resp.data)

    def test_login_invalid_credentials(self):
        resp = self.client.post(self.login_url, {
            'email': 'nonexist@test.com', 'password': 'wrong',
        }, format='json')
        self.assertEqual(resp.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_login_inactive_user(self):
        self.client.post(self.register_url, self.user_data, format='json')
        User.objects.filter(email='test@example.com').update(is_active=False)
        resp = self.client.post(self.login_url, {
            'email': 'test@example.com', 'password': 'Str0ng!Pass',
        }, format='json')
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    def test_logout_success(self):
        self.client.post(self.register_url, self.user_data, format='json')
        login_resp = self.client.post(self.login_url, {
            'email': 'test@example.com', 'password': 'Str0ng!Pass',
        }, format='json')
        refresh = login_resp.data['refresh']
        token = login_resp.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        resp = self.client.post(self.logout_url, {'refresh': refresh}, format='json')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)

    def test_logout_without_token(self):
        self.client.post(self.register_url, self.user_data, format='json')
        login_resp = self.client.post(self.login_url, {
            'email': 'test@example.com', 'password': 'Str0ng!Pass',
        }, format='json')
        token = login_resp.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        resp = self.client.post(self.logout_url, {}, format='json')
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

    def test_token_refresh(self):
        self.client.post(self.register_url, self.user_data, format='json')
        login_resp = self.client.post(self.login_url, {
            'email': 'test@example.com', 'password': 'Str0ng!Pass',
        }, format='json')
        resp = self.client.post(self.refresh_url, {
            'refresh': login_resp.data['refresh']
        }, format='json')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertIn('access', resp.data)

    def test_profile_authenticated(self):
        self.client.post(self.register_url, self.user_data, format='json')
        login_resp = self.client.post(self.login_url, {
            'email': 'test@example.com', 'password': 'Str0ng!Pass',
        }, format='json')
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {login_resp.data["access"]}')
        resp = self.client.get(self.profile_url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data['email'], 'test@example.com')

    def test_profile_unauthenticated(self):
        resp = self.client.get(self.profile_url)
        self.assertEqual(resp.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_profile_update(self):
        self.client.post(self.register_url, self.user_data, format='json')
        login_resp = self.client.post(self.login_url, {
            'email': 'test@example.com', 'password': 'Str0ng!Pass',
        }, format='json')
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {login_resp.data["access"]}')
        resp = self.client.patch(self.profile_url, {'first_name': 'Updated'}, format='json')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data['first_name'], 'Updated')

    def test_soft_delete(self):
        self.client.post(self.register_url, self.user_data, format='json')
        login_resp = self.client.post(self.login_url, {
            'email': 'test@example.com', 'password': 'Str0ng!Pass',
        }, format='json')
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {login_resp.data["access"]}')
        resp = self.client.delete(self.profile_url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        user = User.objects.get(email='test@example.com')
        self.assertFalse(user.is_active)
        self.assertIsNotNone(user.deleted_at)

    def test_deleted_user_token_rejected(self):
        self.client.post(self.register_url, self.user_data, format='json')
        login_resp = self.client.post(self.login_url, {
            'email': 'test@example.com', 'password': 'Str0ng!Pass',
        }, format='json')
        token = login_resp.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        self.client.delete(self.profile_url)
        resp = self.client.get(self.profile_url)
        self.assertEqual(resp.status_code, status.HTTP_401_UNAUTHORIZED)
