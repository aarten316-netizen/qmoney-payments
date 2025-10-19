import pytest
import responses
from flask import Flask
from unittest.mock import patch, MagicMock


class TestFlaskIntegration:
    """Test Flask integration"""

    def test_flask_extension_initialization(self):
        """Test Flask extension initialization"""
        from src.qmoney_payments.integrations.flask.app import QMoneyExtension
        
        app = Flask(__name__)
        app.config['QMONEY_API_KEY'] = 'sk_test_flask'
        app.config['QMONEY_ENVIRONMENT'] = 'sandbox'
        
        qmoney_ext = QMoneyExtension(app)
        
        assert qmoney_ext.app == app
        assert qmoney_ext.client is not None
        assert qmoney_ext.client.config.api_key == 'sk_test_flask'

    def test_flask_extension_init_app(self):
        """Test Flask extension init_app method"""
        from src.qmoney_payments.integrations.flask.app import QMoneyExtension
        
        app = Flask(__name__)
        qmoney_ext = QMoneyExtension()
        
        app.config['QMONEY_API_KEY'] = 'sk_test_flask'
        app.config['QMONEY_ENVIRONMENT'] = 'sandbox'
        
        qmoney_ext.init_app(app)
        
        assert qmoney_ext.app == app
        assert qmoney_ext.client is not None

    def test_flask_extension_default_config(self):
        """Test Flask extension default configuration"""
        from src.qmoney_payments.integrations.flask.app import QMoneyExtension
        
        app = Flask(__name__)
        app.config['QMONEY_API_KEY'] = 'sk_test_flask'
        
        qmoney_ext = QMoneyExtension(app)
        
        assert app.config['QMONEY_ENVIRONMENT'] == 'production'
        assert app.config['QMONEY_TIMEOUT'] == 30
        assert app.config['QMONEY_MAX_RETRIES'] == 3

    @responses.activate
    def test_flask_extension_client_works(self):
        """Test that Flask extension client works"""
        from src.qmoney_payments.integrations.flask.app import QMoneyExtension
        
        responses.add(
            responses.GET,
            "https://api-sandbox.qmoney.com/v1/health",
            json={"status": "ok"},
            status=200
        )
        
        app = Flask(__name__)
        app.config['QMONEY_API_KEY'] = 'sk_test_flask'
        app.config['QMONEY_ENVIRONMENT'] = 'sandbox'
        
        qmoney_ext = QMoneyExtension(app)
        
        assert qmoney_ext.client.ping() is True

    def test_flask_blueprint_creation(self):
        """Test Flask blueprint creation"""
        from src.qmoney_payments.integrations.flask.app import QMoneyExtension, create_qmoney_blueprint
        
        app = Flask(__name__)
        app.config['QMONEY_API_KEY'] = 'sk_test_flask'
        
        qmoney_ext = QMoneyExtension(app)
        blueprint = create_qmoney_blueprint(qmoney_ext)
        
        assert blueprint.name == 'qmoney'
        assert blueprint.url_prefix == '/qmoney'
        
        # Check that routes are registered
        route_names = [rule.rule for rule in blueprint.deferred_functions if hasattr(rule, 'rule')]
        assert any('/payments' in str(route) for route in blueprint.deferred_functions)

    @patch('src.qmoney_payments.integrations.flask.app.QMoneyClient')
    def test_flask_webhook_handler_valid(self, mock_client_class):
        """Test Flask webhook handler with valid signature"""
        from src.qmoney_payments.integrations.flask.app import QMoneyExtension
        from flask import Flask
        
        # Mock client
        mock_client = MagicMock()
        mock_client.webhooks.verify_signature.return_value = True
        mock_client.webhooks.parse_event.return_value = MagicMock(type='payment.succeeded')
        mock_client_class.return_value = mock_client
        
        app = Flask(__name__)
        app.config['QMONEY_API_KEY'] = 'sk_test_flask'
        app.config['QMONEY_WEBHOOK_SECRET'] = 'test_secret'
        
        qmoney_ext = QMoneyExtension(app)
        
        with app.test_request_context(
            method='POST',
            data='{"type": "payment.succeeded"}',
            headers={'X-QMoney-Signature': 'valid_signature'}
        ):
            result = qmoney_ext.handle_webhook(app.request)
            
            assert result[0]['status'] == 'success'
            assert result[0]['handled_event'] == 'payment.succeeded'

    @patch('src.qmoney_payments.integrations.flask.app.QMoneyClient')
    def test_flask_webhook_handler_invalid_signature(self, mock_client_class):
        """Test Flask webhook handler with invalid signature"""
        from src.qmoney_payments.integrations.flask.app import QMoneyExtension
        from flask import Flask
        
        # Mock client
        mock_client = MagicMock()
        mock_client.webhooks.verify_signature.return_value = False
        mock_client_class.return_value = mock_client
        
        app = Flask(__name__)
        app.config['QMONEY_API_KEY'] = 'sk_test_flask'
        app.config['QMONEY_WEBHOOK_SECRET'] = 'test_secret'
        
        qmoney_ext = QMoneyExtension(app)
        
        with app.test_request_context(
            method='POST',
            data='{"type": "payment.succeeded"}',
            headers={'X-QMoney-Signature': 'invalid_signature'}
        ):
            result = qmoney_ext.handle_webhook(app.request)
            
            assert result[0]['error'] == 'Invalid signature'
            assert result[1] == 400

    def test_flask_extension_attribute_delegation(self):
        """Test that Flask extension delegates attributes to client"""
        from src.qmoney_payments.integrations.flask.app import QMoneyExtension
        from flask import Flask
        
        app = Flask(__name__)
        app.config['QMONEY_API_KEY'] = 'sk_test_flask'
        
        qmoney_ext = QMoneyExtension(app)
        
        # Should delegate to client
        assert hasattr(qmoney_ext, 'payments')
        assert hasattr(qmoney_ext, 'invoices')
        assert hasattr(qmoney_ext, 'webhooks')
        
        # Should raise AttributeError for non-existent attributes
        with pytest.raises(AttributeError):
            _ = qmoney_ext.non_existent_attribute


