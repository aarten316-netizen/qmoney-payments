import pytest
from src.qmoney_payments.utils.validators import (
    validate_amount, validate_currency, validate_email, validate_order_id, validate_phone
)
from src.qmoney_payments.utils.security import verify_webhook_signature, generate_nonce
from src.qmoney_payments.utils.helpers import format_amount, sanitize_dict, parse_datetime
from src.qmoney_payments.constants import Currency
from src.qmoney_payments.exceptions import QMoneyValidationError


class TestValidators:
    def test_validate_amount_valid(self):
        assert validate_amount(100) == 100.0
        assert validate_amount(50.5) == 50.5
        assert validate_amount("100") == 100.0
    
    def test_validate_amount_invalid(self):
        with pytest.raises(QMoneyValidationError):
            validate_amount(0)
        
        with pytest.raises(QMoneyValidationError):
            validate_amount(-100)
        
        with pytest.raises(QMoneyValidationError):
            validate_amount("invalid")
    
    def test_validate_currency_valid(self):
        assert validate_currency("RUB") == Currency.RUB
        assert validate_currency(Currency.USD) == Currency.USD
    
    def test_validate_currency_invalid(self):
        with pytest.raises(QMoneyValidationError):
            validate_currency("INVALID")
    
    def test_validate_email_valid(self):
        assert validate_email("test@example.com") == "test@example.com"
        assert validate_email("user.name+tag@domain.co.uk") == "user.name+tag@domain.co.uk"
    
    def test_validate_email_invalid(self):
        with pytest.raises(QMoneyValidationError):
            validate_email("invalid-email")
        
        with pytest.raises(QMoneyValidationError):
            validate_email("@domain.com")
    
    def test_validate_order_id_valid(self):
        assert validate_order_id("order_123") == "order_123"
        assert validate_order_id("  order_456  ") == "order_456"
    
    def test_validate_order_id_invalid(self):
        with pytest.raises(QMoneyValidationError):
            validate_order_id("")
        
        with pytest.raises(QMoneyValidationError):
            validate_order_id("   ")
    
    def test_validate_phone_valid(self):
        assert validate_phone("+79123456789") == "+79123456789"
        assert validate_phone("+1-800-123-4567") == "+18001234567"
    
    def test_validate_phone_invalid(self):
        with pytest.raises(QMoneyValidationError):
            validate_phone("79123456789")  # Missing +
        
        with pytest.raises(QMoneyValidationError):
            validate_phone("+123")  # Too short


class TestSecurity:
    def test_verify_webhook_signature(self):
        payload = '{"test": "data"}'
        secret = "test_secret"
        
        # Generate valid signature
        import hmac
        import hashlib
        expected_signature = hmac.new(
            secret.encode('utf-8'),
            payload.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        assert verify_webhook_signature(payload, expected_signature, secret) is True
        assert verify_webhook_signature(payload, "invalid_signature", secret) is False
    
    def test_generate_nonce(self):
        nonce1 = generate_nonce()
        nonce2 = generate_nonce()
        
        assert len(nonce1) == 32  # 16 bytes in hex
        assert nonce1 != nonce2


class TestHelpers:
    def test_format_amount(self):
        assert format_amount(1000.0, Currency.RUB) == "1000.00 ₽"
        assert format_amount(50.5, Currency.USD) == "50.50 $"
        assert format_amount(0.12345678, Currency.BTC) == "0.12345678 ₿"
    
    def test_sanitize_dict(self):
        data = {
            "name": "John",
            "age": None,
            "email": "test@example.com",
            "phone": None
        }
        
        sanitized = sanitize_dict(data)
        assert "name" in sanitized
        assert "email" in sanitized
        assert "age" not in sanitized
        assert "phone" not in sanitized
    
    def test_parse_datetime(self):
        # ISO format
        dt = parse_datetime("2024-01-15T10:30:00Z")
        assert dt is not None
        assert dt.year == 2024
        assert dt.month == 1
        assert dt.day == 15
        
        # Unix timestamp
        dt = parse_datetime(1705311000)
        assert dt is not None
        
        # Invalid format
        assert parse_datetime("invalid") is None
        assert parse_datetime(None) is None