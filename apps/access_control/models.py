from django.db import models

from users.models import User


class Resource(models.Model):
    """Represents a protected system resource (e.g. product, order, report)."""

    name = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'access_control_resource'
        ordering = ('name',)

    def __str__(self):
        return self.name


class Action(models.Model):
    """Represents an allowable operation on a resource (e.g. read, write, delete)."""

    name = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'access_control_action'
        ordering = ('name',)

    def __str__(self):
        return self.name


class Role(models.Model):
    """A named collection of permissions (e.g. Admin, Manager, Viewer)."""

    name = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'access_control_role'
        ordering = ('name',)

    def __str__(self):
        return self.name


class Permission(models.Model):
    """Grants a given role a specific action on a specific resource."""

    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name='permissions')
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE, related_name='permissions')
    action = models.ForeignKey(Action, on_delete=models.CASCADE, related_name='permissions')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'access_control_permission'
        unique_together = ('role', 'resource', 'action')

    def __str__(self):
        return f'{self.role}:{self.resource}:{self.action}'


class UserRole(models.Model):
    """Assigns a role to a user, optionally scoped to a specific resource instance."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_roles')
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name='user_roles')
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE, null=True, blank=True, related_name='user_roles')
    granted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'access_control_user_role'
        unique_together = ('user', 'role', 'resource')

    def __str__(self):
        scope = f' on {self.resource}' if self.resource else ''
        return f'{self.user} -> {self.role}{scope}'
