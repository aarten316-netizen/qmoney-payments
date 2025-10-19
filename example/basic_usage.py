#!/usr/bin/env python3
"""
Basic usage examples for QMoney Payments Python client
"""

import asyncio
import os
from qmoney_payments import QMoneyClient, AsyncQMoneyClient, Currency, PaymentStatus


def sync_example():
    """Synchronous client example"""
    print("=== Synchronous Client Example ===")
    
    # Initialize client
    client = QMoneyClient(
        api_key=os.getenv('QMONEY_API_KEY', 'sk_test_demo'),
        base_url=os.getenv('QMONEY_BASE_URL', 'https://api-sandbox.qmoney.com/v1')
    )
    
    try:
        # Create a payment
        payment = client.payments.create(
            amount=1000.0,
            currency=Currency.RUB,
            order_id="order_001",
            description="Test payment from Python client"
        )
        
        print(f"✅ Payment created: {payment.id}")
        print(f"   Amount: {payment.amount} {payment.currency}")
        print(f"   Status: {payment.status}")
        print(f"   Order ID: {payment.order_id}")
        
        # Get payment details
        payment_details = client.payments.get(payment.id)
        print(f"✅ Payment details retrieved: {payment_details.id}")
        
        # List recent payments
        payments = client.payments.list(limit=5)
        print(f"✅ Retrieved {len(payments)} recent payments")
        
        # Check if API is available
        if client.ping():
            print("✅ API is available")
        else:
            print("❌ API is not available")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    
    finally:
        client.close()


async def async_example():
    """Asynchronous client example"""
    print("\n=== Asynchronous Client Example ===")
    
    async with AsyncQMoneyClient(
        api_key=os.getenv('QMONEY_API_KEY', 'sk_test_demo'),
        base_url=os.getenv('QMONEY_BASE_URL', 'https://api-sandbox.qmoney.com/v1')
    ) as client:
        try:
            # Create an invoice
            invoice = await client.invoices.create(
                amount=1500.0,
                currency=Currency.USD,
                order_id="order_002",
                customer_email="customer@example.com",
                description="Test invoice from Python client",
                expires_in_hours=48
            )
            
            print(f"✅ Invoice created: {invoice.id}")
            print(f"   Amount: {invoice.amount} {invoice.currency}")
            print(f"   Payment URL: {invoice.payment_url}")
            print(f"   Expires at: {invoice.expires_at}")
            
            # Create a customer
            customer = await client.customers.create(
                email="customer@example.com",
                phone="+79123456789",
                first_name="John",
                last_name="Doe"
            )
            
            print(f"✅ Customer created: {customer.id}")
            print(f"   Name: {customer.full_name}")
            print(f"   Email: {customer.email}")
            
            # Check if API is available
            if await client.ping():
                print("✅ API is available (async)")
            else:
                print("❌ API is not available (async)")
                
        except Exception as e:
            print(f"❌ Error: {e}")


def customer_management_example():
    """Customer management example"""
    print("\n=== Customer Management Example ===")
    
    client = QMoneyClient(
        api_key=os.getenv('QMONEY_API_KEY', 'sk_test_demo')
    )
    
    try:
        # Create a customer
        customer = client.customers.create(
            email="alice@example.com",
            phone="+79123456789",
            first_name="Alice",
            last_name="Smith"
        )
        print(f"✅ Customer created: {customer.full_name}")
        
        # Update customer
        updated_customer = client.customers.update(
            customer_id=customer.id,
            first_name="Alicia"
        )
        print(f"✅ Customer updated: {updated_customer.full_name}")
        
        # List customers
        customers = client.customers.list(limit=10)
        print(f"✅ Found {len(customers)} customers")
        
        # Delete customer
        success = client.customers.delete(customer.id)
        if success:
            print(f"✅ Customer deleted: {customer.id}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    
    finally:
        client.close()


def refund_example():
    """Refund example"""
    print("\n=== Refund Example ===")
    
    client = QMoneyClient(
        api_key=os.getenv('QMONEY_API_KEY', 'sk_test_demo')
    )
    
    try:
        # First create a payment
        payment = client.payments.create(
            amount=2000.0,
            currency=Currency.RUB,
            order_id="order_refund_001",
            description="Payment for refund test"
        )
        print(f"✅ Payment created for refund: {payment.id}")
        
        # Create a refund (partial)
        refund = client.refunds.create(
            payment_id=payment.id,
            amount=1000.0,
            reason="Partial refund test"
        )
        print(f"✅ Refund created: {refund.id}")
        print(f"   Amount: {refund.amount} {refund.currency}")
        print(f"   Status: {refund.status}")
        
        # List refunds
        refunds = client.refunds.list(payment_id=payment.id)
        print(f"✅ Found {len(refunds)} refunds for payment")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    
    finally:
        client.close()


if __name__ == "__main__":
    # Run synchronous examples
    sync_example()
    customer_management_example()
    refund_example()
    
    # Run asynchronous example
    asyncio.run(async_example())