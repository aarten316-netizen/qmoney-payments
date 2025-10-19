import pytest
import responses
import asyncio
from unittest.mock import Mock, AsyncMock
from src.qmoney_payments import QMoneyClient, AsyncQMoneyClient
from src.qmoney_payments.config import QMoneyConfig


@pytest.fixture
def api_key():
    return "sk_test_1234567890abcdef"


@pytest.fixture
def base_url():
    return "https://api-sandbox.qmoney.com/v1"


@pytest.fixture
def config(api_key, base_url):
    return QMoneyConfig(api_key=api_key, base_url=base_url)


@pytest.fixture
def client(config):
    return QMoneyClient(config=config)


@pytest.fixture
def async_client(config):
    return AsyncQMoneyClient(config=config)


@pytest.fixture
def mock_response():
    with responses.RequestsMock() as rsps:
        yield rsps


@pytest.fixture
def sample_payment_data():
    return {
        "id": "pay_123456789",
        "amount": 1000.0,
        "currency": "RUB",
        "status": "pending",
        "order_id": "order_123",
        "description": "Test payment",
        "payment_method": "card",
        "created_at": "2024-01-15T10:30:00Z",
        "updated_at": "2024-01-15T10:30:00Z",
        "metadata": {"key": "value"}
    }


@pytest.fixture
def sample_invoice_data():
    return {
        "id": "inv_123456789",
        "amount": 1500.0,
        "currency": "USD",
        "status": "pending",
        "order_id": "order_456",
        "description": "Test invoice",
        "customer_email": "test@example.com",
        "expires_at": "2024-01-16T10:30:00Z",
        "payment_url": "https://pay.qmoney.com/inv_123456789",
        "created_at": "2024-01-15T10:30:00Z",
        "metadata": {"key": "value"}
    }


@pytest.fixture
def sample_customer_data():
    return {
        "id": "cust_123456789",
        "email": "customer@example.com",
        "phone": "+79123456789",
        "first_name": "Иван",
        "last_name": "Петров",
        "created_at": "2024-01-15T10:30:00Z",
        "metadata": {"key": "value"}
    }


@pytest.fixture
def sample_refund_data():
    return {
        "id": "ref_123456789",
        "payment_id": "pay_123456789",
        "amount": 500.0,
        "currency": "RUB",
        "status": "pending",
        "reason": "Test refund",
        "created_at": "2024-01-15T10:30:00Z",
        "metadata": {"key": "value"}
    }


@pytest.fixture
def event_loop():
    """Create event loop for async tests"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()