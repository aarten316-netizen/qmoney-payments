from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from ..models.invoice import Invoice
from ..constants import Currency
from ..utils.validators import validate_amount, validate_currency, validate_order_id, validate_email
from .base import BaseAPI


class InvoiceAPI(BaseAPI):
    """API for invoices operations"""
    
    def create(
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
        Create an invoice
        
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
            
        Example:
            >>> invoice = client.invoices.create(
            ...     amount=1500.0,
            ...     currency=Currency.USD,
            ...     order_id="order_456",
            ...     customer_email="customer@example.com"
            ... )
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
        
        response = self._post('/invoices', data)
        return Invoice.from_dict(response)
    
    def get(self, invoice_id: str) -> Invoice:
        """
        Get invoice by ID
        
        Args:
            invoice_id: Invoice ID
            
        Returns:
            Invoice object
        """
        if not invoice_id:
            raise ValueError("Invoice ID is required")
        
        response = self._get(f'/invoices/{invoice_id}')
        return Invoice.from_dict(response)
    
    def list(
        self, 
        limit: int = 100, 
        offset: int = 0,
        order_id: Optional[str] = None,
        customer_id: Optional[str] = None,
        status: Optional[str] = None
    ) -> List[Invoice]:
        """
        List invoices
        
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
            
        response = self._get('/invoices', params=params)
        invoices_data = response.get('data', [])
        
        return [Invoice.from_dict(item) for item in invoices_data]
    
    def cancel(self, invoice_id: str, reason: Optional[str] = None) -> Invoice:
        """
        Cancel invoice
        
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
        
        response = self._post(f'/invoices/{invoice_id}/cancel', data=data)
        return Invoice.from_dict(response)
    
    def send_by_email(self, invoice_id: str, email: Optional[str] = None) -> bool:
        """
        Send invoice by email
        
        Args:
            invoice_id: Invoice ID
            email: Email address (if different from invoice customer_email)
            
        Returns:
            True if sent successfully
        """
        if not invoice_id:
            raise ValueError("Invoice ID is required")
        
        data = {}
        if email:
            data['email'] = validate_email(email)
        
        self._post(f'/invoices/{invoice_id}/send', data=data)
        return True