"""
Django views example using QMoney Payments
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import Order, Invoice, Customer, Product
from .serializers import (
    OrderSerializer, 
    InvoiceSerializer, 
    CustomerSerializer, 
    ProductSerializer,
    CreateOrderSerializer,
    CreateInvoiceSerializer,
)


class CustomerViewSet(viewsets.ModelViewSet):
    """Customer viewset"""
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer


class ProductViewSet(viewsets.ModelViewSet):
    """Product viewset"""
    queryset = Product.objects.all()
    serializer_class = ProductSerializer


class OrderViewSet(viewsets.ModelViewSet):
    """Order viewset with QMoney payment integration"""
    queryset = Order.objects.all()
    
    def get_serializer_class(self):
        if self.action == 'create':
            return CreateOrderSerializer
        return OrderSerializer
    
    def create(self, request, *args, **kwargs):
        """Create order and payment"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            order = serializer.save()
            
            # Create QMoney payment
            payment = order.create_payment()
            
            return Response({
                'order_id': order.id,
                'payment_id': payment.id,
                'status': payment.status,
                'message': 'Order created successfully. Payment is pending.'
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def create_payment(self, request, pk=None):
        """Create payment for existing order"""
        order = self.get_object()
        
        try:
            payment = order.create_payment()
            
            return Response({
                'payment_id': payment.id,
                'status': payment.status,
                'message': 'Payment created successfully'
            })
            
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['get'])
    def payment_status(self, request, pk=None):
        """Get payment status for order"""
        order = self.get_object()
        
        if not order.qmoney_payment_id:
            return Response({
                'error': 'No payment associated with this order'
            }, status=status.HTTP_404_NOT_FOUND)
        
        try:
            payment = order.refresh_payment_status()
            
            return Response({
                'payment_id': payment.id,
                'status': payment.status,
                'order_status': order.status
            })
            
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def refund(self, request, pk=None):
        """Create refund for order"""
        order = self.get_object()
        
        if not order.qmoney_payment_id:
            return Response({
                'error': 'No payment associated with this order'
            }, status=status.HTTP_404_NOT_FOUND)
        
        amount = request.data.get('amount')
        reason = request.data.get('reason', '')
        
        try:
            from qmoney_payments.integrations.django import get_qmoney_client
            client = get_qmoney_client()
            
            refund = client.refunds.create(
                payment_id=order.qmoney_payment_id,
                amount=float(amount) if amount else None,
                reason=reason
            )
            
            return Response({
                'refund_id': refund.id,
                'status': refund.status,
                'amount': refund.amount,
                'message': 'Refund created successfully'
            })
            
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)


class InvoiceViewSet(viewsets.ModelViewSet):
    """Invoice viewset with QMoney invoice integration"""
    queryset = Invoice.objects.all()
    
    def get_serializer_class(self):
        if self.action == 'create':
            return CreateInvoiceSerializer
        return InvoiceSerializer
    
    def create(self, request, *args, **kwargs):
        """Create invoice"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            invoice = serializer.save()
            
            # Create QMoney invoice
            qmoney_invoice = invoice.create_invoice()
            
            return Response({
                'invoice_id': invoice.id,
                'qmoney_invoice_id': qmoney_invoice.id,
                'payment_url': qmoney_invoice.payment_url,
                'status': qmoney_invoice.status,
                'message': 'Invoice created successfully'
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def send_invoice(self, request, pk=None):
        """Send invoice to customer"""
        invoice = self.get_object()
        
        try:
            qmoney_invoice = invoice.create_invoice()
            
            # Here you would typically send the invoice via email
            # For now, we just return the payment URL
            
            return Response({
                'invoice_id': invoice.id,
                'payment_url': qmoney_invoice.payment_url,
                'message': 'Invoice sent successfully'
            })
            
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def mark_paid(self, request, pk=None):
        """Mark invoice as paid (for webhook handling)"""
        invoice = self.get_object()
        invoice.mark_as_paid()
        
        return Response({
            'message': 'Invoice marked as paid'
        })


class WebhookViewSet(viewsets.ViewSet):
    """Webhook handling viewset"""
    
    @action(detail=False, methods=['post'])
    def qmoney(self, request):
        """Handle QMoney webhooks"""
        from qmoney_payments.integrations.django import django_webhook_view
        return django_webhook_view(request)