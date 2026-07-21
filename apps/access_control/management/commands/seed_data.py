from django.core.management.base import BaseCommand
from django.utils import timezone

from access_control.models import Resource, Action, Role, Permission, UserRole
from users.models import User


class Command(BaseCommand):
    help = 'Seed the database with initial test data'

    def handle(self, *args, **options):
        self._create_resources()
        self._create_actions()
        self._create_roles()
        self._create_permissions()
        self._create_users()
        self._assign_roles()
        self.stdout.write(self.style.SUCCESS('Seed data created successfully.'))

    def _create_resources(self):
        resources = [
            ('Product', 'product', 'Business product catalog'),
            ('Order', 'order', 'Customer orders'),
            ('Document', 'document', 'System documents and files'),
            ('Report', 'report', 'Generated reports'),
            ('Admin', 'admin', 'Admin panel management'),
        ]
        for name, codename, desc in resources:
            Resource.objects.get_or_create(
                codename=codename,
                defaults={'name': name, 'description': desc}
            )
        self.stdout.write('  Resources created.')

    def _create_actions(self):
        actions = [
            ('Create', 'create', 'Create new records'),
            ('Read', 'read', 'View records'),
            ('Update', 'update', 'Modify existing records'),
            ('Delete', 'delete', 'Remove records'),
            ('Manage', 'manage', 'Full administrative control'),
        ]
        for name, codename, desc in actions:
            Action.objects.get_or_create(
                codename=codename,
                defaults={'name': name, 'description': desc}
            )
        self.stdout.write('  Actions created.')

    def _create_roles(self):
        roles = [
            ('Administrator', 'admin', 'Full access to all resources', True),
            ('Manager', 'manager', 'Can manage most resources', False),
            ('Editor', 'editor', 'Can create and edit resources', False),
            ('Viewer', 'viewer', 'Read-only access', False),
        ]
        for name, codename, desc, system in roles:
            Role.objects.get_or_create(
                codename=codename,
                defaults={'name': name, 'description': desc, 'is_system': system}
            )
        self.stdout.write('  Roles created.')

    def _create_permissions(self):
        resource_map = {r.codename: r for r in Resource.objects.all()}
        action_map = {a.codename: a for a in Action.objects.all()}
        role_map = {r.codename: r for r in Role.objects.all()}

        permissions_data = {
            'admin': [
                ('admin', 'manage'),
                ('product', 'manage'), ('order', 'manage'),
                ('document', 'manage'), ('report', 'manage'),
            ],
            'manager': [
                ('product', 'create'), ('product', 'read'), ('product', 'update'), ('product', 'delete'),
                ('order', 'create'), ('order', 'read'), ('order', 'update'), ('order', 'delete'),
                ('document', 'create'), ('document', 'read'), ('document', 'update'),
                ('report', 'create'), ('report', 'read'), ('report', 'update'),
            ],
            'editor': [
                ('product', 'create'), ('product', 'read'), ('product', 'update'),
                ('document', 'create'), ('document', 'read'), ('document', 'update'),
                ('order', 'read'),
                ('report', 'read'),
            ],
            'viewer': [
                ('product', 'read'),
                ('order', 'read'),
                ('document', 'read'),
                ('report', 'read'),
            ],
        }

        for role_codename, perms in permissions_data.items():
            role = role_map[role_codename]
            for resource_codename, action_codename in perms:
                Permission.objects.get_or_create(
                    role=role,
                    resource=resource_map[resource_codename],
                    action=action_map[action_codename],
                )
        self.stdout.write('  Permissions created.')

    def _create_users(self):
        users_data = [
            ('admin@test.com', 'Admin123!', 'Admin', 'User', '', True, True),
            ('manager@test.com', 'Manager123!', 'Manager', 'User', '', True, False),
            ('editor@test.com', 'Editor123!', 'Editor', 'User', '', True, False),
            ('viewer@test.com', 'Viewer123!', 'Viewer', 'User', '', True, False),
            ('inactive@test.com', 'Inactive123!', 'Inactive', 'User', '', False, False),
        ]
        for email, pw, first, last, patr, active, staff in users_data:
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    'first_name': first,
                    'last_name': last,
                    'patronymic': patr or None,
                    'is_active': active,
                    'is_staff': staff,
                }
            )
            if created:
                user.set_password(pw)
                user.save()
        self.stdout.write('  Users created.')

    def _assign_roles(self):
        admin_role = Role.objects.get(codename='admin')
        manager_role = Role.objects.get(codename='manager')
        editor_role = Role.objects.get(codename='editor')
        viewer_role = Role.objects.get(codename='viewer')

        assignments = [
            ('admin@test.com', admin_role),
            ('manager@test.com', manager_role),
            ('editor@test.com', editor_role),
            ('viewer@test.com', viewer_role),
            ('inactive@test.com', viewer_role),
        ]
        for email, role in assignments:
            user = User.objects.get(email=email)
            UserRole.objects.get_or_create(user=user, role=role)
        self.stdout.write('  User-role assignments created.')
