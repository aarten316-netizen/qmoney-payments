from typing import Dict, Any, List, Optional
import hmac
import hashlib
from ..models.webhook import WebhookEvent
from ..utils.security import verify_webhook_signature
from .base import BaseAPI


class WebhookAPI(BaseAPI):
    """API for webhooks operations"""
    
    def verify_signature(
        self, 
        payload: str, 
        signature: str, 
        secret: str
    ) -> bool:
        """
        Verify webhook signature
        
        Args:
            payload: Webhook payload
            signature: Signature from header
            secret: Webhook secret
            
        Returns:
            True if signature is valid
        """
        return verify_webhook_signature(payload, signature, secret)
    
    def parse_event(self, payload: Dict[str, Any]) -> WebhookEvent:
        """
        Parse webhook event
        
        Args:
            payload: Webhook payload
            
        Returns:
            WebhookEvent object
        """
        return WebhookEvent.from_dict(payload)
    
    def list_events(self) -> List[str]:
        """
        Get list of available webhook events
        
        Returns:
            List of event types
        """
        response = self._get('/webhooks/events')
        return response.get('events', [])
    
    def create_endpoint(
        self,
        url: str,
        events: List[str],
        description: Optional[str] = None,
        enabled: bool = True,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create webhook endpoint
        
        Args:
            url: Webhook URL
            events: List of events to subscribe to
            description: Endpoint description
            enabled: Whether endpoint is enabled
            metadata: Additional metadata
            
        Returns:
            Endpoint information
        """
        data = {
            'url': url,
            'events': events,
            'enabled': enabled,
        }
        
        if description:
            data['description'] = description
        if metadata:
            data['metadata'] = metadata
        
        return self._post('/webhooks/endpoints', data=data)
    
    def list_endpoints(self, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        """
        List webhook endpoints
        
        Args:
            limit: Number of endpoints to return
            offset: Pagination offset
            
        Returns:
            List of endpoints
        """
        params = {
            'limit': min(limit, 100),
            'offset': offset,
        }
        
        response = self._get('/webhooks/endpoints', params=params)
        return response.get('data', [])
    
    def delete_endpoint(self, endpoint_id: str) -> bool:
        """
        Delete webhook endpoint
        
        Args:
            endpoint_id: Endpoint ID
            
        Returns:
            True if deleted successfully
        """
        self._delete(f'/webhooks/endpoints/{endpoint_id}')
        return True