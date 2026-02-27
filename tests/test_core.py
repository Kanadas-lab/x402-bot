"""Tests for x402_bot.core (stubs, to be completed in S3)"""
import pytest
from x402_bot.core import X402Config

def test_config_defaults():
    config = X402Config()
    assert config.price_usdc == 0.01
    assert config.network == "base"
    assert "x402.org" in config.facilitator_url

def test_config_custom():
    config = X402Config(price_usdc=0.05, network="solana")
    assert config.price_usdc == 0.05
    assert config.network == "solana"
