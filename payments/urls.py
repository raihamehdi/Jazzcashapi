# payments/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('checkout/', views.initiate_payment, name='initiate_payment'),
    path('callback/', views.payment_callback, name='payment_callback'),
    path('mock-gateway/', views.mock_jazzcash_gateway, name='mock_gateway'),
]