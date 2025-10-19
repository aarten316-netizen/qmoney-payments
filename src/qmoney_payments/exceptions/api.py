from .base import QMoneyError


class QMoneyAPIError(QMoneyError):
    """QMoney API error"""
    
    def __init__(self, message: str, code: str = None, status_code: int = None, details: dict = None):
        super().__init__(message, code, details)
        self.status_code = status_code


class QMoneyAuthError(QMoneyAPIError):
    """Authentication error"""
    
    def __init__(self, message: str = "Authentication failed", details: dict = None):
        super().__init__(message, "auth_error", 401, details)


class QMoneyConnectionError(QMoneyAPIError):
    """Connection error"""
    
    def __init__(self, message: str = "Connection error", details: dict = None):
        super().__init__(message, "connection_error", None, details)


class QMoneyRateLimitError(QMoneyAPIError):
    """Rate limit exceeded error"""
    
    def __init__(self, message: str = "Rate limit exceeded", retry_after: int = None, details: dict = None):
        super().__init__(message, "rate_limit_error", 429, details)
        self.retry_after = retry_after


class QMoneyNotFoundError(QMoneyAPIError):
    """Resource not found error"""
    
    def __init__(self, message: str = "Resource not found", details: dict = None):
        super().__init__(message, "not_found", 404, details)


class QMoneyValidationError(QMoneyAPIError):
    """Validation error"""
    
    def __init__(self, message: str = "Validation error", details: dict = None):
        super().__init__(message, "validation_error", 400, details)