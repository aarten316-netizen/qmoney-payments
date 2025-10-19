"""
Celery tasks for QMoney Payments integration
"""

from celery import Celery, Task
from typing import Dict, Any, Optional
import logging
from ...client import QMoneyClient
from ...config import QMoneyConfig, Environment
from ...exceptions import QMoneyError

logger = logging.getLogger(__name__)


class QMoneyTask(Task):
    """
    Base Celery task for QMoney operations
    """
    
    _client: Optional[QMoneyClient] = None
    
    @property
    def client(self) -> QMoneyClient:
        """
        Get or create QMoney client
        """
        if self._client is None:
            self._client = self._create_client()
        return self._client
    
    def _create_client(self) -> QMoneyClient:
        """
        Create QMoney client from environment variables
        """
        import os
        
        config = QMoneyConfig(
            api_key=os.getenv('QMONEY_API_KEY'),
            environment=Environment(os.getenv('QMONEY_ENVIRONMENT', 'production')),
            timeout=int(os.getenv('QMONEY_TIMEOUT', 30)),
            max_retries=int(os.getenv('QMONEY_MAX_RETRIES', 3)),
        )
        
        return QMoneyClient(config=config)
    
    def parse_webhook_event(self, event_data: Dict[str, Any]):
        """
        Parse webhook event data
        """
        return self.client.webhooks.parse_event(event_data)


def create_celery_app() -> Celery:
    """
    Create Celery app with QMoney tasks
    """
    app = Celery('qmoney_payments')
    
    # Configuration
    app.conf.update(
        task_serializer='json',
        accept_content=['json'],
        result_serializer='json',
        timezone='Europe/Moscow',
        enable_utc=True,
    )
    
    # Register QMoney tasks
    register_qmoney_tasks(app)
    
    return app


def register_qmoney_tasks(celery_app: Celery):
    """
    Register QMoney tasks with Celery app
    """
    
    @celery_app.task(bind=True, base=QMoneyTask)
    def create_payment_task(
        self, 
        amount: float, 
        currency: str, 
        order_id: str, 
        **kwargs
    ) -> Dict[str, Any]:
        """
        Celery task to create payment
        """
        try:
            payment = self.client.payments.create(
                amount=amount,
                currency=currency,
                order_id=order_id,
                **kwargs
            )
            
            logger.info(f"Payment created: {payment.id} for order {order_id}")
            
            return {
                'payment_id': payment.id,
                'status': payment.status,
                'amount': payment.amount,
                'currency': payment.currency,
                'order_id': payment.order_id
            }
            
        except QMoneyError as e:
            logger.error(f"Payment creation failed for order {order_id}: {e}")
            # Retry after 1 minute
            raise self.retry(countdown=60, exc=e)
    
    @celery_app.task(bind=True, base=QMoneyTask)
    def create_invoice_task(
        self,
        amount: float,
        currency: str,
        order_id: str,
        customer_email: str,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Celery task to create invoice
        """
        try:
            invoice = self.client.invoices.create(
                amount=amount,
                currency=currency,
                order_id=order_id,
                customer_email=customer_email,
                **kwargs
            )
            
            logger.info(f"Invoice created: {invoice.id} for order {order_id}")
            
            return {
                'invoice_id': invoice.id,
                'payment_url': invoice.payment_url,
                'status': invoice.status,
                'amount': invoice.amount,
                'currency': invoice.currency,
                'order_id': invoice.order_id,
                'expires_at': invoice.expires_at.isoformat() if invoice.expires_at else None
            }
            
        except QMoneyError as e:
            logger.error(f"Invoice creation failed for order {order_id}: {e}")
            raise self.retry(countdown=60, exc=e)
    
    @celery_app.task(bind=True, base=QMoneyTask)
    def process_webhook_event_task(self, event_data: Dict[str, Any]):
        """
        Celery task to process webhook events
        """
        try:
            event = self.parse_webhook_event(event_data)
            
            logger.info(f"Processing webhook event: {event.type}")
            
            # Handle different event types
            if event.type == 'payment.succeeded':
                return self._handle_payment_succeeded(event)
            elif event.type == 'payment.failed':
                return self._handle_payment_failed(event)
            elif event.type == 'invoice.paid':
                return self._handle_invoice_paid(event)
            else:
                logger.warning(f"Unhandled webhook event type: {event.type}")
                return {'status': 'unhandled', 'event_type': event.type}
                
        except Exception as e:
            logger.error(f"Webhook processing failed: {e}")
            raise self.retry(countdown=30, exc=e)
    
    def _handle_payment_succeeded(self, event) -> Dict[str, Any]:
        """
        Handle payment succeeded event
        """
        payment_data = event.get_payment_data()
        order_id = payment_data['order_id']
        
        # Update order status in database
        # send_confirmation_email(order_id)
        # update_inventory(order_id)
        
        logger.info(f"Payment succeeded for order {order_id}")
        return {'action': 'payment_processed', 'order_id': order_id}
    
    def _handle_payment_failed(self, event) -> Dict[str, Any]:
        """
        Handle payment failed event
        """
        payment_data = event.get_payment_data()
        order_id = payment_data['order_id']
        
        # Notify customer
        # release_reserved_items(order_id)
        
        logger.warning(f"Payment failed for order {order_id}")
        return {'action': 'payment_failed', 'order_id': order_id}
    
    def _handle_invoice_paid(self, event) -> Dict[str, Any]:
        """
        Handle invoice paid event
        """
        invoice_data = event.get_invoice_data()
        order_id = invoice_data['order_id']
        
        # Activate service
        # send_access_email(invoice_data['customer_email'])
        
        logger.info(f"Invoice paid for order {order_id}")
        return {'action': 'invoice_paid', 'order_id': order_id}
    
    # Register tasks with Celery app
    celery_app.tasks.register(create_payment_task)
    celery_app.tasks.register(create_invoice_task)
    celery_app.tasks.register(process_webhook_event_task)
    
    return celery_app


# Pre-configured Celery app
qmoney_celery = create_celery_app()