"""
Telegram bot integration for X402 payments.

Usage:
    from x402_bot import X402Config, x402_required

    config = X402Config(
        price_usdc=0.01,
        pay_to="0xYourWalletAddress",
        network="base-mainnet",
        description="Premium bot access",
    )

    @x402_required(config)
    async def premium_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text("Welcome, paying member!")
"""
import functools
from typing import Callable, Optional

from .core import X402Config, build_payment_instructions


def x402_required(config: X402Config, payment_store: Optional[dict] = None):
    """
    Decorator to gate a Telegram handler behind X402 payment.

    In a Telegram context, there's no HTTP header — payment is verified
    by checking a payment store (dict mapping user_id -> verified bool).

    For real payment detection, integrate with an on-chain listener or
    use the facilitator's webhook to update payment_store.

    Args:
        config: X402Config with payment details
        payment_store: dict mapping user_id (int) -> bool. If None, uses
                       module-level store (in-memory, resets on restart).

    Example:
        paid_users = {}
        config = X402Config(price_usdc=0.01, pay_to="0xABC")

        @x402_required(config, payment_store=paid_users)
        async def premium(update, context):
            await update.message.reply_text("You're in!")
    """
    _store = payment_store if payment_store is not None else {}

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def wrapper(update, context, *args, **kwargs):
            user_id = update.effective_user.id

            if _store.get(user_id):
                # User has paid — call original handler
                return await func(update, context, *args, **kwargs)

            # No payment — send instructions
            instructions = build_payment_instructions(config)
            await update.message.reply_text(
                f"🔒 This feature requires payment.\n\n{instructions}\n\n"
                f"After paying, use /verify <tx_hash> to confirm your payment.",
                parse_mode="Markdown",
            )
        return wrapper
    return decorator


def mark_user_paid(payment_store: dict, user_id: int) -> None:
    """Mark a user as having paid in the payment store."""
    payment_store[user_id] = True


def is_user_paid(payment_store: dict, user_id: int) -> bool:
    """Check if a user has paid."""
    return payment_store.get(user_id, False)
