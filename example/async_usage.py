#!/usr/bin/env python3
"""
Advanced async usage examples for QMoney Payments Python client
"""

import asyncio
import os
from datetime import datetime
from qmoney_payments import AsyncQMoneyClient, Currency, PaymentStatus, PaymentMethod


async def multiple_requests_example():
    """Example of making multiple async requests"""
    print("=== Multiple Async Requests Example ===")
    
    async with AsyncQMoneyClient(
        api_key=os.getenv('QMONEY_API_KEY', 'sk_test_demo')
    ) as client:
        try:
            # Create multiple payments concurrently
            tasks = []
            for i in range(3):
                task = client.payments.create(
                    amount=1000.0 + i * 100,
                    currency=Currency.RUB,
                    order_id=f"order_async_{i}",
                    description=f"Async payment #{i}"
                )
                tasks.append(task)
            
            # Wait for all payments to be created
            payments = await asyncio.gather(*tasks)
            
            print(f"✅ Created {len(payments)} payments concurrently")
            for payment in payments:
                print(f"   - {payment.id}: {payment.amount} {payment.currency}")
            
            # Get details for all payments concurrently
            detail_tasks = [
                client.payments.get(payment.id) 
                for payment in payments
            ]
            payment_details = await asyncio.gather(*detail_tasks)
            
            print(f"✅ Retrieved details for {len(payment_details)} payments")
            
        except Exception as e:
            print(f"❌ Error: {e}")


async def error_handling_example():
    """Example of async error handling"""
    print("\n=== Async Error Handling Example ===")
    
    async with AsyncQMoneyClient(
        api_key="invalid_key",  # This will cause an error
        base_url=os.getenv('QMONEY_BASE_URL', 'https://api-sandbox.qmoney.com/v1')
    ) as client:
        try:
            # This should fail due to invalid API key
            await client.payments.create(
                amount=1000.0,
                currency=Currency.RUB,
                order_id="order_error",
                description="This should fail"
            )
            
        except Exception as e:
            print(f"✅ Expected error handled: {e}")


async def webhook_verification_example():
    """Example of webhook verification"""
    print("\n=== Webhook Verification Example ===")
    
    # In a real scenario, you'd get this from your webhook endpoint
    webhook_secret = "whsec_test_secret"
    payload = '{"id": "evt_123", "type": "payment.succeeded", "data": {"payment": {"id": "pay_123"}}}'
    signature = "valid_signature_here"  # You'd get this from headers
    
    async with AsyncQMoneyClient(
        api_key=os.getenv('QMONEY_API_KEY', 'sk_test_demo')
    ) as client:
        try:
            # Verify webhook signature
            is_valid = client.webhooks.verify_signature(
                payload=payload,
                signature=signature,
                secret=webhook_secret
            )
            
            if is_valid:
                print("✅ Webhook signature is valid")
                
                # Parse webhook event
                import json
                event_data = json.loads(payload)
                event = client.webhooks.parse_event(event_data)
                
                print(f"✅ Webhook event parsed: {event.type}")
                print(f"   Event ID: {event.id}")
                
            else:
                print("❌ Webhook signature is invalid")
                
        except Exception as e:
            print(f"❌ Error: {e}")


async def batch_operations_example():
    """Example of batch operations with error handling"""
    print("\n=== Batch Operations Example ===")
    
    async with AsyncQMoneyClient(
        api_key=os.getenv('QMONEY_API_KEY', 'sk_test_demo')
    ) as client:
        try:
            # Create multiple invoices with different parameters
            invoice_requests = [
                {
                    "amount": 1000.0,
                    "currency": Currency.RUB,
                    "order_id": f"batch_invoice_{i}",
                    "customer_email": f"customer{i}@example.com",
                    "description": f"Batch invoice #{i}"
                }
                for i in range(5)
            ]
            
            # Create invoices with proper error handling
            created_invoices = []
            errors = []
            
            for request in invoice_requests:
                try:
                    invoice = await client.invoices.create(**request)
                    created_invoices.append(invoice)
                    print(f"✅ Created invoice: {invoice.id}")
                except Exception as e:
                    errors.append((request['order_id'], str(e)))
                    print(f"❌ Failed to create invoice {request['order_id']}: {e}")
            
            print(f"\n📊 Batch operation results:")
            print(f"   Successful: {len(created_invoices)}")
            print(f"   Failed: {len(errors)}")
            
            if errors:
                print("   Errors:")
                for order_id, error in errors:
                    print(f"     - {order_id}: {error}")
                    
        except Exception as e:
            print(f"❌ Error: {e}")


async def performance_monitoring_example():
    """Example with performance monitoring"""
    print("\n=== Performance Monitoring Example ===")
    
    async with AsyncQMoneyClient(
        api_key=os.getenv('QMONEY_API_KEY', 'sk_test_demo')
    ) as client:
        try:
            import time
            
            # Measure time for multiple operations
            start_time = time.time()
            
            # Perform multiple operations
            tasks = []
            for i in range(10):
                task = client.payments.get(f"pay_dummy_{i}")  # These will fail but that's okay for demo
                tasks.append(task)
            
            # Use as_completed to process results as they complete
            completed = 0
            async for task in asyncio.as_completed(tasks):
                try:
                    result = await task
                    completed += 1
                except Exception:
                    completed += 1  # Count even failed requests
            
            end_time = time.time()
            duration = end_time - start_time
            
            print(f"✅ Completed {completed} requests in {duration:.2f} seconds")
            print(f"   Average time per request: {duration/len(tasks):.2f}s")
            
        except Exception as e:
            print(f"❌ Error: {e}")


if __name__ == "__main__":
    # Run all async examples
    asyncio.run(multiple_requests_example())
    asyncio.run(error_handling_example())
    asyncio.run(webhook_verification_example())
    asyncio.run(batch_operations_example())
    asyncio.run(performance_monitoring_example())