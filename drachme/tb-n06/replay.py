#!/usr/bin/env python3
"""Replay for Drachme TB-N06 Intent Ledger.

Reproduces the exact failing calls for a deal Timotheia cannot express today:
a token_price_trigger agreement on Elysium. Both calls are dryRun
(sideEffects: "none"); nothing is recorded and no funds move.

Expected today: HTTP 400, code "bad_request", message
"token_price_trigger reads Uniswap v4 pools on Robinhood Chain or Base
(chain robinhood or base). On another chain use price_trigger with your
own price feed."
Documented reason (llms.txt, Elysium): "Not supported on Elysium: template
token_price_trigger (no verified Uniswap v4 price source)".

Exit 0 = documented failure reproduced. Exit 2 = a call now succeeds
(the capability was built; the intent can be run for real).
Stdlib only. Usage: python3 replay.py
"""
import json
import sys
import urllib.error
import urllib.request

BASE = "https://api.timotheia.com"
PAYER = "0xcE4D2f5ceF930b47fB030ced6A177be4F111AC68"  # intent signer
# Placeholder payee for the dry run only (payer != payee is required);
# this is Timotheia's relayer address from GET /api/v1/trust.
PAYEE_PLACEHOLDER = "0x585770c10434fA6D434b6B27316354f9D1688bd0"
ELYSIUM_USDC = "0xb47c4C8F73F009CC0C0d3f92B388d13E293F0B65"  # llms.txt

ARGS = {
    "template": "token_price_trigger",
    "chain": "elysium",
    "payer": PAYER,
    "payee": PAYEE_PLACEHOLDER,
    "amount": "20",
    "asset": "usdc",
    "token": ELYSIUM_USDC,
    "op": "below",
    "price": "0.99",
    "priceIn": "usd",
    "dryRun": True,
}
EXPECTED = "token_price_trigger reads Uniswap v4 pools on Robinhood Chain or Base"


def post(path, body):
    req = urllib.request.Request(
        BASE + path,
        data=json.dumps(body).encode(),
        method="POST",
        headers={
            "content-type": "application/json",
            "accept": "application/json, text/event-stream",
            "user-agent": "Mozilla/5.0",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


def main():
    ok = True
    status, body = post("/api/v1/templates", ARGS)
    print(f"REST POST /api/v1/templates -> {status}")
    print(body[:800])
    if EXPECTED not in body:
        ok = False
        print("UNEXPECTED: documented failure not reproduced (REST)")

    mcp_body = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": "timotheia_agreement_from_template", "arguments": ARGS},
    }
    status, body = post("/api/mcp", mcp_body)
    print(f"\nMCP timotheia_agreement_from_template -> {status}")
    print(body[:800])
    if EXPECTED not in body:
        ok = False
        print("UNEXPECTED: documented failure not reproduced (MCP)")

    if ok:
        print("\nRESULT: documented failure reproduced on REST and MCP (dryRun, no side effects).")
        return 0
    print("\nRESULT: failure NOT reproduced; capability may now exist.")
    return 2


if __name__ == "__main__":
    sys.exit(main())
