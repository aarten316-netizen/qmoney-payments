# API Reference

Полная документация по API QMoney Payments Python клиента.

## QMoneyClient

Основной синхронный клиент.

### Инициализация

```python
from qmoney_payments import QMoneyClient

client = QMoneyClient(
    api_key: str,
    base_url: Optional[str] = None,
    timeout: int = 30,
    max_retries: int = 3,
    environment: str = "production"
)