class TestFlaskAppIntegration:
    """Test complete Flask app integration"""
    
    def test_flask_app_with_qmoney(self):
        """Test Flask app with QMoney integration"""
        from src.qmoney_payments.integrations.flask.app import QMoneyExtension, create_qmoney_blueprint
        from flask import Flask, jsonify
        
        app = Flask(__name__)
        app.config['QMONEY_API_KEY'] = 'sk_test_flask'
        app.config['QMONEY_ENVIRONMENT'] = 'sandbox'
        
        # Initialize extension
        qmoney_ext = QMoneyExtension(app)
        
        # Create blueprint
        blueprint = create_qmoney_blueprint(qmoney_ext)
        app.register_blueprint(blueprint)
        
        # Test route registration
        client = app.test_client()
        
        # Test that routes exist
        rules = [rule.rule for rule in app.url_map.iter_rules()]
        assert any('/qmoney/payments' in rule for rule in rules)
        assert any('/qmoney/webhooks' in rule for rule in rules)

    @patch('src.qmoney_payments.integrations.flask.app.QMoneyClient')
    def test_flask_blueprint_routes(self, mock_client_class):
        """Test Flask blueprint routes"""
        from src.qmoney_payments.integrations.flask.app import QMoneyExtension, create_qmoney_blueprint
        from flask import Flask
        
        # Mock client
        mock_client = MagicMock()
        mock_payment = MagicMock()
        mock_payment.id = 'pay_123'
        mock_payment.status = 'pending'
        mock_payment.amount = 1000.0
        mock_payment.currency = 'RUB'
        mock_client.payments.create.return_value = mock_payment
        mock_client.payments.get.return_value = mock_payment
        mock_client_class.return_value = mock_client
        
        app = Flask(__name__)
        app.config['QMONEY_API_KEY'] = 'sk_test_flask'
        
        qmoney_ext = QMoneyExtension(app)
        blueprint = create_qmoney_blueprint(qmoney_ext)
        app.register_blueprint(blueprint)
        
        client = app.test_client()
        
        # Test create payment route
        response = client.post('/qmoney/payments', json={
            'amount': 1000.0,
            'currency': 'RUB',
            'order_id': 'order_123'
        })
        
        assert response.status_code == 200
        assert response.json['payment_id'] == 'pay_123'
        
        # Test get payment route
        response = client.get('/qmoney/payments/pay_123')
        
        assert response.status_code == 200
        assert response.json['payment_id'] == 'pay_123'