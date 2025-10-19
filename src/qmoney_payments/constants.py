from enum import Enum


class Currency(str, Enum):
    """Supported currencies"""
    RUB = "RUB"
    USD = "USD"
    EUR = "EUR"
    BTC = "BTC"
    ETH = "ETH"
    USDT = "USDT"


class PaymentStatus(str, Enum):
    """Payment statuses"""
    PENDING = "pending"
    PROCESSING = "processing"
    SUCCESS = "success"
    FAILED = "failed"
    REFUNDED = "refunded"
    CANCELED = "canceled"


class PaymentMethod(str, Enum):
    """Payment methods"""
    CARD = "card"
    QIWI = "qiwi"
    YOOMONEY = "yoomoney"
    SBERBANK = "sberbank"
    TINKOFF = "tinkoff"
    BTC = "bitcoin"
    ETH = "ethereum"
    USDT = "usdt"


class RefundStatus(str, Enum):
    """Refund statuses"""
    PENDING = "pending"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELED = "canceled"


class WebhookEventType(str, Enum):
    """Webhook event types"""
    PAYMENT_SUCCEEDED = "payment.succeeded"
    PAYMENT_FAILED = "payment.failed"
    PAYMENT_REFUNDED = "payment.refunded"
    PAYMENT_CANCELED = "payment.canceled"
    INVOICE_CREATED = "invoice.created"
    INVOICE_PAID = "invoice.paid"
    INVOICE_EXPIRED = "invoice.expired"
    REFUND_SUCCEEDED = "refund.succeeded"
    REFUND_FAILED = "refund.failed"


class Environment(str, Enum):
    """API environments"""
    PRODUCTION = "production"
    SANDBOX = "sandbox"
    DEVELOPMENT = "development"