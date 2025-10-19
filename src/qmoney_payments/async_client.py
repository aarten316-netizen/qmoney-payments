import aiohttp
import asyncio
import json
import logging
from typing import Dict, Any, Optional, List
from .config import QMoneyConfig
from .api.async_api.async_payments import AsyncPaymentAPI
from .api.async_api.async_invoices import AsyncInvoiceAPI
from .api.async_api.async_refunds import AsyncRefundAPI
from .api.async_api.async_webhooks import AsyncWebhookAPI
from .api.async_api.async_customers import AsyncCustomerAPI
from .exceptions import (
    QMoneyAuthError, 
    QMoneyAPIError, 
    QMoneyConnectionError,
    QMoneyRateLimitError,
    QMoneyNotFoundError,
    QMoneyValidationError,
)
from .utils.retry import async_retry
from .utils.helpers import remove_none_values
from .version import __version__

logger = logging.getLogger(__name__)


class AsyncQMoneyClient:
    """
    Async QMoney API client
    
    Args:
        api_key: QMoney API key
        config: Configuration object
        base_url: Custom base URL
        timeout: Request timeout in seconds
        max_retries: Maximum retry attempts
        environment: API environment
    
    Example:
        >>> async with AsyncQMoneyClient(api_key="sk_test_...") as client:
        >>>     payment = await client.payments.create(amount=1000, currency="RUB", order_id="order_123")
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
        self.session: Optional[aiohttp.ClientSession] = None
        
        # Initialize async API modules
        self.payments = AsyncPaymentAPI(self)
        self.invoices = AsyncInvoiceAPI(self)
        self.refunds = AsyncRefundAPI(self)
        self.webhooks = AsyncWebhookAPI(self)
        self.customers = AsyncCustomerAPI(self)
        
        logger.debug("AsyncQMoneyClient initialized")
    
    async def __aenter__(self):
        """Async context manager entry"""
        await self._ensure_session()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.close()
    
    async def _ensure_session(self):
        """Ensure session is created"""
        if self.session is None or self.session.closed:
            self.session = aiohttp.ClientSession(
                headers={
                    'Authorization': f'Bearer {self.config.api_key}',
                    'Content-Type': 'application/json',
                    'User-Agent': f'QMoney-Payments-Python/{__version__}',
                    'X-QMoney-Client': f'qmoney-payments-python/{__version__}',
                },
                timeout=aiohttp.ClientTimeout(total=self.config.timeout)
            )
    
    @async_retry(max_retries=3)
    async def _request(
        self, 
        method: str, 
        endpoint: str, 
        params: Optional[Dict] = None,
        data: Optional[Dict] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Make async API request
        
        Args:
            method: HTTP method
            endpoint: API endpoint
            params: Query parameters
            data: Request body
            **kwargs: Additional request parameters
            
        Returns:
            API response as dictionary
        """
        await self._ensure_session()
        
        url = f"{self.config.base_url}/{endpoint.lstrip('/')}"
        
        # Prepare request data
        request_data = None
        if data is not None:
            request_data = json.dumps(remove_none_values(data))
        
        logger.debug(f"Making async {method} request to {url}")
        
        try:
            async with self.session.request(
                method=method,
                url=url,
                params=params,
                data=request_data,
                **kwargs
            ) as response:
                
                # Handle response
                return await self._handle_response(response)
                
        except aiohttp.ClientError as e:
            logger.error(f"Client error: {e}")
            raise QMoneyConnectionError(f"Client error: {e}") from e
        except asyncio.TimeoutError as e:
            logger.error(f"Request timeout: {e}")
            raise QMoneyConnectionError(f"Request timeout: {e}") from e
        except Exception as e:
            logger.error(f"Request failed: {e}")
            raise QMoneyConnectionError(f"Request failed: {e}") from e
    
    async def _handle_response(self, response: aiohttp.ClientResponse) -> Dict[str, Any]:
        """Handle async API response"""
        if response.status >= 400:
            await self._handle_http_error(response)
        
        # For 204 No Content responses
        if response.status == 204:
            return {}
        
        content_type = response.headers.get('content-type', '')
        if 'application/json' not in content_type:
            raise QMoneyAPIError(f"Unexpected content type: {content_type}")
        
        return await response.json()
    
    async def _handle_http_error(self, response: aiohttp.ClientResponse):
        """Handle async HTTP errors"""
        try:
            error_data = await response.json()
            message = error_data.get('error', {}).get('message', f"HTTP {response.status}")
            code = error_data.get('error', {}).get('code', 'unknown')
            details = error_data.get('error', {}).get('details', {})
        except (ValueError, KeyError, AttributeError):
            message = f"HTTP {response.status}"
            code = 'unknown'
            details = {}
        
        logger.error(f"HTTP error {response.status}: {message}")
        
        if response.status == 401:
            raise QMoneyAuthError(message, details)
        elif response.status == 403:
            raise QMoneyAuthError(f"Permission denied: {message}", details)
        elif response.status == 404:
            raise QMoneyNotFoundError(message, details)
        elif response.status == 429:
            retry_after = response.headers.get('Retry-After')
            raise QMoneyRateLimitError(message, retry_after, details)
        elif response.status == 422:
            raise QMoneyValidationError(message, details)
        elif 500 <= response.status < 600:
            raise QMoneyAPIError(f"Server error: {message}", code, response.status, details)
        else:
            raise QMoneyAPIError(f"API error {response.status}: {message}", code, response.status, details)
    
    async def close(self):
        """Close the async client session"""
        if self.session and not self.session.closed:
            await self.session.close()
            logger.debug("AsyncQMoneyClient session closed")
    
    async def get_version(self) -> str:
        """Get client version"""
        return __version__
    
    async def ping(self) -> bool:
        """
        Check API availability
        
        Returns:
            True if API is available
        """
        try:
            await self._request('GET', '/health')
            return True
        except Exception:
            return False
    
    def __del__(self):
        """Destructor to close session"""
        if self.session and not self.session.closed:
            try:
                loop = asyncio.get_event_loop()
                if loop.is_running():
                    loop.create_task(self.close())
                else:
                    loop.run_until_complete(self.close())
            except Exception:
                pass