import pytest
import responses
from src.qmoney_payments.constants import Currency, PaymentMethod, PaymentStatus


class TestPaymentAPI:
    @responses.activate
    def test_create_payment(self, client, sample_payment_data):
        responses.add(
            responses.POST,
            "https://api-sandbox.qmoney.com/v1/payments",
            json=sample_payment_data,
            status=201
        )
        
        payment = client.payments.create(
            amount=1000.0,
            currency=Currency.RUB,
            order_id="order_123",
            description="Test payment"
        )
        
        assert payment.id == "pay_123456789"
        assert payment.amount == 1000.0
        assert payment.status == PaymentStatus.PENDING
    
    @responses.activate
    def test_get_payment(self, client, sample_payment_data):
        responses.add(
            responses.GET,
            "https://api-sandbox.qmoney.com/v1/payments/pay_123456789",
            json=sample_payment_data,
            status=200
        )
        
        payment = client.payments.get("pay_123456789")
        assert payment.id == "pay_123456789"
    
    @responses.activate
    def test_list_payments(self, client, sample_payment_data):
        responses.add(
            responses.GET,
            "https://api-sandbox.qmoney.com/v1/payments",
            json={"data": [sample_payment_data]},
            status=200
        )
        
        payments = client.payments.list(limit=10, offset=0)
        assert len(payments) == 1
        assert payments[0].id == "pay_123456789"
    
    @responses.activate
    def test_confirm_payment(self, client, sample_payment_data):
        sample_payment_data["status"] = "success"
        
        responses.add(
            responses.POST,
            "https://api-sandbox.qmoney.com/v1/payments/pay_123456789/confirm",
            json=sample_payment_data,
            status=200
        )
        
        payment = client.payments.confirm("pay_123456789")
        assert payment.status == PaymentStatus.SUCCESS
    
    @responses.activate
    def test_cancel_payment(self, client, sample_payment_data):
        sample_payment_data["status"] = "canceled"
        
        responses.add(
            responses.POST,
            "https://api-sandbox.qmoney.com/v1/payments/pay_123456789/cancel",
            json=sample_payment_data,
            status=200
        )
        
        payment = client.payments.cancel("pay_123456789")
        assert payment.status == PaymentStatus.CANCELED
    
    def test_create_payment_validation(self, client):
        with pytest.raises(ValueError):
            client.payments.create(
                amount=0,  # Invalid amount
                currency=Currency.RUB,
                order_id="order_123"
            )
        
        with pytest.raises(ValueError):
            client.payments.create(
                amount=1000.0,
                currency=Currency.RUB,
                order_id=""  # Empty order ID
            )