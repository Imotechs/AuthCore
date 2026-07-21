from rest_framework import serializers

from access_control.models import Resource, Action, Role, Permission, UserRole


class ResourceSerializer(serializers.ModelSerializer):
    """Serialize Resource instances for CRUD operations."""

    class Meta:
        model = Resource
        fields = '__all__'


class ActionSerializer(serializers.ModelSerializer):
    """Serialize Action instances for CRUD operations."""

    class Meta:
        model = Action
        fields = '__all__'


class RoleSerializer(serializers.ModelSerializer):
    """Serialize Role instances for CRUD operations."""

    class Meta:
        model = Role
        fields = '__all__'


class PermissionSerializer(serializers.ModelSerializer):
    """Serialize Permission instances; prevent duplicate (role, resource, action) combos."""

    class Meta:
        model = Permission
        fields = '__all__'

    def validate(self, data):
        if Permission.objects.filter(
            role=data['role'],
            resource=data['resource'],
            action=data['action'],
        ).exists():
            raise serializers.ValidationError('This permission already exists.')
        return data


class UserRoleSerializer(serializers.ModelSerializer):
    """Serialize UserRole assignments; prevent duplicate (user, role, resource) combos."""

    class Meta:
        model = UserRole
        fields = '__all__'

    def validate(self, data):
        filter_kwargs = {
            'user': data['user'],
            'role': data['role'],
            'resource': data.get('resource'),
        }
        if UserRole.objects.filter(**filter_kwargs).exists():
            raise serializers.ValidationError('This user-role assignment already exists.')
        return data
