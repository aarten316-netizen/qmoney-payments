from typing import Dict, Any, Optional
from abc import ABC


class AsyncBaseAPI(ABC):
    """Base class for all async API modules"""
    
    def __init__(self, client):
        self.client = client
    
    async def _get(self, endpoint: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        """Async GET request"""
        return await self.client._request('GET', endpoint, params=params)
    
    async def _post(self, endpoint: str, data: Optional[Dict] = None) -> Dict[str, Any]:
        """Async POST request"""
        return await self.client._request('POST', endpoint, data=data)
    
    async def _put(self, endpoint: str, data: Optional[Dict] = None) -> Dict[str, Any]:
        """Async PUT request"""
        return await self.client._request('PUT', endpoint, data=data)
    
    async def _patch(self, endpoint: str, data: Optional[Dict] = None) -> Dict[str, Any]:
        """Async PATCH request"""
        return await self.client._request('PATCH', endpoint, data=data)
    
    async def _delete(self, endpoint: str) -> Dict[str, Any]:
        """Async DELETE request"""
        return await self.client._request('DELETE', endpoint)