from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
from ...client import QMoneyClient
from django.conf import settings


@csrf_exempt
@require_http_methods(["POST"])
def django_webhook_view(request):
    """
    Django view for handling QMoney webhooks
    
    Usage:
        # In urls.py
        from qmoney_payments.integrations.django import django_webhook_view
        
        urlpatterns = [
            path('webhooks/qmoney/', django_webhook_view, name='qmoney_webhook'),
        ]
    """
    # Get webhook secret from settings
    webhook_secret = getattr(settings, 'QMONEY_WEBHOOK_SECRET', None)
    if not webhook_secret:
        return JsonResponse({'error': 'Webhook secret not configured'}, status=500)
    
    # Get signature from headers
    signature = request.headers.get('X-QMoney-Signature')
    if not signature:
        return JsonResponse({'error': 'Missing signature'}, status=400)
    
    # Get payload
    try:
        payload = request.body.decode('utf-8')
    except UnicodeDecodeError:
        return JsonResponse({'error': 'Invalid payload encoding'}, status=400)
    
    # Verify signature
    client = QMoneyClient(api_key="dummy")  # API key not needed for verification
    if not client.webhooks.verify_signature(payload, signature, webhook_secret):
        return JsonResponse({'error': 'Invalid signature'}, status=400)
    
    # Parse event
    try:
        event_data = json.loads(payload)
        event = client.webhooks.parse_event(event_data)
        
        # Here you can handle different event types
        # For example:
        if event.type == 'payment.succeeded':
            # Handle successful payment
            payment_data = event.get_payment_data()
            # Your business logic here
            print(f"Payment {payment_data['id']} succeeded")
        
        return JsonResponse({'status': 'ok'})
        
    except Exception as e:
        return JsonResponse({'error': f'Error processing webhook: {str(e)}'}, status=500)