from typing import Dict, Any, List, Optional
from ...models.payment import Payment
from ...constants import Currency, PaymentMethod
from ...utils.validators import validate_amount, validate_currency, validate_order_id
from .async_base import AsyncBaseAPI


class AsyncPaymentAPI(AsyncBaseAPI):
    """Async API for payments operations"""
    
    async def create(
        self,
        amount: float,
        currency: Currency,
        order_id: str,
        payment_method: Optional[PaymentMethod] = None,
        description: Optional[str] = None,
        customer_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> Payment:
        """
        Create a payment asynchronously
        
        Args:
            amount: Payment amount
            currency: Payment currency
            order_id: Merchant order ID
            payment_method: Payment method
            description: Payment description
            customer_id: Customer ID
            metadata: Additional metadata
            **kwargs: Additional parameters
            
        Returns:
            Payment object
        """
        # Validate inputs
        amount = validate_amount(amount)
        currency = validate_currency(currency)
        order_id = validate_order_id(order_id)
        
        data = {
            'amount': amount,
            'currency': currency.value,
            'order_id': order_id,
        }
        
        if payment_method:
            data['payment_method'] = payment_method.value
        if description:
            data['description'] = description
        if customer_id:
            data['customer_id'] = customer_id
        if metadata:
            data['metadata'] = metadata
        
        data.update(kwargs)
        
        response = await self._post('/payments', data)
        return Payment.from_dict(response)
    
    async def get(self, payment_id: str) -> Payment:
        """
        Get payment by ID asynchronously
        
        Args:
            payment_id: Payment ID
            
        Returns:
            Payment object
        """
        if not payment_id:
            raise ValueError("Payment ID is required")
        
        response = await self._get(f'/payments/{payment_id}')
        return Payment.from_dict(response)
    
    async def list(
        self, 
        limit: int = 100, 
        offset: int = 0,
        order_id: Optional[str] = None,
        customer_id: Optional[str] = None,
        status: Optional[str] = None
    ) -> List[Payment]:
        """
        List payments asynchronously
        
        Args:
            limit: Number of payments to return (max 100)
            offset: Pagination offset
            order_id: Filter by order ID
            customer_id: Filter by customer ID
            status: Filter by status
            
        Returns:
            List of Payment objects
        """
        params = {
            'limit': min(limit, 100),
            'offset': offset,
        }
        
        if order_id:
            params['order_id'] = order_id
        if customer_id:
            params['customer_id'] = customer_id
        if status:
            params['status'] = status
            
        response = await self._get('/payments', params=params)
        payments_data = response.get('data', [])
        
        return [Payment.from_dict(item) for item in payments_data]
    
    async def confirm(self, payment_id: str, **kwargs) -> Payment:
        """
        Confirm payment asynchronously
        
        Args:
            payment_id: Payment ID
            **kwargs: Additional parameters
            
        Returns:
            Payment object
        """
        if not payment_id:
            raise ValueError("Payment ID is required")
        
        response = await self._post(f'/payments/{payment_id}/confirm', data=kwargs)
        return Payment.from_dict(response)
    
    async def cancel(self, payment_id: str, reason: Optional[str] = None) -> Payment:
        """
        Cancel payment asynchronously
        
        Args:
            payment_id: Payment ID
            reason: Cancellation reason
            
        Returns:
            Payment object
        """
        if not payment_id:
            raise ValueError("Payment ID is required")
        
        data = {}
        if reason:
            data['reason'] = reason
        
        response = await self._post(f'/payments/{payment_id}/cancel', data=data)
        return Payment.from_dict(response)
    
    async def capture(self, payment_id: str, amount: Optional[float] = None) -> Payment:
        """
        Capture payment asynchronously (for authorized payments)
        
        Args:
            payment_id: Payment ID
            amount: Amount to capture (if partial)
            
        Returns:
            Payment object
        """
        if not payment_id:
            raise ValueError("Payment ID is required")
        
        data = {}
        if amount is not None:
            data['amount'] = validate_amount(amount)
        
        response = await self._post(f'/payments/{payment_id}/capture', data=data)
        return Payment.from_dict(response)