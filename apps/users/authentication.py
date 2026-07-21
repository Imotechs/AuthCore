from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.exceptions import AuthenticationFailed


class ActiveUserAuthentication(JWTAuthentication):
    """Extend JWT auth to reject requests from soft-deleted (inactive) users."""

    def get_user(self, validated_token):
        user = super().get_user(validated_token)
        if not user.is_active:
            raise AuthenticationFailed('Account is disabled.', code='user_disabled')
        return user
