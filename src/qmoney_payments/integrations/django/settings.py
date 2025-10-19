"""
Django settings configuration for QMoney Payments
"""

from django.conf import settings


def get_django_config():
    """
    Get QMoney configuration from Django settings
    """
    return {
        'api_key': getattr(settings, 'QMONEY_API_KEY', None),
        'environment': getattr(settings, 'QMONEY_ENVIRONMENT', 'production'),
        'base_url': getattr(settings, 'QMONEY_BASE_URL', None),
        'timeout': getattr(settings, 'QMONEY_TIMEOUT', 30),
        'max_retries': getattr(settings, 'QMONEY_MAX_RETRIES', 3),
        'webhook_secret': getattr(settings, 'QMONEY_WEBHOOK_SECRET', None),
    }


def validate_django_config():
    """
    Validate that required Django settings are present
    """
    config = get_django_config()
    
    if not config['api_key']:
        raise ValueError(
            "QMONEY_API_KEY must be set in Django settings. "
            "Add QMONEY_API_KEY = 'sk_test_...' to your settings.py"
        )
    
    return config