from django.conf import settings
from typing import Optional
from ...client import QMoneyClient
from ...config import QMoneyConfig, Environment


class DjangoQMoneyClient(QMoneyClient):
    """
    QMoney client with Django integration
    
    Automatically uses settings from Django settings
    """
    
    def __init__(self, api_key: Optional[str] = None, **kwargs):
        # Get settings from Django
        api_key = api_key or getattr(settings, 'QMONEY_API_KEY', None)
        environment = getattr(settings, 'QMONEY_ENVIRONMENT', 'production')
        base_url = getattr(settings, 'QMONEY_BASE_URL', None)
        timeout = getattr(settings, 'QMONEY_TIMEOUT', 30)
        
        config = QMoneyConfig(
            api_key=api_key,
            environment=Environment(environment),
            base_url=base_url,
            timeout=timeout,
        )
        
        super().__init__(config=config, **kwargs)


def get_qmoney_client() -> DjangoQMoneyClient:
    """
    Get configured QMoney client for Django
    
    Returns:
        Configured DjangoQMoneyClient instance
    """
    return DjangoQMoneyClient()