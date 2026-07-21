from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from access_control.models import Resource, Action, Role, Permission, UserRole
from users.models import User


class AdminAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin_user = User.objects.create_superuser(
            email='admin@test.com', password='Admin123!',
            first_name='Admin', last_name='User'
        )
        self.normal_user = User.objects.create_user(
            email='user@test.com', password='User123!',
            first_name='Normal', last_name='User'
        )
        self.resource = Resource.objects.create(name='Test', codename='test')

    def _auth(self, user=None):
        token = str(RefreshToken.for_user(user or self.admin_user).access_token)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

    def test_admin_list_resources(self):
        self._auth()
        resp = self.client.get('/api/admin/resources/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)

    def test_non_admin_cannot_access(self):
        self._auth(self.normal_user)
        resp = self.client.get('/api/admin/resources/')
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    def test_unauthorized_returns_401(self):
        resp = self.client.get('/api/admin/resources/')
        self.assertEqual(resp.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_admin_crud_resource(self):
        self._auth()
        resp = self.client.post('/api/admin/resources/', {
            'name': 'New Resource', 'codename': 'new_resource'
        }, format='json')
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        pk = resp.data['id']

        resp = self.client.patch(f'/api/admin/resources/{pk}/', {'name': 'Updated'}, format='json')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data['name'], 'Updated')

        resp = self.client.delete(f'/api/admin/resources/{pk}/')
        self.assertEqual(resp.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Resource.objects.filter(pk=pk).exists())

    def test_role_based_admin(self):
        role = Role.objects.create(name='CustomAdmin', codename='custom_admin')
        admin_res = Resource.objects.create(name='Admin', codename='admin')
        manage = Action.objects.create(name='Manage', codename='manage')
        Permission.objects.create(role=role, resource=admin_res, action=manage)
        UserRole.objects.create(user=self.normal_user, role=role)
        self._auth(self.normal_user)
        resp = self.client.get('/api/admin/resources/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)

    def test_system_role_protected(self):
        self._auth()
        role = Role.objects.create(name='System', codename='system', is_system=True)
        resp = self.client.delete(f'/api/admin/roles/{role.id}/')
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)
        self.assertTrue(Role.objects.filter(pk=role.id).exists())

    def test_duplicate_permission_rejected(self):
        self._auth()
        role = Role.objects.create(name='R', codename='r')
        res = Resource.objects.create(name='Res', codename='res')
        act = Action.objects.create(name='Act', codename='act')
        self.client.post('/api/admin/permissions/', {
            'role': role.id, 'resource': res.id, 'action': act.id
        }, format='json')
        resp = self.client.post('/api/admin/permissions/', {
            'role': role.id, 'resource': res.id, 'action': act.id
        }, format='json')
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

    def test_duplicate_user_role_rejected(self):
        self._auth()
        role = Role.objects.create(name='R', codename='r')
        self.client.post('/api/admin/user-roles/', {
            'user': self.normal_user.id, 'role': role.id
        }, format='json')
        resp = self.client.post('/api/admin/user-roles/', {
            'user': self.normal_user.id, 'role': role.id
        }, format='json')
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

    def test_user_role_sets_assigned_by(self):
        self._auth()
        role = Role.objects.create(name='R', codename='r')
        resp = self.client.post('/api/admin/user-roles/', {
            'user': self.normal_user.id, 'role': role.id
        }, format='json')
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        ur = UserRole.objects.get(user=self.normal_user, role=role)
        self.assertEqual(ur.assigned_by, self.admin_user)

    def test_admin_list_roles(self):
        self._auth()
        resp = self.client.get('/api/admin/roles/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)

    def test_admin_list_actions(self):
        self._auth()
        resp = self.client.get('/api/admin/actions/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)


class PermissionCheckTests(TestCase):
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

    def test_user_can_access_mock_with_permission(self):
        self._auth()
        resp = self.client.get('/api/mock/products/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)

    def test_user_denied_mock_without_permission(self):
        self._auth()
        resp = self.client.get('/api/mock/orders/')
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

    def test_manage_action_grants_read(self):
        role = Role.objects.get(codename='viewer')
        order = Resource.objects.create(name='Order', codename='order')
        manage = Action.objects.create(name='Manage', codename='manage')
        Permission.objects.create(role=role, resource=order, action=manage)
        self._auth()
        resp = self.client.get('/api/mock/orders/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
