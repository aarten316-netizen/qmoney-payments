"""
Django views for QMoney Payments integration
"""

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .client import get_qmoney_client


@csrf_exempt
@require_http_methods(["POST"])
def create_payment_view(request):
    """
    Django view for creating payments
    """
    try:
        client = get_qmoney_client()
        
        # Get data from request
        amount = request.POST.get('amount')
        currency = request.POST.get('currency', 'RUB')
        order_id = request.POST.get('order_id')
        description = request.POST.get('description', '')
        
        if not all([amount, order_id]):
            return JsonResponse(
                {'error': 'Amount and order_id are required'}, 
                status=400
            )
        
        # Create payment
        payment = client.payments.create(
            amount=float(amount),
            currency=currency,
            order_id=order_id,
            description=description
        )
        
        return JsonResponse({
            'payment_id': payment.id,
            'status': payment.status,
            'amount': payment.amount,
            'currency': payment.currency
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@csrf_exempt
@require_http_methods(["GET"])
def payment_status_view(request, payment_id):
    """
    Django view for checking payment status
    """
    try:
        client = get_qmoney_client()
        payment = client.payments.get(payment_id)
        
        return JsonResponse({
            'payment_id': payment.id,
            'status': payment.status,
            'amount': payment.amount,
            'currency': payment.currency,
            'order_id': payment.order_id
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@csrf_exempt
@require_http_methods(["POST"])
def create_invoice_view(request):
    """
    Django view for creating invoices
    """
    try:
        client = get_qmoney_client()
        
        amount = request.POST.get('amount')
        currency = request.POST.get('currency', 'RUB')
        order_id = request.POST.get('order_id')
        customer_email = request.POST.get('customer_email')
        description = request.POST.get('description', '')
        
        if not all([amount, order_id, customer_email]):
            return JsonResponse(
                {'error': 'Amount, order_id and customer_email are required'}, 
                status=400
            )
        
        invoice = client.invoices.create(
            amount=float(amount),
            currency=currency,
            order_id=order_id,
            customer_email=customer_email,
            description=description,
            expires_in_hours=72
        )
        
        return JsonResponse({
            'invoice_id': invoice.id,
            'payment_url': invoice.payment_url,
            'status': invoice.status,
            'expires_at': invoice.expires_at.isoformat() if invoice.expires_at else None
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)