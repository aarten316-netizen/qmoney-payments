from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field, validator
from ..constants import PaymentStatus, PaymentMethod, Currency


class Payment(BaseModel):
    """
    Payment model
    
    Attributes:
        id: Unique payment identifier
        amount: Payment amount
        currency: Payment currency
        status: Payment status
        order_id: Merchant order identifier
        payment_method: Payment method
        description: Payment description
        created_at: Creation timestamp
        updated_at: Last update timestamp
        metadata: Additional metadata
        error_message: Error message (if any)
    """
    
    id: str = Field(..., description="Unique payment identifier")
    amount: float = Field(..., description="Payment amount", gt=0)
    currency: Currency = Field(..., description="Payment currency")
    status: PaymentStatus = Field(..., description="Payment status")
    order_id: str = Field(..., description="Merchant order identifier")
    
    payment_method: Optional[PaymentMethod] = Field(None, description="Payment method")
    description: Optional[str] = Field(None, description="Payment description")
    created_at: Optional[datetime] = Field(None, description="Creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Last update timestamp")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Metadata")
    error_message: Optional[str] = Field(None, description="Error message")
    
    class Config:
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }
    
    @validator('amount')
    def validate_amount(cls, v):
        """Validate amount"""
        if v <= 0:
            raise ValueError('Amount must be positive')
        return round(v, 2)
    
    @validator('order_id')
    def validate_order_id(cls, v):
        """Validate order ID"""
        if not v or not v.strip():
            raise ValueError('Order ID cannot be empty')
        return v.strip()
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Payment':
        """Create instance from API response"""
        return cls(**data)
    
    def is_successful(self) -> bool:
        """Check if payment is successful"""
        return self.status == PaymentStatus.SUCCESS
    
    def is_pending(self) -> bool:
        """Check if payment is pending"""
        return self.status == PaymentStatus.PENDING
    
    def is_failed(self) -> bool:
        """Check if payment failed"""
        return self.status == PaymentStatus.FAILED
    
    def can_be_refunded(self) -> bool:
        """Check if payment can be refunded"""
        return self.status in [PaymentStatus.SUCCESS, PaymentStatus.REFUNDED]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return self.dict()