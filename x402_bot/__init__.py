"""
x402-bot: X402 payment integration for bots (Telegram, Discord, AI agents)
"""
from .core import X402Config, verify_payment
from .telegram import x402_required

__version__ = "0.1.0"
__all__ = ["X402Config", "verify_payment", "x402_required"]
