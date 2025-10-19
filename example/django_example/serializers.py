"""
Django REST Framework serializers for QMoney Payments example
"""

from rest_framework import serializers
from .models import Customer, Product, Order, OrderItem, Invoice


class CustomerSerializer(serializers.ModelSerializer):
    """Customer serializer"""
    
    class Meta:
        model = Customer
        fields = ['id', 'email', 'phone', 'first_name', 'last_name', 'created_at']
        read_only_fields = ['id', 'created_at']


class ProductSerializer(serializers.ModelSerializer):
    """Product serializer"""
    
    class Meta:
        model = Product
        fields = ['id', 'name', 'description', 'price', 'currency', 'is_active', 'created_at']
        read_only_fields = ['id', 'created_at']


class OrderItemSerializer(serializers.ModelSerializer):
    """Order item serializer"""
    product_name = serializers.CharField(source='product.name', read_only=True)
    total_price = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    
    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'product_name', 'quantity', 'unit_price', 'total_price']
        read_only_fields = ['id', 'total_price']


class OrderSerializer(serializers.ModelSerializer):
    """Order serializer"""
    customer_email = serializers.EmailField(source='customer.email', read_only=True)
    items = OrderItemSerializer(many=True, read_only=True)
    payment_status = serializers.CharField(source='qmoney_payment_status', read_only=True)
    payment_id = serializers.CharField(source='qmoney_payment_id', read_only=True)
    
    class Meta:
        model = Order
        fields = [
            'id', 'customer', 'customer_email', 'total_amount', 'currency', 
            'description', 'status', 'payment_status', 'payment_id',
            'items', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'customer_email', 'payment_status', 'payment_id', 'created_at', 'updated_at']


class CreateOrderSerializer(serializers.ModelSerializer):
    """Serializer for creating orders"""
    items = OrderItemSerializer(many=True)
    
    class Meta:
        model = Order
        fields = ['customer', 'total_amount', 'currency', 'description', 'items']
    
    def create(self, validated_data):
        items_data = validated_data.pop('items')
        order = Order.objects.create(**validated_data)
        
        # Create order items
        for item_data in items_data:
            OrderItem.objects.create(order=order, **item_data)
        
        return order


class InvoiceSerializer(serializers.ModelSerializer):
    """Invoice serializer"""
    customer_email = serializers.EmailField(source='customer.email', read_only=True)
    invoice_url = serializers.URLField(source='qmoney_invoice_url', read_only=True)
    invoice_id = serializers.CharField(source='qmoney_invoice_id', read_only=True)
    
    class Meta:
        model = Invoice
        fields = [
            'id', 'customer', 'customer_email', 'amount', 'currency',
            'description', 'status', 'due_date', 'invoice_url', 'invoice_id',
            'created_at'
        ]
        read_only_fields = ['id', 'customer_email', 'invoice_url', 'invoice_id', 'created_at']


class CreateInvoiceSerializer(serializers.ModelSerializer):
    """Serializer for creating invoices"""
    
    class Meta:
        model = Invoice
        fields = ['customer', 'amount', 'currency', 'description', 'due_date']
    
    def validate_due_date(self, value):
        """Validate that due date is in the future"""
        from django.utils import timezone
        if value <= timezone.now().date():
            raise serializers.ValidationError("Due date must be in the future")
        return value