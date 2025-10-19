"""
Dependencies for FastAPI integration
"""

from fastapi import Depends, HTTPException
from typing import AsyncGenerator
from ...client import AsyncQMoneyClient
from ...config import QMoneyConfig, Environment
import os


async def get_async_client() -> AsyncGenerator[AsyncQMoneyClient, None]:
    """
    Dependency to get async QMoney client
    """
    config = QMoneyConfig(
        api_key=os.getenv('QMONEY_API_KEY'),
        environment=Environment(os.getenv('QMONEY_ENVIRONMENT', 'production')),
        timeout=int(os.getenv('QMONEY_TIMEOUT', 30)),
        max_retries=int(os.getenv('QMONEY_MAX_RETRIES', 3)),
    )
    
    async with AsyncQMoneyClient(config=config) as client:
        try:
            yield client
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"QMoney client error: {e}")


async def get_sync_client():
    """
    Dependency to get sync QMoney client (for compatibility)
    """
    from ...client import QMoneyClient
    
    config = QMoneyConfig(
        api_key=os.getenv('QMONEY_API_KEY'),
        environment=Environment(os.getenv('QMONEY_ENVIRONMENT', 'production')),
    )
    
    client = QMoneyClient(config=config)
    try:
        yield client
    finally:
        client.close()


def get_webhook_secret() -> str:
    """
    Dependency to get webhook secret
    """
    secret = os.getenv('QMONEY_WEBHOOK_SECRET')
    if not secret:
        raise HTTPException(
            status_code=500, 
            detail="Webhook secret not configured"
        )
    return secret


def verify_webhook_signature(
    payload: str,
    signature: str,
    secret: str = Depends(get_webhook_secret)
) -> bool:
    """
    Dependency to verify webhook signature
    """
    from ...client import QMoneyClient
    
    # Create minimal client for verification
    client = QMoneyClient(api_key="dummy")
    return client.webhooks.verify_signature(payload, signature, secret)