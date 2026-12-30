#!/usr/bin/env python3
"""Read-only ERC-20 allowance auditor. No keys, no signing, no transactions.
Usage: audit_allowances.py <wallet-address> [--chain ethereum|base|polygon|optimism|arbitrum]
Checks the wallet's allowances to well-known spenders for major tokens via
public RPC eth_call, flags unlimited approvals, and prints revoke guidance.
The owner revokes in their own wallet; this script never touches funds."""
import json, sys, time, urllib.request

CHAINS = {
 "ethereum": ("https://ethereum-rpc.publicnode.com", {
   "USDC":"0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48","USDT":"0xdAC17F958D2ee523a2206206994597C13D831ec7",
   "DAI":"0x6B175474E89094C44Da98b954EedeAC495271d0F","WETH":"0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2"}),
 "base": ("https://base-rpc.publicnode.com", {
   "USDC":"0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913","WETH":"0x4200000000000000000000000000000000000006"}),
 "polygon": ("https://polygon-bor-rpc.publicnode.com", {
   "USDC":"0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359","WETH":"0x7ceB23fD6bC0adD59E62ac25578270cFf1b9f619"}),
 "optimism": ("https://optimism-rpc.publicnode.com", {
   "USDC":"0x0b2C639c533813f4Aa9d7837CAf62653d097Ff85","WETH":"0x4200000000000000000000000000000000000006"}),
 "arbitrum": ("https://arbitrum-one-rpc.publicnode.com", {
   "USDC":"0xaf88d065e77c8cC2239327C5EDb3A432268e5831","WETH":"0x82aF49447D8a07e3bd95BD0d56f35241523fBab1"}),
}
SPENDERS = {
 "Uniswap Universal Router":"0x3fC91A3afd70395Cd496C647d5a6CC9D4B2b7FAD",
 "Uniswap V3 Router":"0xE592427A0AEce92De3Edee1F18E0157C05861564",
 "1inch Aggregation Router":"0x111111125421cA6dc452d289314280a0f8842A65",
 "0x Exchange Proxy":"0xdef1c0ded9bec7f1a1670819833240f027b25eff",
 "Permit2":"0x000000000022D473030F116dDEE9F6B43aC78BA3",
}
UNLIMITED = 2**255

def eth_call(rpc, to, data):
    body = json.dumps({"jsonrpc":"2.0","id":1,"method":"eth_call",
                       "params":[{"to":to,"data":data},"latest"]}).encode()
    for attempt in range(3):
        try:
            req = urllib.request.Request(rpc, data=body, headers={"Content-Type":"application/json","User-Agent":"wallet-permission-auditor/1.0"})
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.load(r).get("result","0x0")
        except Exception:
            if attempt == 2: raise
            time.sleep(1.5 * (attempt + 1))

def pad(addr): return addr.lower().replace("0x","").rjust(64,"0")

def main():
    if len(sys.argv) < 2 or not sys.argv[1].startswith("0x") or len(sys.argv[1]) != 42:
        print(__doc__); return 2
    wallet = sys.argv[1]
    chain = "ethereum"
    if "--chain" in sys.argv:
        chain = sys.argv[sys.argv.index("--chain")+1]
    if chain not in CHAINS:
        print("chains:", ", ".join(CHAINS)); return 2
    rpc, tokens = CHAINS[chain]
    print(f"Auditing {wallet} on {chain} (read-only)")
    findings = 0
    for sym, token in tokens.items():
        bal = int(eth_call(rpc, token, "0x70a08231"+pad(wallet)), 16)
        for name, spender in SPENDERS.items():
            allow = int(eth_call(rpc, token, "0xdd62ed3e"+pad(wallet)+pad(spender)), 16)
            if allow:
                findings += 1
                kind = "UNLIMITED" if allow >= UNLIMITED else f"capped ({allow} base units)"
                risk = "HIGH" if allow >= UNLIMITED and bal else "review"
                print(f"  [{risk}] {sym} -> {name}: {kind}; current balance {bal} base units")
    if not findings:
        print("  No allowances to known spenders for checked tokens.")
    print("Revoke in your own wallet (approve(spender, 0)) or a revoke tool you trust.")
    print("This script never asks for keys and cannot move funds.")
    return 1 if findings else 0

if __name__ == "__main__":
    sys.exit(main())
