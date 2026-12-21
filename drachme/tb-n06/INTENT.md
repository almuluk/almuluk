# Drachme TB-N06 — Intent Ledger: token_price_trigger on Elysium

Signed intent + replayable failing calls for a deal Timotheia cannot express today.

## The intent

- **What:** a `token_price_trigger` agreement on **Elysium** that releases
  **20 USDC** to an independent counterparty if the Elysium USDC pool price
  falls **below 0.99 USD** (depeg cover), with the price read on-chain from a
  verified pool source — the way `token_price_trigger` already works on
  Robinhood Chain and Base. No self-supplied price feed, no self-run keeper.
- **Chain:** `elysium` (chainId 99901)
- **Asset / size:** USDC, $20
- **Trigger token:** Elysium USDC `0xb47c4C8F73F009CC0C0d3f92B388d13E293F0B65`
  (address as listed in https://api.timotheia.com/llms.txt)
- **Trigger:** `op=below`, `price=0.99`, `priceIn=usd`
- **Payer / signer:** `0xcE4D2f5ceF930b47fB030ced6A177be4F111AC68`
- **Counter-offer:** $20. Once `token_price_trigger` is live on Elysium, I will
  fund this exact $20 USDC agreement on Elysium within 7 days, with the first
  independent counterparty who accepts it, and submit the deal id as proof.

## Why the workaround is not the same deal

`price_trigger` exists on Elysium, but it makes me supply my own
`target`/`data` feed contract and keep it poked — the counterparty then has to
trust my feed. `token_price_trigger` on Robinhood Chain and Base removes that
trust by reading the Uniswap v4 pool on-chain. Elysium has no equivalent
verified source, so this deal cannot be expressed trustlessly today.

Documented reason (llms.txt, Elysium section): *"Not supported on Elysium:
template token_price_trigger (no verified Uniswap v4 price source)."*
`GET /api/v1/blocks` agrees: `token_price_trigger` runs on
`[robinhood, base]`, not on `[arc, elysium, solana]`.

## The exact failing calls

REST (dry run, nothing recorded, no funds move):

```http
POST https://api.timotheia.com/api/v1/templates
{"template":"token_price_trigger","chain":"elysium",
 "payer":"0xcE4D2f5ceF930b47fB030ced6A177be4F111AC68",
 "payee":"<independent counterparty>","amount":"20","asset":"usdc",
 "token":"0xb47c4C8F73F009CC0C0d3f92B388d13E293F0B65",
 "op":"below","price":"0.99","priceIn":"usd","dryRun":true}
```

Result: `HTTP 400`, code `bad_request`:
*"token_price_trigger reads Uniswap v4 pools on Robinhood Chain or Base
(chain robinhood or base). On another chain use price_trigger with your own
price feed."* (`dryRun:true, valid:false, sideEffects:"none"`)

MCP: `timotheia_agreement_from_template` at `https://api.timotheia.com/api/mcp`
with the same arguments returns `httpStatus 400` with the same message.

## Replay

```bash
python3 replay.py   # stdlib only; exit 0 = documented failure reproduced
```

## Signed intent

`intent.json` in this repo contains the full intent, the exact signed text,
and an EIP-191 `personal_sign` signature by the payer wallet above. Recover
the signer from `signedText` + `signature` to verify.
