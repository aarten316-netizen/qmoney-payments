from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field, validator
from ..constants import RefundStatus, Currency


class Refund(BaseModel):
    """
    Refund model
    
    Attributes:
        id: Unique refund identifier
        payment_id: Original payment identifier
        amount: Refund amount
        currency: Refund currency
        status: Refund status
        reason: Refund reason
        created_at: Creation timestamp
        metadata: Additional metadata
    """
    
    id: str = Field(..., description="Unique refund identifier")
    payment_id: str = Field(..., description="Original payment identifier")
    amount: float = Field(..., description="Refund amount", gt=0)
    currency: Currency = Field(..., description="Refund currency")
    status: RefundStatus = Field(..., description="Refund status")
    
    reason: Optional[str] = Field(None, description="Refund reason")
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
    def from_dict(cls, data: Dict[str, Any]) -> 'Refund':
        """Create instance from API response"""
        return cls(**data)
    
    def is_successful(self) -> bool:
        """Check if refund is successful"""
        return self.status == RefundStatus.SUCCESS
    
    def is_pending(self) -> bool:
        """Check if refund is pending"""
        return self.status == RefundStatus.PENDING
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return self.dict()