from rest_framework import permissions


class HasPermission(permissions.BasePermission):
    """Check that the authenticated user has a specific {resource}:{action} permission."""

    def __init__(self, required_permission):
        self.required_permission = required_permission

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        resource_name, action_name = self.required_permission.split(':')
        return request.user.user_roles.filter(
            role__permissions__resource__name=resource_name,
            role__permissions__action__name=action_name,
        ).exists()
