import pytest
import responses
import os
from django.test import TestCase
from django.conf import settings
from unittest.mock import patch, MagicMock

# Configure Django settings for tests
if not settings.configured:
    settings.configure(
        DEBUG=True,
        DATABASES={
            'default': {
                'ENGINE': 'django.db.backends.sqlite3',
                'NAME': ':memory:',
            }
        },
        INSTALLED_APPS=[
            'django.contrib.contenttypes',
            'django.contrib.auth',
        ],
        SECRET_KEY='test-secret-key',
        QMONEY_API_KEY='sk_test_django',
        QMONEY_ENVIRONMENT='sandbox',
        QMONEY_WEBHOOK_SECRET='whsec_test',
    )


class TestDjangoIntegration(TestCase):
    """Test Django integration"""

    def setUp(self):
        from src.qmoney_payments.integrations.django.settings import get_django_config, validate_django_config
        from src.qmoney_payments.integrations.django.client import get_qmoney_client
        self.get_django_config = get_django_config
        self.validate_django_config = validate_django_config
        self.get_qmoney_client = get_qmoney_client

    def test_get_django_config(self):
        """Test getting configuration from Django settings"""
        config = self.get_django_config()
        
        self.assertEqual(config['api_key'], 'sk_test_django')
        self.assertEqual(config['environment'], 'sandbox')
        self.assertEqual(config['webhook_secret'], 'whsec_test')
        self.assertEqual(config['timeout'], 30)

    def test_validate_django_config_valid(self):
        """Test validating valid Django configuration"""
        # Should not raise an exception
        config = self.validate_django_config()
        self.assertIsNotNone(config)

    def test_validate_django_config_missing_api_key(self):
        """Test validating configuration with missing API key"""
        with patch.object(settings, 'QMONEY_API_KEY', None):
            with self.assertRaises(ValueError) as context:
                self.validate_django_config()
            
            self.assertIn('QMONEY_API_KEY must be set', str(context.exception))

    @responses.activate
    def test_get_qmoney_client(self):
        """Test getting QMoney client from Django integration"""
        responses.add(
            responses.GET,
            "https://api-sandbox.qmoney.com/v1/health",
            json={"status": "ok"},
            status=200
        )
        
        client = self.get_qmoney_client()
        
        # Test that client works
        self.assertTrue(client.ping())
        self.assertEqual(client.config.api_key, 'sk_test_django')

    def test_django_webhook_view_missing_signature(self):
        """Test Django webhook view with missing signature"""
        from django.test import RequestFactory
        from src.qmoney_payments.integrations.django.webhooks import django_webhook_view
        
        factory = RequestFactory()
        request = factory.post('/webhooks/qmoney')
        
        response = django_webhook_view(request)
        
        self.assertEqual(response.status_code, 400)
        self.assertIn('Missing signature', response.json()['error'])

    @patch('src.qmoney_payments.integrations.django.webhooks.QMoneyClient')
    def test_django_webhook_view_invalid_signature(self, mock_client_class):
        """Test Django webhook view with invalid signature"""
        from django.test import RequestFactory
        from src.qmoney_payments.integrations.django.webhooks import django_webhook_view
        
        # Mock client
        mock_client = MagicMock()
        mock_client.webhooks.verify_signature.return_value = False
        mock_client_class.return_value = mock_client
        
        factory = RequestFactory()
        request = factory.post(
            '/webhooks/qmoney',
            data='{"test": "data"}',
            content_type='application/json',
            HTTP_X_QMONEY_SIGNATURE='invalid_signature'
        )
        
        with self.settings(QMONEY_WEBHOOK_SECRET='test_secret'):
            response = django_webhook_view(request)
        
        self.assertEqual(response.status_code, 400)
        self.assertIn('Invalid signature', response.json()['error'])

    @patch('src.qmoney_payments.integrations.django.webhooks.QMoneyClient')
    def test_django_webhook_view_valid(self, mock_client_class):
        """Test Django webhook view with valid signature"""
        from django.test import RequestFactory
        from src.qmoney_payments.integrations.django.webhooks import django_webhook_view
        
        # Mock client
        mock_client = MagicMock()
        mock_client.webhooks.verify_signature.return_value = True
        mock_client.webhooks.parse_event.return_value = MagicMock(
            type='payment.succeeded',
            get_payment_data=lambda: {'id': 'pay_123', 'order_id': 'order_123'}
        )
        mock_client_class.return_value = mock_client
        
        factory = RequestFactory()
        request = factory.post(
            '/webhooks/qmoney',
            data='{"type": "payment.succeeded", "data": {"payment": {"id": "pay_123"}}}',
            content_type='application/json',
            HTTP_X_QMONEY_SIGNATURE='valid_signature'
        )
        
        with self.settings(QMONEY_WEBHOOK_SECRET='test_secret'):
            response = django_webhook_view(request)
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['status'], 'ok')


