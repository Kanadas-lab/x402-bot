#!/usr/bin/env python3
"""
X402 Bot Scaffold Script
Generate a complete X402-enabled bot from a template.

Usage:
    python scripts/scaffold.py --type telegram --price 0.01 --network base-mainnet --wallet 0xABC --output my_bot.py
    python scripts/scaffold.py --type agent --price 0.001 --output agent_api.py
"""
import argparse
import os
import shutil
import sys
from pathlib import Path

TEMPLATES_DIR = Path(__file__).parent.parent / "assets" / "templates"

TEMPLATE_MAP = {
    "telegram": "telegram-bot-template.py",
}


def scaffold(bot_type: str, price: float, network: str, wallet: str, output: str) -> None:
    template_file = TEMPLATE_MAP.get(bot_type)
    if not template_file:
        print(f"❌ Unknown bot type: {bot_type}. Available: {list(TEMPLATE_MAP.keys())}")
        sys.exit(1)

    template_path = TEMPLATES_DIR / template_file
    if not template_path.exists():
        print(f"❌ Template not found: {template_path}")
        sys.exit(1)

    # Read template
    content = template_path.read_text(encoding="utf-8")

    # Substitute config values
    content = content.replace(
        'os.environ.get("WALLET_ADDRESS", "0xYourWalletAddressHere")',
        f'os.environ.get("WALLET_ADDRESS", "{wallet}")',
    )
    content = content.replace(
        'float(os.environ.get("PRICE_USDC", "0.01"))',
        f'float(os.environ.get("PRICE_USDC", "{price}"))',
    )
    content = content.replace(
        'os.environ.get("NETWORK", "base-mainnet")',
        f'os.environ.get("NETWORK", "{network}")',
    )

    # Write output
    output_path = Path(output)
    output_path.write_text(content, encoding="utf-8")

    print(f"✅ Scaffolded {bot_type} bot → {output}")
    print(f"   Price:   {price} USDC")
    print(f"   Network: {network}")
    print(f"   Wallet:  {wallet}")
    print(f"\nNext steps:")
    print(f"  1. pip install x402-bot python-telegram-bot")
    print(f"  2. export BOT_TOKEN=your_telegram_bot_token")
    print(f"  3. python {output}")


def main():
    parser = argparse.ArgumentParser(description="Scaffold an X402-enabled bot")
    parser.add_argument("--type", default="telegram", choices=list(TEMPLATE_MAP.keys()),
                        help="Bot type (default: telegram)")
    parser.add_argument("--price", type=float, default=0.01,
                        help="Price in USDC (default: 0.01)")
    parser.add_argument("--network", default="base-mainnet",
                        choices=["base-mainnet", "base-sepolia", "solana-mainnet"],
                        help="Payment network (default: base-mainnet)")
    parser.add_argument("--wallet", default="0xYourWalletAddressHere",
                        help="Your wallet address to receive payments")
    parser.add_argument("--output", default="my_x402_bot.py",
                        help="Output filename (default: my_x402_bot.py)")

    args = parser.parse_args()
    scaffold(args.type, args.price, args.network, args.wallet, args.output)


if __name__ == "__main__":
    main()
