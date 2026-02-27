# PRD: x402-bot-skill

## Overview
An OpenClaw agent skill that makes it trivially easy for bot developers to integrate X402 payments into their bots (Telegram, Discord, AI agents). No money is held by us — we provide tooling only. Developers connect to Coinbase's Facilitator or their own.

## Problem
X402 (Coinbase's HTTP-native payment standard) is powerful but the SDK is generic HTTP. Bot developers (Telegram/Discord/AI agent builders) have no opinionated, ready-to-use integration. The gap between "I want to monetize my bot" and "working X402 payments" is too wide.

## Solution
1. **OpenClaw Skill** (`x402-bot`): AI agent skill with protocol knowledge, code templates, and a scaffolding script. When loaded, the AI can fully implement X402 for any bot in minutes.
2. **Python package** (`x402-bot` on PyPI): Lightweight decorator-based library for Telegram/Discord/AI agent payment gating.

## Target Users
- Telegram bot developers who want to charge per-use or subscription
- Discord bot developers adding premium commands
- AI agent builders who want pay-per-call APIs

## User Stories

### Epic 1: OpenClaw Skill Core
1. As a developer, I can load the `x402-bot` skill and ask the AI to "add X402 payments to my Telegram bot" and receive working, runnable code.
2. As a developer, the skill includes a reference doc on X402 protocol concepts (client, facilitator, resource server, 402 flow) so the AI explains the system correctly.
3. As a developer, the skill includes a scaffold script that generates a complete X402-enabled bot file given bot type (telegram/discord/agent) and price config.

### Epic 2: Python Package — Core Library
4. As a developer, I can `pip install x402-bot` and use a `@x402_required` decorator to gate any async function behind a payment.
5. As a developer, the library handles the full 402 flow: detect missing payment → return 402 with payment details → verify payment → grant access.
6. As a developer, I can configure price (USDC amount), network (base/solana), and facilitator URL in one config object.

### Epic 3: Telegram Bot Template
7. As a Telegram bot developer, the skill provides a complete working template: a bot that gates a `/premium` command behind X402 payment.
8. The template includes inline keyboard for payment instructions and wallet address display.

### Epic 4: Skill Packaging
9. As an OpenClaw user, I can install the skill from a `.skill` file and it works immediately.
10. The SKILL.md has clear frontmatter description so the AI knows exactly when to load it.

## Out of Scope (v1)
- Fiat settlement / offramp
- Discord template (v2)
- Dashboard UI
- Multi-tenant facilitator hosting

## Success Criteria
- Skill loads cleanly in OpenClaw
- Developer can go from zero to working X402 Telegram bot in < 30 min with AI help
- Python package installable and importable with zero errors
- All code tested and committed

## Tech Stack
- Python 3.10+
- python-telegram-bot (Telegram)
- httpx (async HTTP for X402 flow)
- Coinbase X402 Facilitator (https://x402.org/facilitator)
- Base network / USDC