class TestDjangoModels(TestCase):
    """Test Django model mixins"""
    
    def setUp(self):
        from src.qmoney_payments.integrations.django.models import QMoneyPaymentMixin, QMoneyInvoiceMixin
        from django.db import models
        
        # Create test model classes
        class TestPaymentModel(QMoneyPaymentMixin, models.Model):
            amount = models.DecimalField(max_digits=10, decimal_places=2)
            currency = models.CharField(max_length=3, default='RUB')
            description = models.TextField(blank=True)
            
            def get_payment_data(self):
                return {
                    'amount': float(self.amount),
                    'currency': self.currency,
                    'order_id': str(self.id),
                    'description': self.description
                }
            
            class Meta:
                app_label = 'test_app'
        
        class TestInvoiceModel(QMoneyInvoiceMixin, models.Model):
            amount = models.DecimalField(max_digits=10, decimal_places=2)
            currency = models.CharField(max_length=3, default='RUB')
            customer_email = models.EmailField()
            
            def get_invoice_data(self):
                return {
                    'amount': float(self.amount),
                    'currency': self.currency,
                    'order_id': str(self.id),
                    'customer_email': self.customer_email,
                    'description': f'Invoice for order {self.id}'
                }
            
            class Meta:
                app_label = 'test_app'
        
        self.TestPaymentModel = TestPaymentModel
        self.TestInvoiceModel = TestInvoiceModel

    @patch('src.qmoney_payments.integrations.django.client.get_qmoney_client')
    def test_payment_mixin_create_payment(self, mock_get_client):
        """Test creating payment through mixin"""
        # Mock client
        mock_client = MagicMock()
        mock_payment = MagicMock()
        mock_payment.id = 'pay_123'
        mock_payment.status = 'pending'
        mock_payment.created_at = '2024-01-15T10:30:00Z'
        mock_client.payments.create.return_value = mock_payment
        mock_get_client.return_value = mock_client
        
        # Create test instance
        instance = self.TestPaymentModel(
            id=1,
            amount=1000.0,
            currency='RUB',
            description='Test payment'
        )
        
        # Create payment
        payment = instance.create_qmoney_payment()
        
        # Verify payment was created
        mock_client.payments.create.assert_called_once()
        self.assertEqual(instance.qmoney_payment_id, 'pay_123')
        self.assertEqual(instance.qmoney_payment_status, 'pending')
        self.assertEqual(payment.id, 'pay_123')

    @patch('src.qmoney_payments.integrations.django.client.get_qmoney_client')
    def test_payment_mixin_refresh_status(self, mock_get_client):
        """Test refreshing payment status through mixin"""
        # Mock client
        mock_client = MagicMock()
        mock_payment = MagicMock()
        mock_payment.status = 'success'
        mock_payment.updated_at = '2024-01-15T10:35:00Z'
        mock_client.payments.get.return_value = mock_payment
        mock_get_client.return_value = mock_client
        
        # Create test instance with existing payment
        instance = self.TestPaymentModel(
            id=1,
            amount=1000.0,
            qmoney_payment_id='pay_123',
            qmoney_payment_status='pending'
        )
        
        # Refresh status
        payment = instance.refresh_payment_status()
        
        # Verify status was refreshed
        mock_client.payments.get.assert_called_once_with('pay_123')
        self.assertEqual(instance.qmoney_payment_status, 'success')
        self.assertEqual(payment.status, 'success')

    def test_payment_mixin_properties(self):
        """Test payment mixin properties"""
        instance = self.TestPaymentModel(
            qmoney_payment_status='success'
        )
        
        self.assertTrue(instance.is_payment_successful)
        self.assertFalse(instance.is_payment_pending)
        
        instance.qmoney_payment_status = 'pending'
        self.assertTrue(instance.is_payment_pending)
        
        instance.qmoney_payment_status = 'success'
        self.assertTrue(instance.can_create_refund())
        
        instance.qmoney_payment_status = 'refunded'
        self.assertTrue(instance.can_create_refund())

    @patch('src.qmoney_payments.integrations.django.client.get_qmoney_client')
    def test_invoice_mixin_create_invoice(self, mock_get_client):
        """Test creating invoice through mixin"""
        # Mock client
        mock_client = MagicMock()
        mock_invoice = MagicMock()
        mock_invoice.id = 'inv_123'
        mock_invoice.payment_url = 'https://pay.qmoney.com/inv_123'
        mock_invoice.created_at = '2024-01-15T10:30:00Z'
        mock_invoice.expires_at = '2024-01-18T10:30:00Z'
        mock_client.invoices.create.return_value = mock_invoice
        mock_get_client.return_value = mock_client
        
        # Create test instance
        instance = self.TestInvoiceModel(
            id=1,
            amount=1500.0,
            currency='USD',
            customer_email='test@example.com'
        )
        
        # Create invoice
        invoice = instance.create_qmoney_invoice()
        
        # Verify invoice was created
        mock_client.invoices.create.assert_called_once()
        self.assertEqual(instance.qmoney_invoice_id, 'inv_123')
        self.assertEqual(instance.qmoney_invoice_url, 'https://pay.qmoney.com/inv_123')
        self.assertEqual(invoice.id, 'inv_123')