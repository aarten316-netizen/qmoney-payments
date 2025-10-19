"""
Django models mixins for QMoney Payments integration
"""

from django.db import models
from django.core.exceptions import ValidationError
from .client import get_qmoney_client


class QMoneyPaymentMixin(models.Model):
    """
    Mixin for Django models that need payment functionality
    """
    
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        SUCCESS = 'success', 'Success'
        FAILED = 'failed', 'Failed'
        REFUNDED = 'refunded', 'Refunded'
        CANCELED = 'canceled', 'Canceled'
    
    qmoney_payment_id = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='QMoney Payment ID'
    )
    qmoney_payment_status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        verbose_name='Payment Status'
    )
    payment_created_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Payment Created'
    )
    payment_updated_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Payment Updated'
    )
    
    class Meta:
        abstract = True
    
    def create_qmoney_payment(self, **kwargs):
        """
        Create a QMoney payment for this instance
        """
        if self.qmoney_payment_id:
            raise ValidationError("Payment already exists for this instance")
        
        client = get_qmoney_client()
        
        # Get payment data from model
        payment_data = self.get_payment_data()
        payment_data.update(kwargs)
        
        # Create payment
        payment = client.payments.create(**payment_data)
        
        # Update model
        self.qmoney_payment_id = payment.id
        self.qmoney_payment_status = payment.status
        self.payment_created_at = payment.created_at
        self.save()
        
        return payment
    
    def refresh_payment_status(self):
        """
        Refresh payment status from QMoney API
        """
        if not self.qmoney_payment_id:
            raise ValidationError("No payment ID associated with this instance")
        
        client = get_qmoney_client()
        payment = client.payments.get(self.qmoney_payment_id)
        
        self.qmoney_payment_status = payment.status
        self.payment_updated_at = payment.updated_at
        self.save()
        
        return payment
    
    def get_payment_data(self):
        """
        Override this method to provide payment data
        Must return dict with: amount, currency, order_id, description
        """
        raise NotImplementedError("Subclasses must implement get_payment_data()")
    
    @property
    def is_payment_successful(self):
        """Check if payment was successful"""
        return self.qmoney_payment_status == self.Status.SUCCESS
    
    @property
    def is_payment_pending(self):
        """Check if payment is pending"""
        return self.qmoney_payment_status == self.Status.PENDING
    
    def can_create_refund(self):
        """Check if refund can be created"""
        return self.qmoney_payment_status in [self.Status.SUCCESS, self.Status.REFUNDED]


class QMoneyInvoiceMixin(models.Model):
    """
    Mixin for Django models that need invoice functionality
    """
    
    qmoney_invoice_id = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='QMoney Invoice ID'
    )
    qmoney_invoice_url = models.URLField(
        blank=True,
        verbose_name='Invoice URL'
    )
    invoice_created_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Invoice Created'
    )
    invoice_expires_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Invoice Expires'
    )
    
    class Meta:
        abstract = True
    
    def create_qmoney_invoice(self, **kwargs):
        """
        Create a QMoney invoice for this instance
        """
        if self.qmoney_invoice_id:
            raise ValidationError("Invoice already exists for this instance")
        
        client = get_qmoney_client()
        
        # Get invoice data from model
        invoice_data = self.get_invoice_data()
        invoice_data.update(kwargs)
        
        # Create invoice
        invoice = client.invoices.create(**invoice_data)
        
        # Update model
        self.qmoney_invoice_id = invoice.id
        self.qmoney_invoice_url = invoice.payment_url
        self.invoice_created_at = invoice.created_at
        self.invoice_expires_at = invoice.expires_at
        self.save()
        
        return invoice
    
    def get_invoice_data(self):
        """
        Override this method to provide invoice data
        Must return dict with: amount, currency, order_id, customer_email, description
        """
        raise NotImplementedError("Subclasses must implement get_invoice_data()")
    
    @property
    def is_invoice_expired(self):
        """Check if invoice is expired"""
        from django.utils import timezone
        if not self.invoice_expires_at:
            return False
        return timezone.now() > self.invoice_expires_at