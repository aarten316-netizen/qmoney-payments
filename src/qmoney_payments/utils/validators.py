import re
from typing import Any, Optional
from ..constants import Currency
from ..exceptions import QMoneyValidationError


def validate_amount(amount: Any, min_amount: float = 0.01, max_amount: float = 10**9) -> float:
    """
    Validate amount
    
    Args:
        amount: Amount to validate
        min_amount: Minimum allowed amount
        max_amount: Maximum allowed amount
        
    Returns:
        Validated amount as float
        
    Raises:
        QMoneyValidationError: If amount is invalid
    """
    if not isinstance(amount, (int, float)):
        try:
            amount = float(amount)
        except (ValueError, TypeError):
            raise QMoneyValidationError("Amount must be a number", {"field": "amount"})
    
    if amount < min_amount:
        raise QMoneyValidationError(
            f"Amount must be at least {min_amount}",
            {"field": "amount", "min_amount": min_amount}
        )
    
    if amount > max_amount:
        raise QMoneyValidationError(
            f"Amount must be less than {max_amount}",
            {"field": "amount", "max_amount": max_amount}
        )
    
    return round(float(amount), 2)


def validate_currency(currency: Any) -> Currency:
    """
    Validate currency
    
    Args:
        currency: Currency to validate
        
    Returns:
        Validated currency
        
    Raises:
        QMoneyValidationError: If currency is invalid
    """
    if isinstance(currency, Currency):
        return currency
    
    try:
        return Currency(currency)
    except ValueError:
        valid_currencies = [c.value for c in Currency]
        raise QMoneyValidationError(
            f"Invalid currency. Must be one of: {', '.join(valid_currencies)}",
            {"field": "currency", "valid_currencies": valid_currencies}
        )


def validate_email(email: Optional[str]) -> Optional[str]:
    """
    Validate email
    
    Args:
        email: Email to validate
        
    Returns:
        Validated email or None
        
    Raises:
        QMoneyValidationError: If email is invalid
    """
    if not email:
        return None
    
    email = email.strip()
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        raise QMoneyValidationError("Invalid email format", {"field": "email"})
    
    return email


def validate_order_id(order_id: str) -> str:
    """
    Validate order ID
    
    Args:
        order_id: Order ID to validate
        
    Returns:
        Validated order ID
        
    Raises:
        QMoneyValidationError: If order ID is invalid
    """
    if not order_id or not order_id.strip():
        raise QMoneyValidationError("Order ID cannot be empty", {"field": "order_id"})
    
    order_id = order_id.strip()
    
    if len(order_id) > 255:
        raise QMoneyValidationError("Order ID is too long", {"field": "order_id"})
    
    # Basic sanitization
    if any(char in order_id for char in ['\n', '\r', '\t']):
        raise QMoneyValidationError("Order ID contains invalid characters", {"field": "order_id"})
    
    return order_id


def validate_phone(phone: Optional[str]) -> Optional[str]:
    """
    Validate phone number
    
    Args:
        phone: Phone number to validate
        
    Returns:
        Validated phone number or None
        
    Raises:
        QMoneyValidationError: If phone number is invalid
    """
    if not phone:
        return None
    
    phone = phone.strip()
    
    # Basic international format validation
    if not phone.startswith('+'):
        raise QMoneyValidationError(
            "Phone number must be in international format (start with +)",
            {"field": "phone"}
        )
    
    # Remove non-digit characters except +
    digits = ''.join(c for c in phone if c.isdigit() or c == '+')
    
    if len(digits) < 8:  # Minimum reasonable phone length
        raise QMoneyValidationError("Phone number is too short", {"field": "phone"})
    
    if len(digits) > 15:  # E.164 max length
        raise QMoneyValidationError("Phone number is too long", {"field": "phone"})
    
    return digits