"""
Telegram bot integration for X402 payments.
Provides @x402_required decorator for python-telegram-bot handlers.
"""
# TODO (S4): implement x402_required decorator

from .core import X402Config

def x402_required(config: X402Config):
    """Decorator to gate a Telegram handler behind X402 payment. (stub)"""
    def decorator(func):
        async def wrapper(*args, **kwargs):
            raise NotImplementedError("Implement in S4")
        return wrapper
    return decorator
