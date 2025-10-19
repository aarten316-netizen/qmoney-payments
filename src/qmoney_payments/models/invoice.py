from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field, validator, EmailStr
from ..constants import Currency, PaymentStatus


class Invoice(BaseModel):
    """
    Invoice model
    
    Attributes:
        id: Unique invoice identifier
        amount: Invoice amount
        currency: Invoice currency
        status: Invoice status
        order_id: Merchant order identifier
        description: Invoice description
        customer_email: Customer email
        expires_at: Expiration timestamp
        payment_url: Payment URL
        created_at: Creation timestamp
        metadata: Additional metadata
    """
    
    id: str = Field(..., description="Unique invoice identifier")
    amount: float = Field(..., description="Invoice amount", gt=0)
    currency: Currency = Field(..., description="Invoice currency")
    status: PaymentStatus = Field(..., description="Invoice status")
    order_id: str = Field(..., description="Merchant order identifier")
    
    description: Optional[str] = Field(None, description="Invoice description")
    customer_email: Optional[EmailStr] = Field(None, description="Customer email")
    expires_at: Optional[datetime] = Field(None, description="Expiration timestamp")
    payment_url: Optional[str] = Field(None, description="Payment URL")
    created_at: Optional[datetime] = Field(None, description="Creation timestamp")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Metadata")
    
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
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Invoice':
        """Create instance from API response"""
        return cls(**data)
    
    def is_expired(self) -> bool:
        """Check if invoice is expired"""
        if not self.expires_at:
            return False
        return datetime.now() > self.expires_at
    
    def is_paid(self) -> bool:
        """Check if invoice is paid"""
        return self.status == PaymentStatus.SUCCESS
    
    def can_be_paid(self) -> bool:
        """Check if invoice can be paid"""
        return self.status == PaymentStatus.PENDING and not self.is_expired()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return self.dict()