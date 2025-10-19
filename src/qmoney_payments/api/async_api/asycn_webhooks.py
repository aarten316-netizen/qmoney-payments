from typing import Dict, Any, List, Optional
from ...models.webhook import WebhookEvent
from ...utils.security import verify_webhook_signature
from .async_base import AsyncBaseAPI


class AsyncWebhookAPI(AsyncBaseAPI):
    """Async API for webhooks operations"""
    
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
    
    async def list_events(self) -> List[str]:
        """
        Get list of available webhook events asynchronously
        
        Returns:
            List of event types
        """
        response = await self._get('/webhooks/events')
        return response.get('events', [])
    
    async def create_endpoint(
        self,
        url: str,
        events: List[str],
        description: Optional[str] = None,
        enabled: bool = True,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create webhook endpoint asynchronously
        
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
        
        return await self._post('/webhooks/endpoints', data=data)