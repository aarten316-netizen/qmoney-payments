"""
URL configuration for Django example project
"""

from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # QMoney Payments URLs
    path('api/qmoney/', include('qmoney_payments.integrations.django.urls')),
    
    # Your app URLs
    path('api/payments/', include('payments.urls')),
    path('api/orders/', include('orders.urls')),
    
    # Frontend
    path('', TemplateView.as_view(template_name='index.html'), name='home'),
]