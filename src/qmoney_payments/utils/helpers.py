from datetime import datetime
from typing import Any, Dict, Optional, Union
from contextlib import contextmanager
import time
from ..constants import Currency


def format_amount(amount: float, currency: Currency) -> str:
    """
    Format amount with currency symbol
    
    Args:
        amount: Amount
        currency: Currency
        
    Returns:
        Formatted string
    """
    symbol_map = {
        Currency.RUB: "₽",
        Currency.USD: "$",
        Currency.EUR: "€",
        Currency.BTC: "₿",
        Currency.ETH: "Ξ", 
        Currency.USDT: "USDT"
    }
    
    symbol = symbol_map.get(currency, currency.value)
    
    if currency in [Currency.BTC, Currency.ETH]:
        return f"{amount:.8f} {symbol}"
    else:
        return f"{amount:.2f} {symbol}"


def parse_datetime(value: Any) -> Optional[datetime]:
    """
    Parse datetime from string
    
    Args:
        value: Value to parse
        
    Returns:
        datetime object or None
    """
    if not value:
        return None
    
    if isinstance(value, datetime):
        return value
    
    try:
        # ISO format
        if isinstance(value, str) and 'T' in value:
            # Handle Z timezone
            if value.endswith('Z'):
                value = value[:-1] + '+00:00'
            return datetime.fromisoformat(value)
        # Unix timestamp
        elif isinstance(value, (int, float)):
            return datetime.fromtimestamp(value)
        else:
            return None
    except (ValueError, TypeError):
        return None


def sanitize_dict(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Remove None values from dictionary
    
    Args:
        data: Input dictionary
        
    Returns:
        Sanitized dictionary
    """
    return {k: v for k, v in data.items() if v is not None}


def deep_merge(base: Dict[str, Any], update: Dict[str, Any]) -> Dict[str, Any]:
    """
    Deep merge two dictionaries
    
    Args:
        base: Base dictionary
        update: Update dictionary
        
    Returns:
        Merged dictionary
    """
    result = base.copy()
    
    for key, value in update.items():
        if (key in result and isinstance(result[key], dict) 
            and isinstance(value, dict)):
            result[key] = deep_merge(result[key], value)
        else:
            result[key] = value
    
    return result


def remove_none_values(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Recursively remove None values from dictionary
    
    Args:
        data: Input dictionary
        
    Returns:
        Dictionary with None values removed
    """
    if not isinstance(data, dict):
        return data
    
    result = {}
    for key, value in data.items():
        if value is None:
            continue
        elif isinstance(value, dict):
            result[key] = remove_none_values(value)
        elif isinstance(value, list):
            result[key] = [remove_none_values(item) if isinstance(item, dict) else item 
                          for item in value if item is not None]
        else:
            result[key] = value
    
    return result


@contextmanager
def timer():
    """
    Context manager for timing code execution
    
    Example:
        with timer() as t:
            # some code
        print(f"Execution took {t.elapsed:.2f} seconds")
    """
    start = time.time()
    elapsed = type('Elapsed', (), {})()
    
    try:
        yield elapsed
    finally:
        elapsed.time = time.time() - start
        elapsed.elapsed = elapsed.time


def generate_id(prefix: str = "") -> str:
    """
    Generate a unique ID
    
    Args:
        prefix: ID prefix
        
    Returns:
        Unique ID string
    """
    import uuid
    unique_id = uuid.uuid4().hex
    return f"{prefix}_{unique_id}" if prefix else unique_id