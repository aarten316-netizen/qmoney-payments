"""
Flask example application with QMoney Payments integration
"""

from flask import Flask, jsonify, request, render_template
from qmoney_payments.integrations.flask import QMoneyExtension, create_qmoney_blueprint
import os

# Create Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'

# QMoney configuration
app.config['QMONEY_API_KEY'] = os.getenv('QMONEY_API_KEY', 'sk_test_your_api_key')
app.config['QMONEY_ENVIRONMENT'] = os.getenv('QMONEY_ENVIRONMENT', 'sandbox')
app.config['QMONEY_WEBHOOK_SECRET'] = os.getenv('QMONEY_WEBHOOK_SECRET', 'whsec_your_secret')

# Initialize QMoney extension
qmoney = QMoneyExtension(app)

# Create and register QMoney blueprint
qmoney_bp = create_qmoney_blueprint(qmoney)
app.register_blueprint(qmoney_bp)

# In-memory storage for demo (use database in production)
orders = {}
customers = {}
invoices = {}


@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')


@app.route('/api/customers', methods=['GET'])
def list_customers():
    """List customers"""
    return jsonify({'customers': list(customers.values())})


@app.route('/api/customers', methods=['POST'])
def create_customer():
    """Create customer"""
    data = request.get_json()
    
    customer_id = str(len(customers) + 1)
    customer = {
        'id': customer_id,
        'email': data.get('email'),
        'first_name': data.get('first_name'),
        'last_name': data.get('last_name'),
        'phone': data.get('phone')
    }
    
    customers[customer_id] = customer
    
    return jsonify(customer), 201


@app.route('/api/orders', methods=['POST'])
def create_order():
    """Create order and payment"""
    data = request.get_json()
    
    try:
        # Create payment
        payment = qmoney.payments.create(
            amount=data['amount'],
            currency=data.get('currency', 'RUB'),
            order_id=data['order_id'],
            description=data.get('description', ''),
            customer_id=data.get('customer_id')
        )
        
        # Store order
        order_id = data['order_id']
        order = {
            'id': order_id,
            'amount': data['amount'],
            'currency': data.get('currency', 'RUB'),
            'description': data.get('description', ''),
            'payment_id': payment.id,
            'status': payment.status,
            'customer_id': data.get('customer_id')
        }
        orders[order_id] = order
        
        return jsonify({
            'order_id': order_id,
            'payment_id': payment.id,
            'status': payment.status,
            'message': 'Order created successfully'
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/orders/<order_id>', methods=['GET'])
def get_order(order_id):
    """Get order details"""
    order = orders.get(order_id)
    if not order:
        return jsonify({'error': 'Order not found'}), 404
    
    try:
        # Get payment status
        payment = qmoney.payments.get(order['payment_id'])
        order['payment_status'] = payment.status
        order['payment_amount'] = payment.amount
        order['payment_currency'] = payment.currency
        
    except Exception as e:
        order['payment_error'] = str(e)
    
    return jsonify(order)


@app.route('/api/invoices', methods=['POST'])
def create_invoice():
    """Create invoice"""
    data = request.get_json()
    
    try:
        # Create invoice
        invoice = qmoney.invoices.create(
            amount=data['amount'],
            currency=data.get('currency', 'RUB'),
            order_id=data['order_id'],
            customer_email=data['customer_email'],
            description=data.get('description', ''),
            expires_in_hours=data.get('expires_in_hours', 72)
        )
        
        # Store invoice
        invoice_id = data['order_id']
        stored_invoice = {
            'id': invoice_id,
            'amount': data['amount'],
            'currency': data.get('currency', 'RUB'),
            'customer_email': data['customer_email'],
            'description': data.get('description', ''),
            'qmoney_invoice_id': invoice.id,
            'payment_url': invoice.payment_url,
            'status': invoice.status,
            'expires_at': invoice.expires_at.isoformat() if invoice.expires_at else None
        }
        invoices[invoice_id] = stored_invoice
        
        return jsonify({
            'invoice_id': invoice_id,
            'qmoney_invoice_id': invoice.id,
            'payment_url': invoice.payment_url,
            'status': invoice.status,
            'message': 'Invoice created successfully'
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/invoices/<invoice_id>', methods=['GET'])
def get_invoice(invoice_id):
    """Get invoice details"""
    invoice = invoices.get(invoice_id)
    if not invoice:
        return jsonify({'error': 'Invoice not found'}), 404
    
    try:
        # Get invoice status
        qmoney_invoice = qmoney.invoices.get(invoice['qmoney_invoice_id'])
        invoice['status'] = qmoney_invoice.status
        invoice['is_expired'] = qmoney_invoice.is_expired() if hasattr(qmoney_invoice, 'is_expired') else False
        
    except Exception as e:
        invoice['error'] = str(e)
    
    return jsonify(invoice)


@app.route('/api/refunds', methods=['POST'])
def create_refund():
    """Create refund"""
    data = request.get_json()
    
    try:
        refund = qmoney.refunds.create(
            payment_id=data['payment_id'],
            amount=data.get('amount'),
            reason=data.get('reason', '')
        )
        
        return jsonify({
            'refund_id': refund.id,
            'status': refund.status,
            'amount': refund.amount,
            'message': 'Refund created successfully'
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/webhooks/qmoney/custom', methods=['POST'])
def custom_webhook_handler():
    """Custom webhook handler with additional logic"""
    try:
        # Use the extension's webhook handler
        result = qmoney.handle_webhook(request)
        
        # Add custom logic here
        if result[1] == 200:  # Success
            event_data = request.get_json()
            event_type = event_data.get('type')
            
            # Custom handling based on event type
            if event_type == 'payment.succeeded':
                handle_custom_payment_success(event_data)
            elif event_type == 'payment.failed':
                handle_custom_payment_failure(event_data)
        
        return jsonify(result[0]), result[1]
        
    except Exception as e:
        app.logger.error(f"Custom webhook error: {e}")
        return jsonify({'error': 'Internal server error'}), 500


def handle_custom_payment_success(event_data):
    """Custom handling for successful payments"""
    payment_data = event_data.get('data', {}).get('payment', {})
    order_id = payment_data.get('order_id')
    
    # Update order status in database
    if order_id in orders:
        orders[order_id]['status'] = 'paid'
    
    # Additional business logic
    app.logger.info(f"Payment succeeded for order {order_id}")
    # send_confirmation_email(order_id)
    # update_inventory(order_id)


def handle_custom_payment_failure(event_data):
    """Custom handling for failed payments"""
    payment_data = event_data.get('data', {}).get('payment', {})
    order_id = payment_data.get('order_id')
    
    # Update order status in database
    if order_id in orders:
        orders[order_id]['status'] = 'failed'
    
    # Additional business logic
    app.logger.warning(f"Payment failed for order {order_id}")
    # notify_customer(order_id)
    # release_reserved_items(order_id)


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)