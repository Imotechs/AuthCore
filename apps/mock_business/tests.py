from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from access_control.models import Resource, Action, Role, Permission, UserRole
from users.models import User


class MockBusinessTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            email='viewer@test.com', password='Viewer123!',
            first_name='Viewer', last_name='User'
        )
        prod = Resource.objects.create(name='Product', codename='product')
        read = Action.objects.create(name='Read', codename='read')
        role = Role.objects.create(name='Viewer', codename='viewer')
        Permission.objects.create(role=role, resource=prod, action=read)
        UserRole.objects.create(user=self.user, role=role)

    def _auth(self):
        token = str(RefreshToken.for_user(self.user).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

    def test_product_list_allowed(self):
        self._auth()
        resp = self.client.get('/api/mock/products/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertIn('results', resp.data)
        self.assertGreater(len(resp.data['results']), 0)

    def test_order_list_denied(self):
        self._auth()
        resp = self.client.get('/api/mock/orders/')
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    def test_document_list_denied(self):
        self._auth()
        resp = self.client.get('/api/mock/documents/')
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    def test_report_list_denied(self):
        self._auth()
        resp = self.client.get('/api/mock/reports/')
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    def test_unauthenticated_returns_401(self):
        resp = self.client.get('/api/mock/products/')
        self.assertEqual(resp.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_superuser_bypasses_permission(self):
        admin = User.objects.create_superuser(
            email='super@test.com', password='Super123!',
            first_name='Super', last_name='User'
        )
        token = str(RefreshToken.for_user(admin).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        resp = self.client.get('/api/mock/orders/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
