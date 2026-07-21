from django.contrib import admin

from access_control.models import Resource, Action, Role, Permission, UserRole


@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    """Admin configuration for Resource model."""
    list_display = ('name', 'description', 'created_at')
    search_fields = ('name',)


@admin.register(Action)
class ActionAdmin(admin.ModelAdmin):
    """Admin configuration for Action model."""
    list_display = ('name', 'description', 'created_at')
    search_fields = ('name',)


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    """Admin configuration for Role model."""
    list_display = ('name', 'description', 'created_at')
    search_fields = ('name',)


@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    """Admin configuration for Permission model."""
    list_display = ('role', 'resource', 'action', 'created_at')
    list_filter = ('role', 'resource', 'action')


@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
    """Admin configuration for UserRole assignments."""
    list_display = ('user', 'role', 'resource', 'granted_at')
    list_filter = ('role',)
