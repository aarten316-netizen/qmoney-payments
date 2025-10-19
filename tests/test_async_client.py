import pytest
import aiohttp
import asyncio
from unittest.mock import AsyncMock, patch
from src.qmoney_payments import AsyncQMoneyClient
from src.qmoney_payments.exceptions import QMoneyAuthError, QMoneyAPIError


class TestAsyncQMoneyClient:
    @pytest.mark.asyncio
    async def test_async_client_initialization(self, config):
        async with AsyncQMoneyClient(config=config) as client:
            assert client.config == config
            assert client.session is not None
            assert not client.session.closed
    
    @pytest.mark.asyncio
    async def test_async_context_manager(self, config):
        async with AsyncQMoneyClient(config=config) as client:
            assert client.session is not None
        
        # Session should be closed after context manager
        assert client.session.closed
    
    @pytest.mark.asyncio
    async def test_async_api_modules_initialization(self, config):
        async with AsyncQMoneyClient(config=config) as client:
            assert client.payments is not None
            assert client.invoices is not None
            assert client.refunds is not None
            assert client.webhooks is not None
            assert client.customers is not None
    
    @pytest.mark.asyncio
    async def test_async_ping_success(self, async_client):
        with patch('aiohttp.ClientSession._request') as mock_request:
            mock_response = AsyncMock()
            mock_response.status = 200
            mock_response.json.return_value = {"status": "ok"}
            mock_request.return_value.__aenter__.return_value = mock_response
            
            result = await async_client.ping()
            assert result is True
    
    @pytest.mark.asyncio
    async def test_async_ping_failure(self, async_client):
        with patch('aiohttp.ClientSession._request') as mock_request:
            mock_response = AsyncMock()
            mock_response.status = 500
            mock_request.return_value.__aenter__.return_value = mock_response
            
            result = await async_client.ping()
            assert result is False