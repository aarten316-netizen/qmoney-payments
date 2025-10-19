from typing import Dict, Any, Optional, List
from abc import ABC


class BaseAPI(ABC):
    """Base class for all API modules"""
    
    def __init__(self, client):
        self.client = client
    
    def _get(self, endpoint: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        """GET request"""
        return self.client._request('GET', endpoint, params=params)
    
    def _post(self, endpoint: str, data: Optional[Dict] = None) -> Dict[str, Any]:
        """POST request"""
        return self.client._request('POST', endpoint, data=data)
    
    def _put(self, endpoint: str, data: Optional[Dict] = None) -> Dict[str, Any]:
        """PUT request"""
        return self.client._request('PUT', endpoint, data=data)
    
    def _patch(self, endpoint: str, data: Optional[Dict] = None) -> Dict[str, Any]:
        """PATCH request"""
        return self.client._request('PATCH', endpoint, data=data)
    
    def _delete(self, endpoint: str) -> Dict[str, Any]:
        """DELETE request"""
        return self.client._request('DELETE', endpoint)