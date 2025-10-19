import pytest
import asyncio
from unittest.mock import patch, AsyncMock, MagicMock
from fastapi.testclient import TestClient


class TestFastAPIIntegration:
    """Test FastAPI integration"""

    def test_fastapi_integration_initialization(self):
        """Test FastAPI integration initialization"""
        from src.qmoney_payments.integrations.fastapi.main import QMoneyFastAPI
        
        fastapi_integration = QMoneyFastAPI()
        
        assert fastapi_integration.app is None
        assert fastapi_integration.client_config is None

    @patch('src.qmoney_payments.integrations.fastapi.main.FastAPI')
    def test_fastapi_init_app(self, mock_fastapi):
        """Test FastAPI integration init_app method"""
        from src.qmoney_payments.integrations.fastapi.main import QMoneyFastAPI
        
        mock_app = MagicMock()
        fastapi_integration = QMoneyFastAPI()
        
        fastapi_integration.init_app(mock_app, api_key='sk_test_fastapi')
        
        assert fastapi_integration.app == mock_app
        assert fastapi_integration.client_config is not None
        assert fastapi_integration.client_config.api_key == 'sk_test_fastapi'

    def test_fastapi_dependencies(self):
        """Test FastAPI dependencies"""
        from src.qmoney_payments.integrations.fastapi.dependencies import (
            get_async_client, get_sync_client, get_webhook_secret, verify_webhook_signature
        )
        
        # Test webhook secret dependency
        with patch.dict('os.environ', {'QMONEY_WEBHOOK_SECRET': 'test_secret'}):
            secret = get_webhook_secret()
            assert secret == 'test_secret'
        
        # Test webhook secret dependency missing
        with patch.dict('os.environ', {}, clear=True):
            with pytest.raises(Exception):  # Should raise HTTPException
                get_webhook_secret()

    @pytest.mark.asyncio
    async def test_get_async_client_dependency(self):
        """Test async client dependency"""
        from src.qmoney_payments.integrations.fastapi.dependencies import get_async_client
        
        with patch.dict('os.environ', {
            'QMONEY_API_KEY': 'sk_test_fastapi',
            'QMONEY_ENVIRONMENT': 'sandbox'
        }):
            async for client in get_async_client():
                assert client is not None
                assert client.config.api_key == 'sk_test_fastapi'

    def test_fastapi_app_creation(self):
        """Test FastAPI app creation"""
        from src.qmoney_payments.integrations.fastapi.main import create_fastapi_app
        
        app = create_fastapi_app()
        
        assert app.title == "QMoney Payments API"
        assert app.version == "1.0.0"
        
        # Check that routes are registered
        routes = [route.path for route in app.routes]
        assert any('/api/v1/qmoney' in route.path for route in routes)
        assert any('/api/v1/webhooks' in route.path for route in routes)

    @patch('src.qmoney_payments.integrations.fastapi.main.AsyncQMoneyClient')
    def test_fastapi_payment_handler(self, mock_client_class):
        """Test FastAPI payment handler"""
        from src.qmoney_payments.integrations.fastapi.main import (
            create_payment_handler, PaymentCreateRequest
        )
        from src.qmoney_payments.integrations.fastapi.dependencies import get_async_client
        
        # Mock async client
        mock_client = AsyncMock()
        mock_payment = MagicMock()
        mock_payment.id = 'pay_123'
        mock_payment.status = 'pending'
        mock_payment.amount = 1000.0
        mock_payment.currency = 'RUB'
        mock_payment.order_id = 'order_123'
        mock_payment.description = 'Test payment'
        mock_client.payments.create.return_value = mock_payment
        mock_client_class.return_value = mock_client
        
        # Create test request
        payment_data = PaymentCreateRequest(
            amount=1000.0,
            currency='RUB',
            order_id='order_123',
            description='Test payment'
        )
        
        # Test handler
        async def test_handler():
            async for client in get_async_client():
                response = await create_payment_handler(payment_data, client)
                return response
        
        # Run test
        response = asyncio.run(test_handler())
        
        assert response.payment_id == 'pay_123'
        assert response.status == 'pending'
        assert response.amount == 1000.0
        assert response.currency == 'RUB'

    @patch('src.qmoney_payments.integrations.fastapi.main.AsyncQMoneyClient')
    def test_fastapi_invoice_handler(self, mock_client_class):
        """Test FastAPI invoice handler"""
        from src.qmoney_payments.integrations.fastapi.main import (
            create_invoice_handler, InvoiceCreateRequest
        )
        from src.qmoney_payments.integrations.fastapi.dependencies import get_async_client
        
        # Mock async client
        mock_client = AsyncMock()
        mock_invoice = MagicMock()
        mock_invoice.id = 'inv_123'
        mock_invoice.payment_url = 'https://pay.qmoney.com/inv_123'
        mock_invoice.status = 'pending'
        mock_invoice.amount = 1500.0
        mock_invoice.currency = 'USD'
        mock_invoice.order_id = 'order_123'
        mock_invoice.expires_at = None
        mock_client.invoices.create.return_value = mock_invoice
        mock_client_class.return_value = mock_client
        
        # Create test request
        invoice_data = InvoiceCreateRequest(
            amount=1500.0,
            currency='USD',
            order_id='order_123',
            customer_email='test@example.com',
            description='Test invoice'
        )
        
        # Test handler
        async def test_handler():
            async for client in get_async_client():
                response = await create_invoice_handler(invoice_data, client)
                return response
        
        # Run test
        response = asyncio.run(test_handler())
        
        assert response.invoice_id == 'inv_123'
        assert response.payment_url == 'https://pay.qmoney.com/inv_123'
        assert response.status == 'pending'
        assert response.amount == 1500.0


