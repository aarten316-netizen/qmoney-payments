from typing import Dict, Any, List, Optional
from ...models.refund import Refund
from ...constants import Currency
from ...utils.validators import validate_amount, validate_currency
from .async_base import AsyncBaseAPI


class AsyncRefundAPI(AsyncBaseAPI):
    """Async API for refunds operations"""
    
    async def create(
        self,
        payment_id: str,
        amount: Optional[float] = None,
        currency: Optional[Currency] = None,
        reason: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> Refund:
        """
        Create a refund asynchronously
        
        Args:
            payment_id: Payment ID to refund
            amount: Refund amount (if partial refund)
            currency: Refund currency
            reason: Refund reason
            metadata: Additional metadata
            **kwargs: Additional parameters
            
        Returns:
            Refund object
        """
        if not payment_id:
            raise ValueError("Payment ID is required")
        
        data = {'payment_id': payment_id}
        
        if amount is not None:
            data['amount'] = validate_amount(amount)
        if currency:
            data['currency'] = validate_currency(currency).value
        if reason:
            data['reason'] = reason
        if metadata:
            data['metadata'] = metadata
        
        data.update(kwargs)
        
        response = await self._post('/refunds', data)
        return Refund.from_dict(response)
    
    async def get(self, refund_id: str) -> Refund:
        """
        Get refund by ID asynchronously
        
        Args:
            refund_id: Refund ID
            
        Returns:
            Refund object
        """
        if not refund_id:
            raise ValueError("Refund ID is required")
        
        response = await self._get(f'/refunds/{refund_id}')
        return Refund.from_dict(response)
    
    async def list(
        self, 
        limit: int = 100, 
        offset: int = 0,
        payment_id: Optional[str] = None,
        status: Optional[str] = None
    ) -> List[Refund]:
        """
        List refunds asynchronously
        
        Args:
            limit: Number of refunds to return (max 100)
            offset: Pagination offset
            payment_id: Filter by payment ID
            status: Filter by status
            
        Returns:
            List of Refund objects
        """
        params = {
            'limit': min(limit, 100),
            'offset': offset,
        }
        
        if payment_id:
            params['payment_id'] = payment_id
        if status:
            params['status'] = status
            
        response = await self._get('/refunds', params=params)
        refunds_data = response.get('data', [])
        
        return [Refund.from_dict(item) for item in refunds_data]