from typing import Dict, Any, List, Optional
from ...models.invoice import Invoice
from ...constants import Currency
from ...utils.validators import validate_amount, validate_currency, validate_order_id, validate_email
from .async_base import AsyncBaseAPI


class AsyncInvoiceAPI(AsyncBaseAPI):
    """Async API for invoices operations"""
    
    async def create(
        self,
        amount: float,
        currency: Currency,
        order_id: str,
        description: Optional[str] = None,
        customer_email: Optional[str] = None,
        customer_id: Optional[str] = None,
        expires_in_hours: Optional[int] = 24,
        metadata: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> Invoice:
        """
        Create an invoice asynchronously
        
        Args:
            amount: Invoice amount
            currency: Invoice currency
            order_id: Merchant order ID
            description: Invoice description
            customer_email: Customer email
            customer_id: Customer ID
            expires_in_hours: Expiration time in hours
            metadata: Additional metadata
            **kwargs: Additional parameters
            
        Returns:
            Invoice object
        """
        # Validate inputs
        amount = validate_amount(amount)
        currency = validate_currency(currency)
        order_id = validate_order_id(order_id)
        customer_email = validate_email(customer_email)
        
        data = {
            'amount': amount,
            'currency': currency.value,
            'order_id': order_id,
        }
        
        if description:
            data['description'] = description
        if customer_email:
            data['customer_email'] = customer_email
        if customer_id:
            data['customer_id'] = customer_id
        if expires_in_hours:
            data['expires_in_hours'] = expires_in_hours
        if metadata:
            data['metadata'] = metadata
        
        data.update(kwargs)
        
        response = await self._post('/invoices', data)
        return Invoice.from_dict(response)
    
    async def get(self, invoice_id: str) -> Invoice:
        """
        Get invoice by ID asynchronously
        
        Args:
            invoice_id: Invoice ID
            
        Returns:
            Invoice object
        """
        if not invoice_id:
            raise ValueError("Invoice ID is required")
        
        response = await self._get(f'/invoices/{invoice_id}')
        return Invoice.from_dict(response)
    
    async def list(
        self, 
        limit: int = 100, 
        offset: int = 0,
        order_id: Optional[str] = None,
        customer_id: Optional[str] = None,
        status: Optional[str] = None
    ) -> List[Invoice]:
        """
        List invoices asynchronously
        
        Args:
            limit: Number of invoices to return (max 100)
            offset: Pagination offset
            order_id: Filter by order ID
            customer_id: Filter by customer ID
            status: Filter by status
            
        Returns:
            List of Invoice objects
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
            
        response = await self._get('/invoices', params=params)
        invoices_data = response.get('data', [])
        
        return [Invoice.from_dict(item) for item in invoices_data]
    
    async def cancel(self, invoice_id: str, reason: Optional[str] = None) -> Invoice:
        """
        Cancel invoice asynchronously
        
        Args:
            invoice_id: Invoice ID
            reason: Cancellation reason
            
        Returns:
            Invoice object
        """
        if not invoice_id:
            raise ValueError("Invoice ID is required")
        
        data = {}
        if reason:
            data['reason'] = reason
        
        response = await self._post(f'/invoices/{invoice_id}/cancel', data=data)
        return Invoice.from_dict(response)