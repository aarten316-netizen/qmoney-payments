import pytest
from unittest.mock import patch, MagicMock


class TestCeleryIntegration:
    """Test Celery integration"""

    def test_celery_app_creation(self):
        """Test Celery app creation"""
        from src.qmoney_payments.integrations.celery.tasks import create_celery_app
        
        celery_app = create_celery_app()
        
        assert celery_app.conf['task_serializer'] == 'json'
        assert celery_app.conf['timezone'] == 'Europe/Moscow'
        assert celery_app.conf['enable_utc'] is True

    def test_qmoney_task_base_class(self):
        """Test QMoney task base class"""
        from src.qmoney_payments.integrations.celery.tasks import QMoneyTask
        
        task = QMoneyTask()
        
        # Test client property
        with patch('src.qmoney_payments.integrations.celery.tasks.QMoneyClient') as mock_client:
            client = task.client
            assert client is not None
            mock_client.assert_called_once()

    def test_task_registration(self):
        """Test that tasks are registered with Celery"""
        from src.qmoney_payments.integrations.celery.tasks import create_celery_app
        
        celery_app = create_celery_app()
        
        # Check that tasks are registered
        task_names = list(celery_app.tasks.keys())
        assert any('create_payment_task' in name for name in task_names)
        assert any('create_invoice_task' in name for name in task_names)
        assert any('process_webhook_event_task' in name for name in task_names)

    @patch('src.qmoney_payments.integrations.celery.tasks.QMoneyTask._create_client')
    def test_create_payment_task(self, mock_create_client):
        """Test create payment Celery task"""
        from src.qmoney_payments.integrations.celery.tasks import create_celery_app
        
        # Mock client
        mock_client = MagicMock()
        mock_payment = MagicMock()
        mock_payment.id = 'pay_123'
        mock_payment.status = 'pending'
        mock_payment.amount = 1000.0
        mock_payment.currency = 'RUB'
        mock_payment.order_id = 'order_123'
        mock_client.payments.create.return_value = mock_payment
        mock_create_client.return_value = mock_client
        
        celery_app = create_celery_app()
        
        # Get the task
        task = celery_app.tasks['src.qmoney_payments.integrations.celery.tasks.create_payment_task']
        
        # Execute task
        result = task.apply(args=(1000.0, 'RUB', 'order_123')).get()
        
        assert result['payment_id'] == 'pay_123'
        assert result['status'] == 'pending'
        assert result['amount'] == 1000.0
        mock_client.payments.create.assert_called_once()

    @patch('src.qmoney_payments.integrations.celery.tasks.QMoneyTask._create_client')
    def test_create_invoice_task(self, mock_create_client):
        """Test create invoice Celery task"""
        from src.qmoney_payments.integrations.celery.tasks import create_celery_app
        
        # Mock client
        mock_client = MagicMock()
        mock_invoice = MagicMock()
        mock_invoice.id = 'inv_123'
        mock_invoice.payment_url = 'https://pay.qmoney.com/inv_123'
        mock_invoice.status = 'pending'
        mock_invoice.amount = 1500.0
        mock_invoice.currency = 'USD'
        mock_invoice.order_id = 'order_123'
        mock_invoice.expires_at = None
        mock_client.invoices.create.return_value = mock_invoice
        mock_create_client.return_value = mock_client
        
        celery_app = create_celery_app()
        
        # Get the task
        task = celery_app.tasks['src.qmoney_payments.integrations.celery.tasks.create_invoice_task']
        
        # Execute task
        result = task.apply(args=(1500.0, 'USD', 'order_123', 'test@example.com')).get()
        
        assert result['invoice_id'] == 'inv_123'
        assert result['payment_url'] == 'https://pay.qmoney.com/inv_123'
        assert result['status'] == 'pending'
        mock_client.invoices.create.assert_called_once()

    @patch('src.qmoney_payments.integrations.celery.tasks.QMoneyTask._create_client')
    def test_process_webhook_event_task(self, mock_create_client):
        """Test process webhook event Celery task"""
        from src.qmoney_payments.integrations.celery.tasks import create_celery_app
        
        # Mock client
        mock_client = MagicMock()
        mock_create_client.return_value = mock_client
        
        celery_app = create_celery_app()
        
        # Get the task
        task = celery_app.tasks['src.qmoney_payments.integrations.celery.tasks.process_webhook_event_task']
        
        # Test payment succeeded event
        event_data = {
            'type': 'payment.succeeded',
            'data': {
                'payment': {
                    'id': 'pay_123',
                    'order_id': 'order_123'
                }
            }
        }
        
        # Execute task
        result = task.apply(args=(event_data,)).get()
        
        assert result['action'] == 'payment_processed'
        assert result['order_id'] == 'order_123'

    @patch('src.qmoney_payments.integrations.celery.tasks.QMoneyTask._create_client')
    def test_process_webhook_payment_failed(self, mock_create_client):
        """Test process webhook event for failed payment"""
        from src.qmoney_payments.integrations.celery.tasks import create_celery_app
        
        # Mock client
        mock_client = MagicMock()
        mock_create_client.return_value = mock_client
        
        celery_app = create_celery_app()
        
        # Get the task
        task = celery_app.tasks['src.qmoney_payments.integrations.celery.tasks.process_webhook_event_task']
        
        # Test payment failed event
        event_data = {
            'type': 'payment.failed',
            'data': {
                'payment': {
                    'id': 'pay_123',
                    'order_id': 'order_123'
                }
            }
        }
        
        # Execute task
        result = task.apply(args=(event_data,)).get()
        
        assert result['action'] == 'payment_failed'
        assert result['order_id'] == 'order_123'

    @patch('src.qmoney_payments.integrations.celery.tasks.QMoneyTask._create_client')
    def test_process_webhook_invoice_paid(self, mock_create_client):
        """Test process webhook event for paid invoice"""
        from src.qmoney_payments.integrations.celery.tasks import create_celery_app
        
        # Mock client
        mock_client = MagicMock()
        mock_create_client.return_value = mock_client
        
        celery_app = create_celery_app()
        
        # Get the task
        task = celery_app.tasks['src.qmoney_payments.integrations.celery.tasks.process_webhook_event_task']
        
        # Test invoice paid event
        event_data = {
            'type': 'invoice.paid',
            'data': {
                'invoice': {
                    'id': 'inv_123',
                    'order_id': 'order_123',
                    'customer_email': 'test@example.com'
                }
            }
        }
        
        # Execute task
        result = task.apply(args=(event_data,)).get()
        
        assert result['action'] == 'invoice_paid'
        assert result['order_id'] == 'order_123'

    def test_pre_configured_celery_app(self):
        """Test pre-configured Celery app"""
        from src.qmoney_payments.integrations.celery.tasks import qmoney_celery
        
        assert qmoney_celery is not None
        assert hasattr(qmoney_celery, 'conf')
        assert hasattr(qmoney_celery, 'tasks')