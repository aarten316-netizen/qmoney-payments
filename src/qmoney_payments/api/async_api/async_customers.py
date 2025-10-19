from typing import Dict, Any, List, Optional
from ...models.customer import Customer
from ...utils.validators import validate_email, validate_phone
from .async_base import AsyncBaseAPI


class AsyncCustomerAPI(AsyncBaseAPI):
    """Async API for customers operations"""
    
    async def create(
        self,
        email: str,
        phone: Optional[str] = None,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> Customer:
        """
        Create a customer asynchronously
        
        Args:
            email: Customer email
            phone: Customer phone
            first_name: Customer first name
            last_name: Customer last name
            metadata: Additional metadata
            **kwargs: Additional parameters
            
        Returns:
            Customer object
        """
        email = validate_email(email)
        phone = validate_phone(phone)
        
        data = {'email': email}
        
        if phone:
            data['phone'] = phone
        if first_name:
            data['first_name'] = first_name
        if last_name:
            data['last_name'] = last_name
        if metadata:
            data['metadata'] = metadata
        
        data.update(kwargs)
        
        response = await self._post('/customers', data)
        return Customer.from_dict(response)
    
    async def get(self, customer_id: str) -> Customer:
        """
        Get customer by ID asynchronously
        
        Args:
            customer_id: Customer ID
            
        Returns:
            Customer object
        """
        if not customer_id:
            raise ValueError("Customer ID is required")
        
        response = await self._get(f'/customers/{customer_id}')
        return Customer.from_dict(response)
    
    async def list(
        self, 
        limit: int = 100, 
        offset: int = 0,
        email: Optional[str] = None
    ) -> List[Customer]:
        """
        List customers asynchronously
        
        Args:
            limit: Number of customers to return (max 100)
            offset: Pagination offset
            email: Filter by email
            
        Returns:
            List of Customer objects
        """
        params = {
            'limit': min(limit, 100),
            'offset': offset,
        }
        
        if email:
            params['email'] = validate_email(email)
            
        response = await self._get('/customers', params=params)
        customers_data = response.get('data', [])
        
        return [Customer.from_dict(item) for item in customers_data]
    
    async def update(
        self,
        customer_id: str,
        email: Optional[str] = None,
        phone: Optional[str] = None,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> Customer:
        """
        Update customer asynchronously
        
        Args:
            customer_id: Customer ID
            email: New email
            phone: New phone
            first_name: New first name
            last_name: New last name
            metadata: New metadata
            **kwargs: Additional parameters
            
        Returns:
            Updated Customer object
        """
        if not customer_id:
            raise ValueError("Customer ID is required")
        
        data = {}
        
        if email is not None:
            data['email'] = validate_email(email)
        if phone is not None:
            data['phone'] = validate_phone(phone)
        if first_name is not None:
            data['first_name'] = first_name
        if last_name is not None:
            data['last_name'] = last_name
        if metadata is not None:
            data['metadata'] = metadata
        
        data.update(kwargs)
        
        response = await self._put(f'/customers/{customer_id}', data=data)
        return Customer.from_dict(response)