# X402 Protocol Reference

## What is X402?

X402 is an open standard (by Coinbase) for internet-native micropayments built on HTTP. It uses the long-dormant HTTP 402 "Payment Required" status code to enable instant, frictionless payments between clients and servers — optimized for AI agents and API monetization.

No accounts. No API keys. No minimums. Just pay and get access.

## The Three Roles

| Role | Description |
|------|-------------|
| **Client** | The entity making the HTTP request (AI agent, bot, user wallet) |
| **Resource Server** | The API/service requiring payment (your bot) |
| **Facilitator** | Verifies and settles payments on behalf of resource server |

Coinbase's public Facilitator: `https://x402.org/facilitator`

## Payment Flow (Step by Step)

```
1. Client → Resource Server: GET /premium-endpoint
2. Resource Server → Client: HTTP 402 Payment Required
   {
     "x402Version": 1,
     "accepts": [{
       "scheme": "exact",
       "network": "base-mainnet",
       "maxAmountRequired": "10000",   ← in USDC base units (6 decimals)
       "resource": "https://api.example.com/premium-endpoint",
       "description": "Premium content access",
       "mimeType": "application/json",
       "payTo": "0xYourWalletAddress",
       "maxTimeoutSeconds": 300,
       "asset": "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913",  ← USDC on Base
       "extra": {}
     }]
   }

3. Client: signs and submits payment transaction on-chain

4. Client → Resource Server: GET /premium-endpoint
   Header: X-PAYMENT: <base64-encoded payment proof>

5. Resource Server → Facilitator: POST /verify
   { "payment": "<X-PAYMENT value>", "payload": { ...402 response... } }

6. Facilitator → Resource Server: { "isValid": true, "txHash": "0x..." }

7. Resource Server → Client: 200 OK + response body
```

## Key Data Formats

### 402 Response Body
```json
{
  "x402Version": 1,
  "accepts": [{
    "scheme": "exact",
    "network": "base-mainnet",
    "maxAmountRequired": "10000",
    "resource": "https://example.com/endpoint",
    "description": "Access description",
    "mimeType": "application/json",
    "payTo": "0xWALLET_ADDRESS",
    "maxTimeoutSeconds": 300,
    "asset": "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913",
    "extra": {}
  }]
}
```

### X-PAYMENT Header (base64 encoded JSON)
```json
{
  "x402Version": 1,
  "scheme": "exact",
  "network": "base-mainnet",
  "payload": {
    "signature": "0x...",
    "authorization": {
      "from": "0xCLIENT_ADDRESS",
      "to": "0xWALLET_ADDRESS",
      "value": "10000",
      "validAfter": "0",
      "validBefore": "1735689600",
      "nonce": "0x..."
    }
  }
}
```

### Facilitator Verify Request
```
POST https://x402.org/facilitator/verify
Content-Type: application/json

{
  "payment": "<X-PAYMENT header value>",
  "payload": { <full 402 response body> }
}
```

### Facilitator Verify Response
```json
{ "isValid": true }
```
or
```json
{ "isValid": false, "invalidReason": "Payment amount insufficient" }
```

## Networks & Assets

| Network | ID | USDC Address |
|---------|-----|-------------|
| Base Mainnet | `base-mainnet` | `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913` |
| Base Sepolia (testnet) | `base-sepolia` | `0x036CbD53842c5426634e7929541eC2318f3dCF7e` |
| Solana Mainnet | `solana-mainnet` | USDC mint address |

## Amount Encoding

USDC has 6 decimal places:
- `0.01 USDC` = `"10000"` (string, base units)
- `1.00 USDC` = `"1000000"`
- `0.001 USDC` = `"1000"`

## Bot Integration Pattern

For bots (non-HTTP context like Telegram), X402 is simulated:
1. User sends a command to the bot
2. Bot checks if user has a registered wallet + valid payment
3. Bot sends payment instructions (wallet address, amount, network)
4. User pays on-chain (via their wallet app)
5. Bot detects payment (webhook or polling the facilitator)
6. Bot grants access / sends premium content

See `assets/templates/telegram-bot-template.py` for working example.

## Resources

- Official site: https://x402.org
- GitHub: https://github.com/coinbase/x402
- Docs: https://docs.x402.org
- Facilitator: https://x402.org/facilitator
- Ecosystem: https://x402.org/ecosystem
