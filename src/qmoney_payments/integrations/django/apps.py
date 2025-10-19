"""
Django app configuration for QMoney Payments
"""

from django.apps import AppConfig


class QMoneyConfig(AppConfig):
    """Django app configuration for QMoney Payments"""
    
    name = 'qmoney_payments.integrations.django'
    verbose_name = 'QMoney Payments'
    
    def ready(self):
        """App is ready - import signals etc."""
        try:
            from . import signals  # noqa
        except ImportError:
            pass