"""
FastAPI integration for QMoney Payments
"""

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from ...client import AsyncQMoneyClient
from ...constants import Currency
from ...config import QMoneyConfig, Environment


class PaymentCreateRequest(BaseModel):
    """Request model for creating payments"""
    amount: float = Field(..., gt=0, description="Payment amount")
    currency: Currency = Field(default=Currency.RUB, description="Payment currency")
    order_id: str = Field(..., description="Order ID in your system")
    description: Optional[str] = Field(None, description="Payment description")
    customer_id: Optional[str] = Field(None, description="Customer ID")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")


class PaymentResponse(BaseModel):
    """Response model for payments"""
    payment_id: str
    status: str
    amount: float
    currency: str
    order_id: str
    description: Optional[str] = None


class InvoiceCreateRequest(BaseModel):
    """Request model for creating invoices"""
    amount: float = Field(..., gt=0, description="Invoice amount")
    currency: Currency = Field(default=Currency.RUB, description="Invoice currency")
    order_id: str = Field(..., description="Order ID in your system")
    customer_email: str = Field(..., description="Customer email")
    description: Optional[str] = Field(None, description="Invoice description")
    expires_in_hours: Optional[int] = Field(24, description="Expiration in hours")


class InvoiceResponse(BaseModel):
    """Response model for invoices"""
    invoice_id: str
    payment_url: str
    status: str
    amount: float
    currency: str
    order_id: str
    expires_at: Optional[str] = None


class WebhookRequest(BaseModel):
    """Request model for webhooks"""
    event_data: Dict[str, Any]


class QMoneyFastAPI:
    """
    FastAPI integration for QMoney Payments
    """
    
    def __init__(self, app: Optional[FastAPI] = None):
        self.app = app
        self.client_config: Optional[QMoneyConfig] = None
        
        if app is not None:
            self.init_app(app)
    
    def init_app(self, app: FastAPI, **config):
        """
        Initialize FastAPI app with QMoney
        """
        self.app = app
        self.client_config = QMoneyConfig(**config)
        
        # Include routers
        self._include_routers(app)
    
    def _include_routers(self, app: FastAPI):
        """
        Include QMoney routers
        """
        from .routers import payments_router, invoices_router, webhooks_router
        
        app.include_router(payments_router, prefix="/api/v1/qmoney", tags=["qmoney-payments"])
        app.include_router(invoices_router, prefix="/api/v1/qmoney", tags=["qmoney-invoices"])
        app.include_router(webhooks_router, prefix="/api/v1/webhooks", tags=["webhooks"])
    
    async def get_async_client(self) -> AsyncQMoneyClient:
        """
        Get async client for dependency injection
        """
        if not self.client_config:
            raise RuntimeError("QMoneyFastAPI not initialized with app")
        
        return AsyncQMoneyClient(config=self.client_config)


# Global instance
qmoney_fastapi = QMoneyFastAPI()


def create_fastapi_app() -> FastAPI:
    """
    Create FastAPI app with QMoney integration
    """
    app = FastAPI(
        title="QMoney Payments API",
        description="FastAPI application with QMoney Payments integration",
        version="1.0.0"
    )
    
    # Initialize QMoney
    qmoney_fastapi.init_app(
        app,
        api_key="sk_test_your_api_key",  # Should come from environment
        environment="sandbox"
    )
    
    return app


# Dependency for async client
async def get_qmoney_client() -> AsyncQMoneyClient:
    """
    Dependency to get async QMoney client
    """
    return await qmoney_fastapi.get_async_client()


# Example usage in route handlers
async def create_payment_handler(
    payment_data: PaymentCreateRequest,
    client: AsyncQMoneyClient = Depends(get_qmoney_client)
) -> PaymentResponse:
    """
    Create payment endpoint
    """
    try:
        payment = await client.payments.create(**payment_data.dict())
        return PaymentResponse(
            payment_id=payment.id,
            status=payment.status,
            amount=payment.amount,
            currency=payment.currency,
            order_id=payment.order_id,
            description=payment.description
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


async def create_invoice_handler(
    invoice_data: InvoiceCreateRequest,
    client: AsyncQMoneyClient = Depends(get_qmoney_client)
) -> InvoiceResponse:
    """
    Create invoice endpoint
    """
    try:
        invoice = await client.invoices.create(**invoice_data.dict())
        return InvoiceResponse(
            invoice_id=invoice.id,
            payment_url=invoice.payment_url,
            status=invoice.status,
            amount=invoice.amount,
            currency=invoice.currency,
            order_id=invoice.order_id,
            expires_at=invoice.expires_at.isoformat() if invoice.expires_at else None
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))