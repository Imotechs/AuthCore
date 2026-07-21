from django.urls import path, include
from rest_framework.routers import DefaultRouter

from access_control import views

router = DefaultRouter()
router.register(r'resources', views.ResourceViewSet)
router.register(r'actions', views.ActionViewSet)
router.register(r'roles', views.RoleViewSet)
router.register(r'permissions', views.PermissionViewSet)
router.register(r'user-roles', views.UserRoleViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
