from django.urls import path

from mock_business import views

urlpatterns = [
    path('products/', views.product_list, name='product-list'),
    path('orders/', views.order_list, name='order-list'),
    path('documents/', views.document_list, name='document-list'),
    path('reports/', views.report_list, name='report-list'),
]
