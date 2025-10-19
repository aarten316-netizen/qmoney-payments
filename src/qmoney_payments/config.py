import os
from typing import Optional, List, Dict, Any
from .constants import Environment


class QMoneyConfig:
    """
    Configuration for QMoney client
    
    Args:
        api_key: QMoney API key
        environment: API environment (production, sandbox, development)
        base_url: Custom base URL (overrides environment)
        timeout: Request timeout in seconds
        max_retries: Maximum number of retries for failed requests
        retry_backoff: Backoff factor for retries
        user_agent: Custom user agent
        plugins: List of plugin instances
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        environment: Environment = Environment.PRODUCTION,
        base_url: Optional[str] = None,
        timeout: int = 30,
        max_retries: int = 3,
        retry_backoff: float = 0.5,
        user_agent: Optional[str] = None,
        plugins: Optional[List] = None,
    ):
        self.api_key = api_key or os.getenv('QMONEY_API_KEY')
        self.environment = Environment(environment)
        self.timeout = int(os.getenv('QMONEY_TIMEOUT', timeout))
        self.max_retries = int(os.getenv('QMONEY_MAX_RETRIES', max_retries))
        self.retry_backoff = float(os.getenv('QMONEY_RETRY_BACKOFF', retry_backoff))
        self.user_agent = user_agent or os.getenv('QMONEY_USER_AGENT')
        self.plugins = plugins or []
        
        # Set base URL
        if base_url:
            self.base_url = base_url
        else:
            self.base_url = self._get_base_url()
    
    def _get_base_url(self) -> str:
        """Get base URL based on environment"""
        base_urls = {
            Environment.PRODUCTION: "https://api.qmoney.com/v1",
            Environment.SANDBOX: "https://api-sandbox.qmoney.com/v1",
            Environment.DEVELOPMENT: "http://localhost:8000/v1",
        }
        return base_urls.get(self.environment, base_urls[Environment.PRODUCTION])
    
    def validate(self) -> None:
        """Validate configuration"""
        if not self.api_key:
            raise ValueError("API key is required")
        
        if not self.api_key.startswith(('sk_live_', 'sk_test_', 'sk_dev_')):
            raise ValueError("Invalid API key format")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert config to dictionary"""
        return {
            'environment': self.environment.value,
            'timeout': self.timeout,
            'max_retries': self.max_retries,
            'retry_backoff': self.retry_backoff,
            'user_agent': self.user_agent,
            'base_url': self.base_url,
        }
    
    @classmethod
    def from_env(cls) -> 'QMoneyConfig':
        """Create config from environment variables"""
        environment = os.getenv('QMONEY_ENVIRONMENT', 'production')
        return cls(environment=Environment(environment))