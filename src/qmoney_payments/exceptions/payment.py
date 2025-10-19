from .base import QMoneyError


class QMoneyPaymentError(QMoneyError):
    """Payment processing error"""
    
    def __init__(self, message: str, payment_id: str = None, code: str = None, details: dict = None):
        super().__init__(message, code or "payment_error", details)
        self.payment_id = payment_id


class QMoneyRefundError(QMoneyError):
    """Refund processing error"""
    
    def __init__(self, message: str, refund_id: str = None, code: str = None, details: dict = None):
        super().__init__(message, code or "refund_error", details)
        self.refund_id = refund_id


class QMoneyInsufficientFundsError(QMoneyPaymentError):
    """Insufficient funds error"""
    
    def __init__(self, message: str = "Insufficient funds", payment_id: str = None, details: dict = None):
        super().__init__(message, payment_id, "insufficient_funds", details)


class QMoneyCardError(QMoneyPaymentError):
    """Card processing error"""
    
    def __init__(self, message: str = "Card error", payment_id: str = None, details: dict = None):
        super().__init__(message, payment_id, "card_error", details)