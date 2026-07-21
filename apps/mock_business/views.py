from functools import wraps

from rest_framework.decorators import api_view, permission_classes
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from access_control.permissions import HasPermission
from mock_business.data import PRODUCTS, ORDERS, DOCUMENTS, REPORTS


def require_permission(resource, action):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_superuser:
                perm = HasPermission(resource=resource, action=action)
                if not perm.has_permission(request, view_func):
                    raise PermissionDenied()
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


@api_view(['GET'])
@permission_classes([IsAuthenticated])
@require_permission('product', 'read')
def product_list(request):
    return Response({'count': len(PRODUCTS), 'results': PRODUCTS})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
@require_permission('order', 'read')
def order_list(request):
    return Response({'count': len(ORDERS), 'results': ORDERS})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
@require_permission('document', 'read')
def document_list(request):
    return Response({'count': len(DOCUMENTS), 'results': DOCUMENTS})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
@require_permission('report', 'read')
def report_list(request):
    return Response({'count': len(REPORTS), 'results': REPORTS})
