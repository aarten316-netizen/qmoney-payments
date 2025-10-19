"""
Compatibility utilities for different Python versions
"""
import sys
from contextlib import contextmanager

# Python version check
PY37 = sys.version_info >= (3, 7)
PY38 = sys.version_info >= (3, 8)
PY39 = sys.version_info >= (3, 9)
PY310 = sys.version_info >= (3, 10)

# cached_property compatibility
if PY38:
    from functools import cached_property
else:
    class cached_property:
        """
        Simplified cached_property for Python < 3.8
        """
        def __init__(self, func):
            self.func = func
            self.attrname = None
            self.__doc__ = func.__doc__
        
        def __set_name__(self, owner, name):
            if self.attrname is None:
                self.attrname = name
            elif name != self.attrname:
                raise TypeError(
                    "Cannot assign the same cached_property to two different names "
                    f"({self.attrname!r} and {name!r})"
                )
        
        def __get__(self, instance, owner=None):
            if instance is None:
                return self
            if self.attrname is None:
                raise TypeError(
                    "Cannot use cached_property instance without calling __set_name__ on it."
                )
            try:
                cache = instance.__dict__
            except AttributeError:
                msg = (
                    f"No '__dict__' attribute on {type(instance).__name__!r} "
                    f"instance to cache {self.attrname!r} property."
                )
                raise TypeError(msg) from None
            val = self.func(instance)
            cache[self.attrname] = val
            return val


# nullcontext compatibility
if PY37:
    from contextlib import nullcontext
else:
    @contextmanager
    def nullcontext(enter_result=None):
        yield enter_result


def get_async_library():
    """
    Detect which async library is being used
    """
    try:
        import asyncio
        return 'asyncio'
    except ImportError:
        return 'none'


# Type annotation compatibility
if PY39:
    from collections.abc import Sequence
else:
    from typing import Sequence