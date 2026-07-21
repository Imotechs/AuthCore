from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from users.models import User


class RegisterSerializer(serializers.ModelSerializer):
    """Validate and create a new user account with password confirmation."""

    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ('email', 'password', 'password_confirm', 'first_name', 'last_name', 'patronymic')

    def validate_password(self, value):
        validate_password(value)
        return value

    def validate(self, data):
        if data.get('password') != data.get('password_confirm'):
            raise serializers.ValidationError({'password_confirm': 'Passwords do not match.'})
        return data

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class LoginSerializer(serializers.Serializer):
    """Authenticate a user by email and password, returning the user object."""

    email = serializers.EmailField()
    password = serializers.CharField()

    def validate(self, data):
        email = data.get('email')
        password = data.get('password')

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError('Invalid email or password.', code='authentication_failed')

        if not user.check_password(password):
            raise serializers.ValidationError('Invalid email or password.', code='authentication_failed')

        if not user.is_active:
            raise serializers.ValidationError('Account is disabled.', code='account_disabled')

        data['user'] = user
        return data


class ProfileSerializer(serializers.ModelSerializer):
    """Read and update user profile fields (name, patronymic)."""

    class Meta:
        model = User
        fields = ('id', 'email', 'first_name', 'last_name', 'patronymic', 'created_at', 'updated_at')
        read_only_fields = ('id', 'email', 'created_at', 'updated_at')
