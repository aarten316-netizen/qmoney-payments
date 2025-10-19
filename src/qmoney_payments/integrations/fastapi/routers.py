"""
FastAPI routers for QMoney Payments integration
"""

from fastapi import APIRouter, Depends, HTTPException
from typing import Dict, Any
from .dependencies import get_async_client, verify_webhook_signature, get_webhook_secret
from ..main import PaymentCreateRequest, PaymentResponse, InvoiceCreateRequest, InvoiceResponse

# Create routers
payments_router = APIRouter()
invoices_router = APIRouter()
webhooks_router = APIRouter()


@payments_router.post("/payments", response_model=PaymentResponse)
async def create_payment(
    payment_data: PaymentCreateRequest,
    client=Depends(get_async_client)
):
    """
    Create a new payment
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


@payments_router.get("/payments/{payment_id}", response_model=PaymentResponse)
async def get_payment(
    payment_id: str,
    client=Depends(get_async_client)
):
    """
    Get payment by ID
    """
    try:
        payment = await client.payments.get(payment_id)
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


@invoices_router.post("/invoices", response_model=InvoiceResponse)
async def create_invoice(
    invoice_data: InvoiceCreateRequest,
    client=Depends(get_async_client)
):
    """
    Create a new invoice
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


@webhooks_router.post("/qmoney")
async def handle_webhook(
    request: Dict[str, Any],
    secret: str = Depends(get_webhook_secret)
):
    """
    Handle QMoney webhooks
    """
    try:
        # In a real implementation, you would get the raw payload and signature from request
        # For this example, we assume they are passed in the request body
        payload = request.get('payload', '')
        signature = request.get('signature', '')
        
        # Verify signature
        if not verify_webhook_signature(payload, signature, secret):
            raise HTTPException(status_code=400, detail="Invalid signature")
        
        # Parse and handle event
        from ...client import QMoneyClient
        client = QMoneyClient(api_key="dummy")
        event = client.webhooks.parse_event(request)
        
        # Here you would handle the event based on its type
        # For now, just return success
        return {
            "status": "success",
            "event_type": event.type,
            "event_id": event.id
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))