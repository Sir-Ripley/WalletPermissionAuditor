# Wallet Permission Auditor

Audit a crypto wallet's token approvals **read-only** and revoke the
dangerous ones safely. Unlimited ERC-20 approvals let a spender contract
move your tokens at any time until revoked — this finds them.

```bash
python3 scripts/audit_allowances.py 0xYourAddress
python3 scripts/audit_allowances.py 0xYourAddress --chain base
```

Chains: ethereum, base, polygon, optimism, arbitrum. Checks major tokens
against well-known spenders (Uniswap, 1inch, 0x, Permit2) via public RPC.
No keys, no signing, nothing that can move funds. The owner revokes in
their own wallet and signs everything themselves.

Full workflow in [SKILL.md](SKILL.md) — an agent skill (Claude Code,
Codex, Cursor, Muse) and a human runbook.

License: Mozilla Public License 2.0. See [LICENSE](LICENSE).
