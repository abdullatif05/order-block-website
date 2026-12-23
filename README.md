# OrderBlock Website

Live order blocks and liquidity landing page for Indian F&O stocks, with an interactive bullish/bearish board, order-block chart, liquidity ranking and Market X-Ray demo.

Free demo interface with sample data, interactive board, watchlist, alerts, journal, learning and community notes. Not investment advice.

## Live data backend (Kotak Neo)
`backend/` contains a read-only live quotes server using the official Kotak Neo Python SDK.
Set `NEO_CONSUMER_KEY`, `NEO_MOBILE_NUMBER`, `NEO_UCC`, `NEO_MPIN` as server environment variables (never commit them), then `POST /login` with a fresh TOTP once a day and `GET /quotes?tokens=1333,11536`.
No order placement endpoint is exposed.
