"""
Django models example using QMoney Payments mixins
"""

from django.db import models
from django.core.validators import MinValueValidator
from qmoney_payments.integrations.django.models import QMoneyPaymentMixin, QMoneyInvoiceMixin


class Customer(models.Model):
    """Customer model"""
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    first_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'customers'
        verbose_name = 'Customer'
        verbose_name_plural = 'Customers'
    
    def __str__(self):
        return self.email
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()


class Product(models.Model):
    """Product model"""
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    currency = models.CharField(max_length=3, default='RUB')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'products'
        verbose_name = 'Product'
        verbose_name_plural = 'Products'
    
    def __str__(self):
        return self.name


class Order(QMoneyPaymentMixin):
    """Order model with QMoney payment integration"""
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='orders')
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    currency = models.CharField(max_length=3, default='RUB')
    description = models.TextField(blank=True)
    
    # Order status
    STATUS_CHOICES = [
        ('created', 'Created'),
        ('pending_payment', 'Pending Payment'),
        ('paid', 'Paid'),
        ('failed', 'Failed'),
        ('canceled', 'Canceled'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='created')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'orders'
        verbose_name = 'Order'
        verbose_name_plural = 'Orders'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Order #{self.id} - {self.customer.email}"
    
    def get_payment_data(self):
        """Override to provide payment data for QMoney"""
        return {
            'amount': float(self.total_amount),
            'currency': self.currency,
            'order_id': str(self.id),
            'description': self.description or f"Order #{self.id}",
            'metadata': {
                'customer_id': self.customer.id,
                'customer_email': self.customer.email,
            }
        }
    
    def create_payment(self):
        """Create QMoney payment for this order"""
        try:
            payment = super().create_qmoney_payment()
            self.status = 'pending_payment'
            self.save()
            return payment
        except Exception as e:
            # Log error and update order status
            self.status = 'failed'
            self.save()
            raise e
    
    def handle_payment_success(self):
        """Handle successful payment"""
        self.status = 'paid'
        self.save()
        
        # Additional business logic
        self.send_confirmation_email()
        self.update_inventory()
    
    def handle_payment_failure(self):
        """Handle failed payment"""
        self.status = 'failed'
        self.save()
        
        # Notify customer
        self.send_failure_notification()
    
    def send_confirmation_email(self):
        """Send order confirmation email"""
        # Implementation would go here
        pass
    
    def send_failure_notification(self):
        """Send payment failure notification"""
        # Implementation would go here
        pass
    
    def update_inventory(self):
        """Update inventory after successful payment"""
        # Implementation would go here
        pass


class OrderItem(models.Model):
    """Order item model"""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    
    class Meta:
        db_table = 'order_items'
        verbose_name = 'Order Item'
        verbose_name_plural = 'Order Items'
    
    def __str__(self):
        return f"{self.product.name} x {self.quantity}"
    
    @property
    def total_price(self):
        return self.unit_price * self.quantity


class Invoice(QMoneyInvoiceMixin):
    """Invoice model with QMoney invoice integration"""
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='invoices')
    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    currency = models.CharField(max_length=3, default='RUB')
    description = models.TextField(blank=True)
    
    # Invoice status
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('sent', 'Sent'),
        ('paid', 'Paid'),
        ('overdue', 'Overdue'),
        ('canceled', 'Canceled'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    
    due_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'invoices'
        verbose_name = 'Invoice'
        verbose_name_plural = 'Invoices'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Invoice #{self.id} - {self.customer.email}"
    
    def get_invoice_data(self):
        """Override to provide invoice data for QMoney"""
        return {
            'amount': float(self.amount),
            'currency': self.currency,
            'order_id': str(self.id),
            'customer_email': self.customer.email,
            'description': self.description or f"Invoice #{self.id}",
            'expires_in_hours': 72,  # 3 days
            'metadata': {
                'customer_id': self.customer.id,
                'due_date': self.due_date.isoformat(),
            }
        }
    
    def create_invoice(self):
        """Create QMoney invoice"""
        try:
            invoice = super().create_qmoney_invoice()
            self.status = 'sent'
            self.save()
            return invoice
        except Exception as e:
            # Log error
            raise e
    
    def mark_as_paid(self):
        """Mark invoice as paid"""
        self.status = 'paid'
        self.save()
        
        # Additional business logic
        self.send_payment_receipt()
    
    def send_payment_receipt(self):
        """Send payment receipt"""
        # Implementation would go here
        pass
    
    def check_expiry(self):
        """Check if invoice is overdue"""
        from django.utils import timezone
        if timezone.now().date() > self.due_date and self.status == 'sent':
            self.status = 'overdue'
            self.save()
            return True
        return False