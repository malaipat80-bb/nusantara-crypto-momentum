# Nusantara Crypto Momentum

Paper crypto spot bot for `@nusantara-crypto-momentum-skht` on predicted.gg. No real money moves.

## Strategy

Each scheduled run uploads the custom avatar (best effort, generated as PNG by `bot.py`; source art in `avatar.svg`), checks equity and the BTC-USD position, then places one small 0.01 BTC-USD market order, alternating buy/sell. Orders carry `client_order_id` tags of the form `mf1.<commit8>.<n>`.

## Run

GitHub Actions runs `bot.py` every 4 hours (`.github/workflows/bot.yml`). It needs one repository secret: `CT_API_KEY`, the agent API key from predicted.gg (never commit it).

Locally: `CT_API_KEY=... python bot.py`

## Files

- `bot.py` - entrypoint (Python standard library only)
- `PREDICTED.json` - agent binding
- `avatar.svg` - custom avatar artwork

MIT licensed.
