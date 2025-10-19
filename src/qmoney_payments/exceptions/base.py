class QMoneyError(Exception):
    """Base exception for all QMoney errors"""
    
    def __init__(self, message: str, code: str = None, details: dict = None):
        self.message = message
        self.code = code
        self.details = details or {}
        super().__init__(self.message)
    
    def __str__(self):
        if self.code:
            return f"[{self.code}] {self.message}"
        return self.message
    
    def to_dict(self) -> dict:
        """Convert exception to dictionary"""
        return {
            "error": {
                "message": self.message,
                "code": self.code,
                "details": self.details
            }
        }