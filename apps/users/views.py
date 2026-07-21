from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.exceptions import AuthenticationFailed, PermissionDenied
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken, BlacklistedToken

from users.serializers import RegisterSerializer, LoginSerializer, ProfileSerializer


@api_view(['POST'])
@permission_classes([AllowAny])
def register_view(request):
    """Create a new user account and return the profile."""
    serializer = RegisterSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = serializer.save()
    return Response(ProfileSerializer(user).data, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    """Authenticate user and return JWT access + refresh tokens."""
    serializer = LoginSerializer(data=request.data)
    try:
        serializer.is_valid(raise_exception=True)
    except Exception as e:
        errors = getattr(e, 'detail', {})
        if isinstance(errors, dict):
            for msgs in errors.values():
                if hasattr(msgs, '__iter__'):
                    for msg in msgs:
                        if getattr(msg, 'code', None) == 'account_disabled':
                            raise PermissionDenied('Account is disabled.')
        raise AuthenticationFailed('Invalid email or password.')

    user = serializer.validated_data['user']
    refresh = RefreshToken.for_user(user)
    return Response({
        'access': str(refresh.access_token),
        'refresh': str(refresh),
        'user': ProfileSerializer(user).data,
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_view(request):
    """Blacklist the provided refresh token so it can no longer be used."""
    refresh_token = request.data.get('refresh')
    if not refresh_token:
        return Response({'detail': 'Refresh token is required.'}, status=status.HTTP_400_BAD_REQUEST)
    try:
        token = RefreshToken(refresh_token)
        token.blacklist()
    except Exception:
        return Response({'detail': 'Invalid or expired refresh token.'}, status=status.HTTP_400_BAD_REQUEST)
    return Response({'detail': 'Logged out successfully.'})


@api_view(['GET', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def profile_view(request):
    """Get, update, or soft-delete the current user's profile."""
    user = request.user

    if request.method == 'GET':
        return Response(ProfileSerializer(user).data)

    if request.method == 'PATCH':
        serializer = ProfileSerializer(user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    user.is_active = False
    user.deleted_at = timezone.now()
    user.save(update_fields=['is_active', 'deleted_at'])
    for token in OutstandingToken.objects.filter(user=user):
        BlacklistedToken.objects.get_or_create(token=token)
    return Response({'detail': 'Account deleted.'})
