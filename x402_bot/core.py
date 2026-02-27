"""
Core X402 payment verification logic.
Calls Coinbase Facilitator to verify on-chain payments.
"""
import base64
import json
from dataclasses import dataclass, field
from typing import Optional

import httpx


# USDC on Base Mainnet
USDC_BASE_MAINNET = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"
USDC_BASE_SEPOLIA = "0x036CbD53842c5426634e7929541eC2318f3dCF7e"

NETWORK_ASSETS = {
    "base-mainnet": USDC_BASE_MAINNET,
    "base-sepolia": USDC_BASE_SEPOLIA,
}


@dataclass
class X402Config:
    """Configuration for X402 payment gating."""
    price_usdc: float = 0.01
    network: str = "base-mainnet"
    pay_to: str = ""                    # Your wallet address (receiver)
    facilitator_url: str = "https://x402.org/facilitator"
    description: str = "Pay to access this content"
    resource: str = "https://example.com/resource"
    timeout_seconds: int = 300
    extra: dict = field(default_factory=dict)

    @property
    def amount_base_units(self) -> str:
        """Convert USDC float to base units (6 decimals) as string."""
        return str(int(self.price_usdc * 1_000_000))

    @property
    def asset_address(self) -> str:
        return NETWORK_ASSETS.get(self.network, USDC_BASE_MAINNET)

    def to_402_body(self) -> dict:
        """Generate the HTTP 402 response body."""
        return {
            "x402Version": 1,
            "accepts": [{
                "scheme": "exact",
                "network": self.network,
                "maxAmountRequired": self.amount_base_units,
                "resource": self.resource,
                "description": self.description,
                "mimeType": "application/json",
                "payTo": self.pay_to,
                "maxTimeoutSeconds": self.timeout_seconds,
                "asset": self.asset_address,
                "extra": self.extra,
            }]
        }


class PaymentVerificationError(Exception):
    """Raised when payment verification fails."""
    pass


async def verify_payment(
    payment_header: str,
    config: X402Config,
    timeout: float = 10.0,
) -> bool:
    """
    Verify an X402 payment via the Facilitator.

    Args:
        payment_header: The raw value of the X-PAYMENT header (base64 JSON)
        config: X402Config with payment requirements
        timeout: HTTP timeout in seconds

    Returns:
        True if payment is valid

    Raises:
        PaymentVerificationError: if facilitator returns invalid or errors
    """
    if not payment_header:
        return False

    payload = config.to_402_body()
    verify_url = f"{config.facilitator_url.rstrip('/')}/verify"

    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            resp = await client.post(
                verify_url,
                json={
                    "payment": payment_header,
                    "payload": payload,
                },
                headers={"Content-Type": "application/json"},
            )
            resp.raise_for_status()
            data = resp.json()
            is_valid = data.get("isValid", False)
            if not is_valid:
                reason = data.get("invalidReason", "unknown")
                raise PaymentVerificationError(f"Payment invalid: {reason}")
            return True

    except httpx.TimeoutException:
        raise PaymentVerificationError("Facilitator timeout")
    except httpx.HTTPStatusError as e:
        raise PaymentVerificationError(f"Facilitator HTTP error: {e.response.status_code}")


def decode_payment_header(payment_header: str) -> Optional[dict]:
    """Decode base64-encoded X-PAYMENT header to dict."""
    try:
        decoded = base64.b64decode(payment_header + "==").decode("utf-8")
        return json.loads(decoded)
    except Exception:
        return None


def build_payment_instructions(config: X402Config) -> str:
    """
    Build human-readable payment instructions for non-HTTP bots (Telegram/Discord).
    """
    return (
        f"💳 **Payment Required**\n\n"
        f"Amount: **{config.price_usdc} USDC**\n"
        f"Network: **{config.network}**\n"
        f"Pay to: `{config.pay_to}`\n\n"
        f"Send exactly {config.price_usdc} USDC on {config.network} to the address above.\n"
        f"After payment, send your transaction hash to verify access."
    )
