import pytest
from datetime import datetime
from src.qmoney_payments.models.payment import Payment
from src.qmoney_payments.models.invoice import Invoice
from src.qmoney_payments.models.customer import Customer
from src.qmoney_payments.models.refund import Refund
from src.qmoney_payments.constants import PaymentStatus, Currency, PaymentMethod, RefundStatus


class TestPaymentModel:
    def test_payment_creation(self):
        payment = Payment(
            id="pay_123",
            amount=1000.0,
            currency=Currency.RUB,
            status=PaymentStatus.PENDING,
            order_id="order_123"
        )
        
        assert payment.id == "pay_123"
        assert payment.amount == 1000.0
        assert payment.currency == Currency.RUB
        assert payment.status == PaymentStatus.PENDING
        assert payment.order_id == "order_123"
        assert payment.is_pending() is True
        assert payment.is_successful() is False
        assert payment.is_failed() is False
    
    def test_payment_from_dict(self, sample_payment_data):
        payment = Payment.from_dict(sample_payment_data)
        
        assert payment.id == "pay_123456789"
        assert payment.amount == 1000.0
        assert payment.currency == Currency.RUB
        assert payment.status == PaymentStatus.PENDING
        assert payment.order_id == "order_123"
        assert payment.description == "Test payment"
        assert isinstance(payment.created_at, datetime)
    
    def test_payment_status_methods(self):
        payment_success = Payment(
            id="pay_1",
            amount=1000.0,
            currency=Currency.RUB,
            status=PaymentStatus.SUCCESS,
            order_id="order_1"
        )
        
        payment_failed = Payment(
            id="pay_2",
            amount=1000.0,
            currency=Currency.RUB,
            status=PaymentStatus.FAILED,
            order_id="order_2"
        )
        
        assert payment_success.is_successful() is True
        assert payment_failed.is_failed() is True
        assert payment_success.is_pending() is False
    
    def test_payment_validation(self):
        with pytest.raises(ValueError):
            Payment(
                id="pay_123",
                amount=0,  # Invalid amount
                currency=Currency.RUB,
                status=PaymentStatus.PENDING,
                order_id="order_123"
            )
        
        with pytest.raises(ValueError):
            Payment(
                id="pay_123",
                amount=1000.0,
                currency=Currency.RUB,
                status=PaymentStatus.PENDING,
                order_id=""  # Empty order ID
            )


class TestInvoiceModel:
    def test_invoice_creation(self):
        invoice = Invoice(
            id="inv_123",
            amount=1500.0,
            currency=Currency.USD,
            status=PaymentStatus.PENDING,
            order_id="order_456"
        )
        
        assert invoice.id == "inv_123"
        assert invoice.amount == 1500.0
        assert invoice.currency == Currency.USD
        assert invoice.status == PaymentStatus.PENDING
        assert invoice.order_id == "order_456"
    
    def test_invoice_from_dict(self, sample_invoice_data):
        invoice = Invoice.from_dict(sample_invoice_data)
        
        assert invoice.id == "inv_123456789"
        assert invoice.amount == 1500.0
        assert invoice.currency == Currency.USD
        assert invoice.status == PaymentStatus.PENDING
        assert invoice.order_id == "order_456"
        assert invoice.customer_email == "test@example.com"
        assert invoice.payment_url == "https://pay.qmoney.com/inv_123456789"
        assert isinstance(invoice.expires_at, datetime)
    
    def test_invoice_expiration(self):
        from datetime import timedelta
        
        # Not expired
        future_date = datetime.now() + timedelta(hours=1)
        invoice = Invoice(
            id="inv_1",
            amount=1000.0,
            currency=Currency.RUB,
            status=PaymentStatus.PENDING,
            order_id="order_1",
            expires_at=future_date
        )
        assert invoice.is_expired() is False
        
        # Expired
        past_date = datetime.now() - timedelta(hours=1)
        invoice_expired = Invoice(
            id="inv_2",
            amount=1000.0,
            currency=Currency.RUB,
            status=PaymentStatus.PENDING,
            order_id="order_2",
            expires_at=past_date
        )
        assert invoice_expired.is_expired() is True


class TestCustomerModel:
    def test_customer_creation(self):
        customer = Customer(
            id="cust_123",
            email="test@example.com"
        )
        
        assert customer.id == "cust_123"
        assert customer.email == "test@example.com"
        assert customer.full_name == ""
    
    def test_customer_from_dict(self, sample_customer_data):
        customer = Customer.from_dict(sample_customer_data)
        
        assert customer.id == "cust_123456789"
        assert customer.email == "customer@example.com"
        assert customer.phone == "+79123456789"
        assert customer.first_name == "Иван"
        assert customer.last_name == "Петров"
        assert customer.full_name == "Иван Петров"
    
    def test_customer_full_name(self):
        customer_with_names = Customer(
            id="cust_1",
            email="test@example.com",
            first_name="John",
            last_name="Doe"
        )
        assert customer_with_names.full_name == "John Doe"
        
        customer_no_last = Customer(
            id="cust_2",
            email="test@example.com",
            first_name="John"
        )
        assert customer_no_last.full_name == "John"
        
        customer_no_names = Customer(
            id="cust_3",
            email="test@example.com"
        )
        assert customer_no_names.full_name == ""
    
    def test_customer_validation(self):
        with pytest.raises(ValueError):
            Customer(
                id="cust_123",
                email="invalid-email"  # Invalid email
            )


class TestRefundModel:
    def test_refund_creation(self):
        refund = Refund(
            id="ref_123",
            payment_id="pay_123",
            amount=500.0,
            currency=Currency.RUB,
            status=RefundStatus.PENDING
        )
        
        assert refund.id == "ref_123"
        assert refund.payment_id == "pay_123"
        assert refund.amount == 500.0
        assert refund.currency == Currency.RUB
        assert refund.status == RefundStatus.PENDING
    
    def test_refund_from_dict(self, sample_refund_data):
        refund = Refund.from_dict(sample_refund_data)
        
        assert refund.id == "ref_123456789"
        assert refund.payment_id == "pay_123456789"
        assert refund.amount == 500.0
        assert refund.currency == Currency.RUB
        assert refund.status == RefundStatus.PENDING
        assert refund.reason == "Test refund"
        assert isinstance(refund.created_at, datetime)
    
    def test_refund_success_check(self):
        refund_success = Refund(
            id="ref_1",
            payment_id="pay_1",
            amount=500.0,
            currency=Currency.RUB,
            status=RefundStatus.SUCCESS
        )
        
        refund_pending = Refund(
            id="ref_2",
            payment_id="pay_2",
            amount=500.0,
            currency=Currency.RUB,
            status=RefundStatus.PENDING
        )
        
        assert refund_success.is_successful() is True
        assert refund_pending.is_successful() is False