#!/usr/bin/env python3
"""
Webhook handler example for QMoney Payments
"""

import json
from flask import Flask, request, jsonify
from qmoney_payments import QMoneyClient, WebhookEventType

# Initialize Flask app
app = Flask(__name__)

# Webhook secret from QMoney dashboard
WEBHOOK_SECRET = "whsec_your_webhook_secret_here"

# Initialize QMoney client (minimal configuration for verification)
qmoney_client = QMoneyClient(api_key="dummy_key")  # Key not needed for verification


@app.route('/webhooks/qmoney', methods=['POST'])
def handle_webhook():
    """
    Handle QMoney webhooks
    """
    # Get signature from headers
    signature = request.headers.get('X-QMoney-Signature')
    if not signature:
        return jsonify({'error': 'Missing signature'}), 400
    
    # Get raw payload
    payload = request.get_data(as_text=True)
    
    # Verify signature
    if not qmoney_client.webhooks.verify_signature(payload, signature, WEBHOOK_SECRET):
        return jsonify({'error': 'Invalid signature'}), 400
    
    try:
        # Parse webhook event
        event_data = request.get_json()
        event = qmoney_client.webhooks.parse_event(event_data)
        
        # Handle different event types
        result = handle_webhook_event(event)
        
        return jsonify({'status': 'success', 'handled_event': event.type, 'result': result})
        
    except Exception as e:
        return jsonify({'error': f'Error processing webhook: {str(e)}'}), 500


def handle_webhook_event(event):
    """
    Handle different webhook event types
    """
    event_type = event.type
    
    if event_type == WebhookEventType.PAYMENT_SUCCEEDED:
        return handle_payment_succeeded(event)
    
    elif event_type == WebhookEventType.PAYMENT_FAILED:
        return handle_payment_failed(event)
    
    elif event_type == WebhookEventType.PAYMENT_REFUNDED:
        return handle_payment_refunded(event)
    
    elif event_type == WebhookEventType.INVOICE_PAID:
        return handle_invoice_paid(event)
    
    elif event_type == WebhookEventType.REFUND_SUCCEEDED:
        return handle_refund_succeeded(event)
    
    else:
        return {'status': 'unhandled', 'event_type': event_type}


def handle_payment_succeeded(event):
    """Handle successful payment"""
    payment_data = event.get_payment_data()
    
    print(f"💰 Payment succeeded: {payment_data['id']}")
    print(f"   Amount: {payment_data['amount']} {payment_data['currency']}")
    print(f"   Order ID: {payment_data['order_id']}")
    
    # Your business logic here
    # - Update order status in your database
    # - Send confirmation email
    # - Trigger fulfillment process
    
    return {
        'action': 'payment_processed',
        'payment_id': payment_data['id'],
        'order_id': payment_data['order_id']
    }


def handle_payment_failed(event):
    """Handle failed payment"""
    payment_data = event.get_payment_data()
    
    print(f"❌ Payment failed: {payment_data['id']}")
    print(f"   Order ID: {payment_data['order_id']}")
    
    # Your business logic here
    # - Update order status to failed
    # - Notify customer
    # - Possibly retry payment
    
    return {
        'action': 'payment_failed',
        'payment_id': payment_data['id'],
        'order_id': payment_data['order_id']
    }


def handle_payment_refunded(event):
    """Handle payment refund"""
    payment_data = event.get_payment_data()
    
    print(f"↩️ Payment refunded: {payment_data['id']}")
    
    # Your business logic here
    # - Update order status to refunded
    # - Process inventory returns
    # - Notify customer
    
    return {
        'action': 'payment_refunded',
        'payment_id': payment_data['id']
    }


def handle_invoice_paid(event):
    """Handle paid invoice"""
    invoice_data = event.get_invoice_data()
    
    print(f"🧾 Invoice paid: {invoice_data['id']}")
    print(f"   Amount: {invoice_data['amount']} {invoice_data['currency']}")
    
    # Your business logic here
    # - Mark invoice as paid
    # - Trigger service delivery
    # - Send receipt
    
    return {
        'action': 'invoice_paid',
        'invoice_id': invoice_data['id']
    }


def handle_refund_succeeded(event):
    """Handle successful refund"""
    refund_data = event.get_refund_data()
    
    print(f"✅ Refund succeeded: {refund_data['id']}")
    print(f"   Amount: {refund_data['amount']} {refund_data['currency']}")
    
    # Your business logic here
    # - Confirm refund completion
    # - Update accounting records
    # - Notify customer
    
    return {
        'action': 'refund_completed',
        'refund_id': refund_data['id']
    }


if __name__ == '__main__':
    print("🚀 QMoney Webhook Handler started")
    print("   Endpoint: http://localhost:5000/webhooks/qmoney")
    print("   Make sure to set WEBHOOK_SECRET environment variable")
    
    app.run(host='0.0.0.0', port=5000, debug=True)