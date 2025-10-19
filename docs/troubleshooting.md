# Troubleshooting

Решение распространенных проблем при работе с QMoney Payments Python клиентом.

## Ошибки аутентификации

### "Authentication failed"

**Проблема:** Неверный или отсутствующий API ключ.

**Решение:**
1. Проверьте правильность API ключа
2. Убедитесь, что ключ начинается с `sk_test_` (test) или `sk_live_` (production)
3. Проверьте переменные окружения:

```python
import os
print("API Key:", os.getenv('QMONEY_API_KEY'))