import requests
import json
import logging
from typing import Dict, Any, Optional, List, Union
from .config import QMoneyConfig
from .api.payments import PaymentAPI
from .api.invoices import InvoiceAPI
from .api.refunds import RefundAPI
from .api.webhooks import WebhookAPI
from .api.customers import CustomerAPI
from .exceptions import (
    QMoneyAuthError, 
    QMoneyAPIError, 
    QMoneyConnectionError,
    QMoneyRateLimitError,
    QMoneyNotFoundError,
    QMoneyValidationError,
)
from .utils.retry import retry
from .utils.helpers import sanitize_dict, remove_none_values
from .version import __version__

logger = logging.getLogger(__name__)


class QMoneyClient:
    """
    QMoney API client
    
    Args:
        api_key: QMoney API key
        config: Configuration object (alternative to individual parameters)
        base_url: Custom base URL
        timeout: Request timeout in seconds
        max_retries: Maximum retry attempts
        environment: API environment
    
    Example:
        >>> from qmoney_payments import QMoneyClient
        >>> client = QMoneyClient(api_key="sk_test_...")
        >>> payment = client.payments.create(amount=1000, currency="RUB", order_id="order_123")
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        config: Optional[QMoneyConfig] = None,
        base_url: Optional[str] = None,
        timeout: int = 30,
        max_retries: int = 3,
        environment: str = "production",
    ):
        if config:
            self.config = config
        else:
            self.config = QMoneyConfig(
                api_key=api_key,
                base_url=base_url,
                timeout=timeout,
                max_retries=max_retries,
                environment=environment,
            )
        
        self.config.validate()
        
        # Initialize session
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'Bearer {self.config.api_key}',
            'Content-Type': 'application/json',
            'User-Agent': f'QMoney-Payments-Python/{__version__}',
            'X-QMoney-Client': f'qmoney-payments-python/{__version__}',
        })
        
        if self.config.user_agent:
            self.session.headers['User-Agent'] = self.config.user_agent
        
        # Initialize API modules
        self.payments = PaymentAPI(self)
        self.invoices = InvoiceAPI(self)
        self.refunds = RefundAPI(self)
        self.webhooks = WebhookAPI(self)
        self.customers = CustomerAPI(self)
        
        logger.debug("QMoneyClient initialized")
    
    @retry(max_retries=3)
    def _request(
        self, 
        method: str, 
        endpoint: str, 
        params: Optional[Dict] = None,
        data: Optional[Dict] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Make API request
        
        Args:
            method: HTTP method
            endpoint: API endpoint
            params: Query parameters
            data: Request body
            **kwargs: Additional request parameters
            
        Returns:
            API response as dictionary
            
        Raises:
            QMoneyAuthError: Authentication failed
            QMoneyAPIError: API error
            QMoneyConnectionError: Connection error
        """
        url = f"{self.config.base_url}/{endpoint.lstrip('/')}"
        
        # Set default timeout
        if 'timeout' not in kwargs:
            kwargs['timeout'] = self.config.timeout
        
        # Prepare request data
        request_data = None
        if data is not None:
            request_data = json.dumps(remove_none_values(data))
        
        logger.debug(f"Making {method} request to {url}")
        
        try:
            response = self.session.request(
                method=method,
                url=url,
                params=params,
                data=request_data,
                **kwargs
            )
            
            # Handle response
            return self._handle_response(response)
            
        except requests.exceptions.HTTPError as e:
            self._handle_http_error(e, response)
        except requests.exceptions.ConnectionError as e:
            logger.error(f"Connection error: {e}")
            raise QMoneyConnectionError(f"Connection error: {e}") from e
        except requests.exceptions.Timeout as e:
            logger.error(f"Request timeout: {e}")
            raise QMoneyConnectionError(f"Request timeout: {e}") from e
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed: {e}")
            raise QMoneyConnectionError(f"Request failed: {e}") from e
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON response: {e}")
            raise QMoneyAPIError(f"Invalid JSON response: {e}") from e
    
    def _handle_response(self, response: requests.Response) -> Dict[str, Any]:
        """Handle API response"""
        response.raise_for_status()
        
        # For 204 No Content responses
        if response.status_code == 204:
            return {}
        
        content_type = response.headers.get('content-type', '')
        if 'application/json' not in content_type:
            raise QMoneyAPIError(f"Unexpected content type: {content_type}")
        
        return response.json()
    
    def _handle_http_error(self, error: requests.exceptions.HTTPError, response: requests.Response):
        """Handle HTTP errors"""
        try:
            error_data = response.json()
            message = error_data.get('error', {}).get('message', str(error))
            code = error_data.get('error', {}).get('code', 'unknown')
            details = error_data.get('error', {}).get('details', {})
        except (ValueError, KeyError, AttributeError):
            message = str(error)
            code = 'unknown'
            details = {}
        
        logger.error(f"HTTP error {response.status_code}: {message}")
        
        if response.status_code == 401:
            raise QMoneyAuthError(message, details)
        elif response.status_code == 403:
            raise QMoneyAuthError(f"Permission denied: {message}", details)
        elif response.status_code == 404:
            raise QMoneyNotFoundError(message, details)
        elif response.status_code == 429:
            retry_after = response.headers.get('Retry-After')
            raise QMoneyRateLimitError(message, retry_after, details)
        elif response.status_code == 422:
            raise QMoneyValidationError(message, details)
        elif 500 <= response.status_code < 600:
            raise QMoneyAPIError(f"Server error: {message}", code, response.status_code, details)
        else:
            raise QMoneyAPIError(f"API error {response.status_code}: {message}", code, response.status_code, details)
    
    def close(self):
        """Close the client session"""
        if hasattr(self, 'session'):
            self.session.close()
            logger.debug("QMoneyClient session closed")
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
    
    def __del__(self):
        self.close()
    
    def get_version(self) -> str:
        """Get client version"""
        return __version__
    
    def ping(self) -> bool:
        """
        Check API availability
        
        Returns:
            True if API is available
        """
        try:
            self._request('GET', '/health')
            return True
        except Exception:
            return False