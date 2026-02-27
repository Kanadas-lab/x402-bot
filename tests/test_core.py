"""Tests for x402_bot.core"""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from x402_bot.core import (
    X402Config, verify_payment, decode_payment_header,
    build_payment_instructions, PaymentVerificationError
)


def test_config_defaults():
    config = X402Config()
    assert config.price_usdc == 0.01
    assert config.network == "base-mainnet"
    assert config.facilitator_url == "https://x402.org/facilitator"


def test_config_custom():
    config = X402Config(price_usdc=0.05, network="base-sepolia", pay_to="0xABC")
    assert config.price_usdc == 0.05
    assert config.network == "base-sepolia"
    assert config.pay_to == "0xABC"


def test_amount_base_units():
    config = X402Config(price_usdc=0.01)
    assert config.amount_base_units == "10000"

    config2 = X402Config(price_usdc=1.0)
    assert config2.amount_base_units == "1000000"


def test_asset_address_base_mainnet():
    config = X402Config(network="base-mainnet")
    assert config.asset_address == "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"


def test_to_402_body():
    config = X402Config(price_usdc=0.01, pay_to="0xWALLET", network="base-mainnet")
    body = config.to_402_body()
    assert body["x402Version"] == 1
    assert len(body["accepts"]) == 1
    accept = body["accepts"][0]
    assert accept["maxAmountRequired"] == "10000"
    assert accept["payTo"] == "0xWALLET"
    assert accept["network"] == "base-mainnet"


@pytest.mark.asyncio
async def test_verify_payment_valid():
    config = X402Config(pay_to="0xWALLET")
    mock_response = MagicMock()
    mock_response.json.return_value = {"isValid": True}
    mock_response.raise_for_status = MagicMock()

    with patch("httpx.AsyncClient") as mock_client_cls:
        mock_client = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client.post = AsyncMock(return_value=mock_response)
        mock_client_cls.return_value = mock_client

        result = await verify_payment("fake_payment_header", config)
        assert result is True


@pytest.mark.asyncio
async def test_verify_payment_invalid():
    config = X402Config(pay_to="0xWALLET")
    mock_response = MagicMock()
    mock_response.json.return_value = {"isValid": False, "invalidReason": "Insufficient amount"}
    mock_response.raise_for_status = MagicMock()

    with patch("httpx.AsyncClient") as mock_client_cls:
        mock_client = AsyncMock()
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client.post = AsyncMock(return_value=mock_response)
        mock_client_cls.return_value = mock_client

        with pytest.raises(PaymentVerificationError, match="Insufficient amount"):
            await verify_payment("fake_header", config)


@pytest.mark.asyncio
async def test_verify_payment_empty_header():
    config = X402Config()
    result = await verify_payment("", config)
    assert result is False


def test_build_payment_instructions():
    config = X402Config(price_usdc=0.01, pay_to="0xABC123", network="base-mainnet")
    instructions = build_payment_instructions(config)
    assert "0.01 USDC" in instructions
    assert "0xABC123" in instructions
    assert "base-mainnet" in instructions
