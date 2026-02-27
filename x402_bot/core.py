"""
Core X402 payment verification logic.
Calls Coinbase Facilitator to verify on-chain payments.
"""
# TODO (S3): implement verify_payment() and X402Config

from dataclasses import dataclass

@dataclass
class X402Config:
    """Configuration for X402 payment gating."""
    price_usdc: float = 0.01
    network: str = "base"
    facilitator_url: str = "https://x402.org/facilitator"
    description: str = "Pay to access this content"

async def verify_payment(payment_header: str, config: X402Config) -> bool:
    """Verify an X402 payment against the facilitator. (stub)"""
    raise NotImplementedError("Implement in S3")
