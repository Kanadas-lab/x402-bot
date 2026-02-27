"""
X402 Telegram Bot Template
===========================
A complete Telegram bot with X402 payment gating.

Setup:
    1. pip install x402-bot python-telegram-bot
    2. Copy this file and set your env vars
    3. python telegram-bot-template.py

Environment Variables:
    BOT_TOKEN      - Your Telegram bot token (from @BotFather)
    WALLET_ADDRESS - Your wallet address to receive USDC payments
    PRICE_USDC     - Price per access in USDC (default: 0.01)
    NETWORK        - Payment network (default: base-mainnet)

Commands:
    /start    - Welcome message (free)
    /premium  - Gated content (requires payment)
    /verify   - Verify payment by tx hash
    /status   - Check payment status
"""

import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    ContextTypes,
)
from x402_bot import X402Config, x402_required
from x402_bot.telegram import mark_user_paid, is_user_paid

# ── Config ────────────────────────────────────────────
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.environ["BOT_TOKEN"]
WALLET_ADDRESS = os.environ.get("WALLET_ADDRESS", "0xYourWalletAddressHere")
PRICE_USDC = float(os.environ.get("PRICE_USDC", "0.01"))
NETWORK = os.environ.get("NETWORK", "base-mainnet")

# ── X402 Setup ────────────────────────────────────────
payment_store: dict[int, bool] = {}  # user_id -> paid status (in-memory)

x402_config = X402Config(
    price_usdc=PRICE_USDC,
    pay_to=WALLET_ADDRESS,
    network=NETWORK,
    description="Premium bot access",
    resource="https://t.me/your_bot",
)

# ── Handlers ──────────────────────────────────────────

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Free welcome command."""
    user = update.effective_user
    keyboard = [
        [InlineKeyboardButton("🔑 Get Premium Access", callback_data="get_premium")],
        [InlineKeyboardButton("📊 Check My Status", callback_data="check_status")],
    ]
    markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        f"👋 Hello {user.first_name}!\n\n"
        f"I'm a bot with X402 payment gating.\n"
        f"Use /premium to access paid features.\n\n"
        f"💰 Price: **{PRICE_USDC} USDC** on {NETWORK}",
        reply_markup=markup,
        parse_mode="Markdown",
    )


@x402_required(x402_config, payment_store=payment_store)
async def premium(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Gated premium command.
    The @x402_required decorator checks payment_store[user_id].
    If not paid, it sends payment instructions automatically.
    If paid, this function runs.
    """
    await update.message.reply_text(
        "🎉 **Premium Content Unlocked!**\n\n"
        "Here's your exclusive content:\n"
        "• Secret insight #1\n"
        "• Secret insight #2\n"
        "• Access to premium data\n\n"
        "Thank you for your payment! 🙏",
        parse_mode="Markdown",
    )


async def verify(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Verify payment by transaction hash.

    In production, this should:
    1. Call your facilitator or on-chain to verify the tx
    2. Confirm the amount, recipient, and network match config
    3. Only then mark user as paid

    For demo purposes, we accept any non-empty tx hash.
    """
    user_id = update.effective_user.id

    if not context.args:
        await update.message.reply_text(
            "Usage: /verify <transaction_hash>\n\n"
            f"Example: /verify 0xabc123...",
        )
        return

    tx_hash = context.args[0]

    # ── PRODUCTION: Replace this block with real verification ──
    # import httpx
    # async with httpx.AsyncClient() as client:
    #     resp = await client.get(f"https://basescan.org/api?module=transaction&action=gettxreceiptstatus&txhash={tx_hash}")
    #     # Verify: to == WALLET_ADDRESS, value >= PRICE_USDC, status == 1
    # ──────────────────────────────────────────────────────────

    # Demo: accept any tx hash
    logger.info(f"Payment claimed by user {user_id}: {tx_hash}")
    mark_user_paid(payment_store, user_id)

    await update.message.reply_text(
        f"✅ **Payment Verified!**\n\n"
        f"TX: `{tx_hash[:20]}...`\n\n"
        f"You now have access to premium features.\n"
        f"Use /premium to access them!",
        parse_mode="Markdown",
    )


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Check current payment status."""
    user_id = update.effective_user.id
    paid = is_user_paid(payment_store, user_id)
    emoji = "✅" if paid else "❌"
    status_text = "PAID" if paid else "NOT PAID"
    await update.message.reply_text(
        f"{emoji} Payment Status: **{status_text}**\n\n"
        + ("Use /premium to access premium features." if paid
           else f"Send {PRICE_USDC} USDC to `{WALLET_ADDRESS}` on {NETWORK}\nThen use /verify <tx_hash>"),
        parse_mode="Markdown",
    )


async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle inline keyboard button presses."""
    query = update.callback_query
    await query.answer()

    if query.data == "get_premium":
        # Send payment instructions as button response
        await query.message.reply_text(
            f"💳 **Payment Instructions**\n\n"
            f"1. Send **{PRICE_USDC} USDC** on **{NETWORK}**\n"
            f"2. To address: `{WALLET_ADDRESS}`\n"
            f"3. After payment: `/verify <tx_hash>`\n\n"
            f"Then use /premium to access your content!",
            parse_mode="Markdown",
        )
    elif query.data == "check_status":
        user_id = query.from_user.id
        paid = is_user_paid(payment_store, user_id)
        await query.message.reply_text(
            f"{'✅ You have access!' if paid else '❌ Not paid yet. Use /premium to see payment instructions.'}"
        )


# ── Main ──────────────────────────────────────────────

def main() -> None:
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("premium", premium))
    app.add_handler(CommandHandler("verify", verify))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(CallbackQueryHandler(button_callback))

    logger.info(f"Bot started. Wallet: {WALLET_ADDRESS}, Price: {PRICE_USDC} USDC on {NETWORK}")
    app.run_polling()


if __name__ == "__main__":
    main()
