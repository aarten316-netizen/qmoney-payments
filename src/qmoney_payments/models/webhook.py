from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
from ..constants import WebhookEventType


class WebhookEvent(BaseModel):
    """
    Webhook event model
    
    Attributes:
        id: Unique event identifier
        type: Event type
        data: Event data
        created_at: Creation timestamp
        version: API version
    """
    
    id: str = Field(..., description="Unique event identifier")
    type: WebhookEventType = Field(..., description="Event type")
    data: Dict[str, Any] = Field(..., description="Event data")
    created_at: Optional[datetime] = Field(None, description="Creation timestamp")
    version: str = Field(..., description="API version")
    
    class Config:
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'WebhookEvent':
        """Create instance from webhook payload"""
        return cls(**data)
    
    def get_payment_data(self) -> Optional[Dict[str, Any]]:
        """Get payment data from event"""
        if self.type.value.startswith('payment.'):
            return self.data.get('payment')
        return None
    
    def get_refund_data(self) -> Optional[Dict[str, Any]]:
        """Get refund data from event"""
        if self.type.value.startswith('refund.'):
            return self.data.get('refund')
        return None
    
    def get_invoice_data(self) -> Optional[Dict[str, Any]]:
        """Get invoice data from event"""
        if self.type.value.startswith('invoice.'):
            return self.data.get('invoice')
        return None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return self.dict()