import time
import asyncio
from functools import wraps
from typing import Callable, Any, Optional, Union
from ..exceptions import QMoneyConnectionError, QMoneyRateLimitError


def retry(
    max_retries: int = 3,
    backoff_factor: float = 0.5,
    exceptions: tuple = (QMoneyConnectionError, QMoneyRateLimitError),
    retry_on_codes: tuple = (429, 500, 502, 503, 504)
):
    """
    Retry decorator for synchronous functions
    
    Args:
        max_retries: Maximum number of retries
        backoff_factor: Backoff factor for exponential delay
        exceptions: Exceptions to catch and retry
        retry_on_codes: HTTP status codes to retry on
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            last_exception = None
            
            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    
                    if attempt == max_retries:
                        break
                    
                    sleep_time = backoff_factor * (2 ** attempt)
                    time.sleep(sleep_time)
                except Exception as e:
                    # Check if it's an API error with retryable status code
                    if (hasattr(e, 'status_code') and 
                        e.status_code in retry_on_codes and 
                        attempt < max_retries):
                        sleep_time = backoff_factor * (2 ** attempt)
                        time.sleep(sleep_time)
                        last_exception = e
                        continue
                    else:
                        raise e
            
            if last_exception:
                raise last_exception
            
            return func(*args, **kwargs)
        
        return wrapper
    return decorator


def async_retry(
    max_retries: int = 3,
    backoff_factor: float = 0.5,
    exceptions: tuple = (QMoneyConnectionError, QMoneyRateLimitError),
    retry_on_codes: tuple = (429, 500, 502, 503, 504)
):
    """
    Retry decorator for asynchronous functions
    
    Args:
        max_retries: Maximum number of retries
        backoff_factor: Backoff factor for exponential delay
        exceptions: Exceptions to catch and retry
        retry_on_codes: HTTP status codes to retry on
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs) -> Any:
            last_exception = None
            
            for attempt in range(max_retries + 1):
                try:
                    return await func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    
                    if attempt == max_retries:
                        break
                    
                    sleep_time = backoff_factor * (2 ** attempt)
                    await asyncio.sleep(sleep_time)
                except Exception as e:
                    # Check if it's an API error with retryable status code
                    if (hasattr(e, 'status_code') and 
                        e.status_code in retry_on_codes and 
                        attempt < max_retries):
                        sleep_time = backoff_factor * (2 ** attempt)
                        await asyncio.sleep(sleep_time)
                        last_exception = e
                        continue
                    else:
                        raise e
            
            if last_exception:
                raise last_exception
            
            return await func(*args, **kwargs)
        
        return wrapper
    return decorator