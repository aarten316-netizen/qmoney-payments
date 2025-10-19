"""
Flask application integration for QMoney Payments
"""

from flask import Flask, jsonify, request, current_app
from typing import Optional, Dict, Any
from ...client import QMoneyClient
from ...config import QMoneyConfig, Environment


class QMoneyExtension:
    """
    Flask extension for QMoney Payments
    """
    
    def __init__(self, app: Optional[Flask] = None):
        self.app = app
        self.client: Optional[QMoneyClient] = None
        
        if app is not None:
            self.init_app(app)
    
    def init_app(self, app: Flask):
        """
        Initialize the extension with Flask app
        """
        self.app = app
        
        # Set default configuration
        app.config.setdefault('QMONEY_API_KEY', None)
        app.config.setdefault('QMONEY_ENVIRONMENT', 'production')
        app.config.setdefault('QMONEY_BASE_URL', None)
        app.config.setdefault('QMONEY_TIMEOUT', 30)
        app.config.setdefault('QMONEY_MAX_RETRIES', 3)
        app.config.setdefault('QMONEY_WEBHOOK_SECRET', None)
        
        # Create client
        self.client = self._create_client()
        
        # Register context processor
        self._register_context_processor(app)
        
        # Register error handlers
        self._register_error_handlers(app)
    
    def _create_client(self) -> QMoneyClient:
        """
        Create QMoney client from Flask config
        """
        config = QMoneyConfig(
            api_key=self.app.config['QMONEY_API_KEY'],
            environment=Environment(self.app.config['QMONEY_ENVIRONMENT']),
            base_url=self.app.config['QMONEY_BASE_URL'],
            timeout=self.app.config['QMONEY_TIMEOUT'],
            max_retries=self.app.config['QMONEY_MAX_RETRIES'],
        )
        
        return QMoneyClient(config=config)
    
    def _register_context_processor(self, app: Flask):
        """
        Register template context processor
        """
        @app.context_processor
        def inject_qmoney():
            return {'qmoney_client': self.client}
    
    def _register_error_handlers(self, app: Flask):
        """
        Register error handlers for QMoney exceptions
        """
        from ...exceptions import QMoneyAuthError, QMoneyAPIError
        
        @app.errorhandler(QMoneyAuthError)
        def handle_auth_error(error):
            return jsonify({
                'error': 'Authentication failed',
                'message': str(error)
            }), 401
        
        @app.errorhandler(QMoneyAPIError)
        def handle_api_error(error):
            return jsonify({
                'error': 'API error',
                'message': str(error)
            }), 400
    
    def handle_webhook(self, request) -> Dict[str, Any]:
        """
        Handle webhook requests
        """
        webhook_secret = self.app.config['QMONEY_WEBHOOK_SECRET']
        if not webhook_secret:
            return {'error': 'Webhook secret not configured'}, 500
        
        signature = request.headers.get('X-QMoney-Signature')
        if not signature:
            return {'error': 'Missing signature'}, 400
        
        payload = request.get_data(as_text=True)
        
        # Verify signature
        if not self.client.webhooks.verify_signature(payload, signature, webhook_secret):
            return {'error': 'Invalid signature'}, 400
        
        # Parse event
        try:
            event_data = request.get_json()
            event = self.client.webhooks.parse_event(event_data)
            
            # Handle event based on type
            result = self._handle_webhook_event(event)
            
            return {'status': 'success', 'handled_event': event.type, 'result': result}
            
        except Exception as e:
            return {'error': f'Error processing webhook: {str(e)}'}, 500
    
    def _handle_webhook_event(self, event):
        """
        Handle webhook events
        """
        # This should be overridden in application
        # or connected to a task queue
        current_app.logger.info(f"Received webhook event: {event.type}")
        
        return {'status': 'processed'}
    
    def __getattr__(self, name):
        """
        Delegate attribute access to client
        """
        if self.client and hasattr(self.client, name):
            return getattr(self.client, name)
        raise AttributeError(f"'{type(self).__name__}' object has no attribute '{name}'")


# Convenience function for creating Flask blueprints
def create_qmoney_blueprint(qmoney_ext: QMoneyExtension):
    """
    Create Flask blueprint with QMoney routes
    """
    from flask import Blueprint
    
    bp = Blueprint('qmoney', __name__, url_prefix='/qmoney')
    
    @bp.route('/payments', methods=['POST'])
    def create_payment():
        try:
            data = request.get_json()
            payment = qmoney_ext.client.payments.create(**data)
            return jsonify({
                'payment_id': payment.id,
                'status': payment.status,
                'amount': payment.amount,
                'currency': payment.currency
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 400
    
    @bp.route('/payments/<payment_id>', methods=['GET'])
    def get_payment(payment_id):
        try:
            payment = qmoney_ext.client.payments.get(payment_id)
            return jsonify({
                'payment_id': payment.id,
                'status': payment.status,
                'amount': payment.amount,
                'currency': payment.currency
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 400
    
    @bp.route('/webhooks', methods=['POST'])
    def webhook_handler():
        return jsonify(qmoney_ext.handle_webhook(request))
    
    return bp