import logging
import time
from typing import Dict, Any
from .base import QMoneyPlugin


class LoggingPlugin(QMoneyPlugin):
    """Plugin for request/response logging"""
    
    def __init__(self, logger_name: str = "qmoney_payments.plugins.logging"):
        self.logger = logging.getLogger(logger_name)
        self._request_times = {}
    
    def before_request(self, method: str, endpoint: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Log request details"""
        request_id = id(data)
        self._request_times[request_id] = time.time()
        
        self.logger.debug(
            f"→ {method} {endpoint}",
            extra={
                'method': method,
                'endpoint': endpoint,
                'data': self._sanitize_data(data),
                'request_id': request_id
            }
        )
        
        return data
    
    def after_response(self, method: str, endpoint: str, response: Dict[str, Any]) -> Dict[str, Any]:
        """Log response details"""
        request_id = id(response)  # Use response ID to match request
        start_time = self._request_times.pop(request_id, None)
        
        duration = None
        if start_time:
            duration = time.time() - start_time
        
        self.logger.debug(
            f"← {method} {endpoint}",
            extra={
                'method': method,
                'endpoint': endpoint,
                'response': self._sanitize_data(response),
                'duration': duration,
                'request_id': request_id
            }
        )
        
        return response
    
    def on_error(self, method: str, endpoint: str, error: Exception) -> None:
        """Log error details"""
        self.logger.error(
            f"✗ {method} {endpoint} - {error}",
            extra={
                'method': method,
                'endpoint': endpoint,
                'error': str(error),
                'error_type': type(error).__name__
            },
            exc_info=True
        )
    
    def _sanitize_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Sanitize sensitive data for logging"""
        if not isinstance(data, dict):
            return data
        
        sanitized = data.copy()
        
        # Remove sensitive fields
        sensitive_fields = {'card_number', 'cvv', 'password', 'secret', 'api_key'}
        for field in sensitive_fields:
            if field in sanitized:
                sanitized[field] = '***'
        
        return sanitized