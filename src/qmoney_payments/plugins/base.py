from abc import ABC, abstractmethod
from typing import Dict, Any, Optional


class QMoneyPlugin(ABC):
    """Base class for QMoney plugins"""
    
    @abstractmethod
    def before_request(self, method: str, endpoint: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Called before making a request
        
        Args:
            method: HTTP method
            endpoint: API endpoint
            data: Request data
            
        Returns:
            Modified request data
        """
        pass
    
    @abstractmethod
    def after_response(self, method: str, endpoint: str, response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Called after receiving a response
        
        Args:
            method: HTTP method
            endpoint: API endpoint
            response: Response data
            
        Returns:
            Modified response data
        """
        pass
    
    def on_error(self, method: str, endpoint: str, error: Exception) -> None:
        """
        Called when an error occurs
        
        Args:
            method: HTTP method
            endpoint: API endpoint
            error: Exception that occurred
        """
        pass