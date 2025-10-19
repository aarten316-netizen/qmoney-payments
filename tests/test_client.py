import pytest
import responses
from src.qmoney_payments import QMoneyClient
from src.qmoney_payments.exceptions import QMoneyAuthError, QMoneyAPIError, QMoneyConnectionError


class TestQMoneyClient:
    def test_client_initialization(self, config):
        client = QMoneyClient(config=config)
        
        assert client.config == config
        assert 'Authorization' in client.session.headers
        assert client.session.headers['Authorization'] == f'Bearer {config.api_key}'
    
    def test_client_with_api_key(self, api_key, base_url):
        client = QMoneyClient(api_key=api_key, base_url=base_url)
        
        assert client.config.api_key == api_key
        assert client.config.base_url == base_url
    
    @responses.activate
    def test_successful_request(self, client, sample_payment_data):
        responses.add(
            responses.GET,
            "https://api-sandbox.qmoney.com/v1/payments/pay_123",
            json=sample_payment_data,
            status=200
        )
        
        result = client._request('GET', '/payments/pay_123')
        assert result == sample_payment_data
    
    @responses.activate
    def test_auth_error(self, client):
        responses.add(
            responses.GET,
            "https://api-sandbox.qmoney.com/v1/payments/pay_123",
            json={"error": {"message": "Unauthorized", "code": "auth_error"}},
            status=401
        )
        
        with pytest.raises(QMoneyAuthError):
            client._request('GET', '/payments/pay_123')
    
    @responses.activate
    def test_api_error(self, client):
        responses.add(
            responses.GET,
            "https://api-sandbox.qmoney.com/v1/payments/pay_123",
            json={"error": {"message": "Not found", "code": "not_found"}},
            status=404
        )
        
        with pytest.raises(QMoneyAPIError):
            client._request('GET', '/payments/pay_123')
    
    def test_context_manager(self, config):
        with QMoneyClient(config=config) as client:
            assert client.session is not None
        
        # Session should be closed after context manager
        assert client.session.closed
    
    def test_api_modules_initialization(self, client):
        assert client.payments is not None
        assert client.invoices is not None
        assert client.refunds is not None
        assert client.webhooks is not None
        assert client.customers is not None
    
    @responses.activate
    def test_ping_success(self, client):
        responses.add(
            responses.GET,
            "https://api-sandbox.qmoney.com/v1/health",
            json={"status": "ok"},
            status=200
        )
        
        assert client.ping() is True
    
    @responses.activate
    def test_ping_failure(self, client):
        responses.add(
            responses.GET,
            "https://api-sandbox.qmoney.com/v1/health",
            status=500
        )
        
        assert client.ping() is False