class TestFastAPIRouters:
    """Test FastAPI routers"""
    
    def test_fastapi_routers_exist(self):
        """Test that FastAPI routers exist"""
        from src.qmoney_payments.integrations.fastapi import routers
        
        assert hasattr(routers, 'payments_router')
        assert hasattr(routers, 'invoices_router')
        assert hasattr(routers, 'webhooks_router')
        
        # Check that routers have routes
        assert len(routers.payments_router.routes) > 0
        assert len(routers.invoices_router.routes) > 0
        assert len(routers.webhooks_router.routes) > 0

    @patch('src.qmoney_payments.integrations.fastapi.dependencies.get_async_client')
    def test_fastapi_payments_router(self, mock_get_client):
        """Test FastAPI payments router"""
        from src.qmoney_payments.integrations.fastapi.main import create_fastapi_app
        from src.qmoney_payments.integrations.fastapi.dependencies import get_async_client
        
        # Mock async client
        mock_client = AsyncMock()
        mock_payment = MagicMock()
        mock_payment.id = 'pay_123'
        mock_payment.status = 'pending'
        mock_payment.amount = 1000.0
        mock_payment.currency = 'RUB'
        mock_payment.order_id = 'order_123'
        mock_client.payments.create.return_value = mock_payment
        mock_get_client.return_value = mock_client
        
        app = create_fastapi_app()
        client = TestClient(app)
        
        # Test create payment endpoint
        response = client.post(
            "/api/v1/qmoney/payments",
            json={
                "amount": 1000.0,
                "currency": "RUB",
                "order_id": "order_123",
                "description": "Test payment"
            }
        )
        
        assert response.status_code == 200
        assert response.json()["payment_id"] == "pay_123"

    @patch('src.qmoney_payments.integrations.fastapi.dependencies.get_async_client')
    def test_fastapi_invoices_router(self, mock_get_client):
        """Test FastAPI invoices router"""
        from src.qmoney_payments.integrations.fastapi.main import create_fastapi_app
        from src.qmoney_payments.integrations.fastapi.dependencies import get_async_client
        
        # Mock async client
        mock_client = AsyncMock()
        mock_invoice = MagicMock()
        mock_invoice.id = 'inv_123'
        mock_invoice.payment_url = 'https://pay.qmoney.com/inv_123'
        mock_invoice.status = 'pending'
        mock_invoice.amount = 1500.0
        mock_invoice.currency = 'USD'
        mock_invoice.order_id = 'order_123'
        mock_client.invoices.create.return_value = mock_invoice
        mock_get_client.return_value = mock_client
        
        app = create_fastapi_app()
        client = TestClient(app)
        
        # Test create invoice endpoint
        response = client.post(
            "/api/v1/qmoney/invoices",
            json={
                "amount": 1500.0,
                "currency": "USD",
                "order_id": "order_123",
                "customer_email": "test@example.com",
                "description": "Test invoice"
            }
        )
        
        assert response.status_code == 200
        assert response.json()["invoice_id"] == "inv_123"
        assert "payment_url" in response.json()