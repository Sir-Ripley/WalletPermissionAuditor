---
name: wallet-permission-auditor
description: Audit a crypto wallet's token approvals read-only and revoke the dangerous ones safely. Use when a user wants to check unlimited approvals, clean up spender permissions, or verify a wallet after using DEXes and bridges.
version: 1.0
---

# Wallet Permission Auditor

Every DEX swap usually leaves behind an ERC-20 approval. Unlimited
approvals mean that spender contract can move that token from the wallet
at any time, forever, until revoked. If the spender is ever exploited or
was a lookalike, the balance goes with it. This skill audits approvals
read-only and walks the owner through revoking safely.

## Safety rules (never break these)

- Never ask for a private key, seed phrase, or wallet password. Ever.
  An audit needs only the public address.
- Read-only first. The agent never signs or submits transactions. The
  owner revokes in their own wallet and signs everything themselves.
- Never send the user to a revoke site from a link in a message, email,
  or search ad. Lookalike revoke sites drain wallets. Type known domains
  manually or revoke directly in the wallet app.
- Test on a testnet or with a small balance first when teaching revokes.

## Step 1 - Audit (read-only)

```bash
python3 scripts/audit_allowances.py 0xYourAddress
python3 scripts/audit_allowances.py 0xYourAddress --chain base
```

Chains: ethereum, base, polygon, optimism, arbitrum. The script checks
major tokens (USDC, USDT, DAI, WETH) against well-known spenders
(Uniswap routers, 1inch, 0x, Permit2) via public RPC `eth_call` -
no keys, no signing, nothing that can move funds. It flags UNLIMITED
approvals, shows current balances beside them (an unlimited approval on
an empty token is lower risk than on a funded one), and exits 1 when
findings exist.

Extend coverage by editing the TOKENS/SPENDERS tables in the script:
add the token and spender contract addresses for the protocols the
owner actually uses. Verify every address against the protocol's own
docs before trusting it - a wrong spender address audits nothing.

## Step 2 - Triage findings with the owner

For each approval, decide together:

- **Revoke now**: unlimited approval, funded token, protocol no longer
  used, or spender the owner does not recognize.
- **Cap instead**: protocol used regularly - revoke, then re-approve a
  capped amount at next use, or use Permit2-style expiring permits.
- **Leave**: capped, small, actively used, recognized spender.

Unrecognized spender + unlimited + funded = treat as urgent. Also check
NFT approvals (`setApprovalForAll`) in the wallet or a block explorer:
one call can hand over an entire collection.

## Step 3 - Revoke (owner signs)

The owner revokes in their own wallet: token contract `approve(spender, 0)`,
or the wallet app's approvals manager if it has one. Gas costs a few
cents on L2s, more on mainnet - batch revokes when gas is cheap, but do
not delay an urgent one for gas.

Spam-token warning: unsolicited tokens in the wallet are often bait.
Do not approve, swap, or visit sites printed in their names. Burning or
hiding spam is optional; interacting with it is the risk. Any burn is
irreversible and needs an explicit confirmation screen.

## Step 4 - Verify and prevent recurrence

- Re-run the audit: revoked approvals must read zero.
- Going forward: prefer capped approvals, revoke after one-off protocol
  use, keep a hot wallet small and a cold wallet approval-free, and
  re-audit monthly or after any new protocol.
- Price checks: value balances only from canonical token contracts.
  Symbol-matched pricing on lookalike tokens invents fake dollars;
  zero-liquidity pairs cannot price a balance honestly.

## What this does not do

It does not recover stolen funds, reverse transactions, or audit every
token ever approved - only the tokens and spenders in its tables, which
the owner extends. A clean result means no allowances to *checked*
spenders, not a guarantee about unchecked ones.

## Platform compatibility

macOS, Windows, and Linux. The bundled script is Python 3 standard
library only - no pip installs. On Windows use `python` or `py -3`
instead of `python3`, and quote paths with spaces. Git for Windows
provides the `git` command the scanner needs.

## Package completeness

Everything this skill needs is bundled in the package: SKILL.md, the
script under `scripts/`, and a smoke test under `tests/` you can run
before first use (`python3 tests/test_smoke.py`). No code is downloaded
from outside the package. If a bundled file is missing, stop and report
the incomplete package instead of fetching a substitute.

This skill is read-only information, not financial advice. Verify spender addresses against protocol docs before revoking.

## Agent and device compatibility

- **Agents:** plain Markdown instructions + Python scripts, so any agent
  that can read files and run shell commands can use this skill (Muse,
  Muse Code, Gemini CLI, Antigravity, Codex-style agents, or a human in
  a terminal). No vendor-specific tool calls are required.
- **Devices/OS:** Windows, macOS, Linux. Python 3.9+, standard library
  only, no pip installs, no admin rights. Windows: `py -3` or `python`;
  macOS/Linux: `python3`.
- **Ease of use:** run `python3 tests/test_smoke.py` first to confirm the
  package works on your machine, then follow the workflow top to bottom.
  Scripts print plain-language results and use exit codes (0 = ok) so
  agents can branch on them.

## Best practices

Re-audit after every new protocol interaction; prefer exact-amount approvals; revoke from the protocol's official site or a block explorer, never a search-ad link.
