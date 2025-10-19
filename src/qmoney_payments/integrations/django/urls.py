"""
URL configuration for QMoney Payments Django integration
"""

from django.urls import path
from . import views
from .webhooks import django_webhook_view

app_name = 'qmoney_payments'

urlpatterns = [
    # Payment endpoints
    path('payments/create/', views.create_payment_view, name='create_payment'),
    path('payments/<str:payment_id>/status/', views.payment_status_view, name='payment_status'),
    
    # Invoice endpoints
    path('invoices/create/', views.create_invoice_view, name='create_invoice'),
    
    # Webhook endpoint
    path('webhooks/qmoney/', django_webhook_view, name='webhook'),
]