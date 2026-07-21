from rest_framework import permissions, viewsets

from access_control.models import Resource, Action, Role, Permission, UserRole
from access_control.serializers import (
    ResourceSerializer,
    ActionSerializer,
    RoleSerializer,
    PermissionSerializer,
    UserRoleSerializer,
)


class IsSystemAdmin(permissions.BasePermission):
    """Allow access only to superusers (system administrators)."""

    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.is_superuser


class ResourceViewSet(viewsets.ModelViewSet):
    """CRUD endpoints for managing protected resources."""
    queryset = Resource.objects.all()
    serializer_class = ResourceSerializer
    permission_classes = [IsSystemAdmin]


class ActionViewSet(viewsets.ModelViewSet):
    """CRUD endpoints for managing actions that can be performed on resources."""
    queryset = Action.objects.all()
    serializer_class = ActionSerializer
    permission_classes = [IsSystemAdmin]


class RoleViewSet(viewsets.ModelViewSet):
    """CRUD endpoints for managing roles (collections of permissions)."""
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [IsSystemAdmin]

    def perform_destroy(self, instance):
        if instance.permissions.count() > 0:
            instance.permissions.all().delete()
        instance.delete()


class PermissionViewSet(viewsets.ModelViewSet):
    """CRUD endpoints for managing role-resource-action permissions."""
    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer
    permission_classes = [IsSystemAdmin]


class UserRoleViewSet(viewsets.ModelViewSet):
    """CRUD endpoints for assigning roles to users."""
    queryset = UserRole.objects.all()
    serializer_class = UserRoleSerializer
    permission_classes = [IsSystemAdmin]

    def perform_create(self, serializer):
        serializer.save()
