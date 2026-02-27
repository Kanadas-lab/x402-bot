---
name: x402-bot
description: "Integrate X402 HTTP-native payments into Telegram bots, Discord bots, and AI agents. Use when: (1) user wants to monetize a bot with crypto payments, (2) adding pay-per-use or subscription to a Telegram/Discord bot, (3) implementing X402 protocol for any HTTP service, (4) user mentions X402, micropayments, USDC, bot payments, or API monetization with crypto."
---

# x402-bot Skill

Makes it trivial to add X402 payment gating to any bot. No money held by you — pure SDK tooling. Payments go direct on-chain.

## Quick Start

### 1. Scaffold a bot (fastest path)
```bash
python scripts/scaffold.py --type telegram --price 0.01 --wallet 0xYOUR_WALLET --output my_bot.py
```
Then: `pip install x402-bot python-telegram-bot` and set `BOT_TOKEN`.

### 2. Manual integration
```python
from x402_bot import X402Config, x402_required

config = X402Config(
    price_usdc=0.01,
    pay_to="0xYourWalletAddress",
    network="base-mainnet",
)

@x402_required(config, payment_store=paid_users)
async def premium_handler(update, context):
    await update.message.reply_text("You're in!")
```

## Key Files

| File | Purpose |
|------|---------|
| `x402_bot/core.py` | `X402Config`, `verify_payment()`, `build_payment_instructions()` |
| `x402_bot/telegram.py` | `@x402_required` decorator, `mark_user_paid()` |
| `assets/templates/telegram-bot-template.py` | Full working Telegram bot — copy and run |
| `scripts/scaffold.py` | CLI to generate customized bot from template |
| `references/x402-protocol.md` | Protocol concepts, flow, JSON schemas |

## Protocol Reference

Read `references/x402-protocol.md` when you need:
- X402 flow details (402 response format, X-PAYMENT header schema)
- Network/asset addresses (Base, Solana, USDC addresses)
- Facilitator verify API spec

## Common Tasks

**Add X402 to existing Telegram bot:**
1. `pip install x402-bot`
2. Create `X402Config` with your wallet + price
3. Add `payment_store = {}` at module level
4. Decorate handlers with `@x402_required(config, payment_store=payment_store)`
5. Add `/verify` command using `mark_user_paid()`

**Change price or network:**
Edit `X402Config(price_usdc=..., network="base-sepolia")` — testnet for dev.

**Production payment verification:**
Replace the demo `/verify` handler with real on-chain tx lookup (BaseScan API or facilitator webhook). See template comments.

**Install as Python package:**
```bash
pip install x402-bot   # from PyPI (once published)
# OR from source:
pip install -e /path/to/x402-bot-skill
```

## Architecture Notes

- Telegram bots can't receive HTTP headers, so X402 is simulated: bot sends payment instructions, user pays on-chain, user provides tx hash, bot verifies via `/verify`
- `payment_store` is in-memory by default — use Redis/DB for persistence across restarts
- The Coinbase Facilitator (`https://x402.org/facilitator`) is free to use
- For testnet: use `network="base-sepolia"` with test USDC
