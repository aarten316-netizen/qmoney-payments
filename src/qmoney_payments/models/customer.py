from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field, EmailStr, validator


class Customer(BaseModel):
    """
    Customer model
    
    Attributes:
        id: Unique customer identifier
        email: Customer email
        phone: Customer phone
        first_name: Customer first name
        last_name: Customer last name
        created_at: Creation timestamp
        metadata: Additional metadata
    """
    
    id: str = Field(..., description="Unique customer identifier")
    email: Optional[EmailStr] = Field(None, description="Customer email")
    
    phone: Optional[str] = Field(None, description="Customer phone")
    first_name: Optional[str] = Field(None, description="Customer first name")
    last_name: Optional[str] = Field(None, description="Customer last name")
    created_at: Optional[datetime] = Field(None, description="Creation timestamp")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Metadata")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }
    
    @validator('phone')
    def validate_phone(cls, v):
        """Validate phone number"""
        if v and not v.startswith('+'):
            raise ValueError('Phone number must start with +')
        return v
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Customer':
        """Create instance from API response"""
        return cls(**data)
    
    @property
    def full_name(self) -> str:
        """Get customer full name"""
        names = [self.first_name, self.last_name]
        return " ".join(filter(None, names)).strip()
    
    def has_complete_profile(self) -> bool:
        """Check if customer has complete profile"""
        return bool(self.email and self.phone and self.first_name and self.last_name)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return self.dict()