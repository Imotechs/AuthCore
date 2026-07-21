from django.contrib import admin
from django.urls import path, include

from config import views

urlpatterns = [
    path('', views.index, name='index'),
    path('admin/', admin.site.urls),
    path('api/auth/', include('users.urls')),
    path('api/admin/', include('access_control.urls')),
    path('api/mock/', include('mock_business.urls')),
]
