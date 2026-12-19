# WhaleScope | Whale Terminal
Local market data dashboard for comparing order flow across venues and reviewing tracked Solana swaps. Python · SQLite · C++17 · JavaScript · Canvas

```mermaid
flowchart LR
  A[Public exchange feeds] --> B[Browser dashboard]
  C[Optional SQLite database] --> D[Local Python API]
  D --> E[C++17 analytics]
  E --> D
  D --> B
```

## What does a large trade tell us?
A large execution identifies the aggressor side reported by an exchange. It does not identify a wallet or prove that a position was opened. The terminal keeps public exchange prints separate from on-chain wallet observations.

## Quick start
Use Python 3.12 and a C++17 compiler (g++ on PATH). From this directory run:

    python terminal.py --build
    python terminal.py --no-browser

Open http://127.0.0.1:8765 and select a pair. On Windows, replace python with py. The English README accompanies an Indonesian interface. Market data requires access to exchange endpoints. No trading keys or funded account are needed. The Wallet tab reports missing data until an external collector is configured. For a repeatable offline walkthrough, run the browser test below and inspect qa_desktop.png and qa_mobile.png.

## Data flow and scope
- Browser → public exchange WebSockets → per-venue books → USDT buckets → Canvas. Global combines up to five levels per side from Binance, Bybit and OKX spot for one selected pair. Books older than ten seconds are excluded. CVD covers received executions and may have gaps during reconnects.
- Futures radar uses Bybit USDT perpetual data separately. Main candles, strategy grids and experimental neural model use Binance spot. No validated predictive edge or live trading is claimed.
- Browser → local GET /api → SQLite in read-only mode → C++ subprocess → per-wallet and quote totals plus median delay. The external collector and private data are excluded. A compatible trades table needs timestamp, signature, address, wallet, side, mint, symbol, quote, amount, quantity, entry_quote and delay_s for basic analysis. A local wallets.json is an array of objects with name and address. See test.py for UI fixtures.
- Radar history is browser-local and capped at 240 samples per pair across modes. Paper simulation uses visible spot liquidity and configurable fees.

## Reproduce the measurements
Run python benchmark.py after building. See [baseline.csv](baseline.csv). Linux x86_64, Python 3.12.16, g++ 14.2.0 -O2. Each size uses one warm-up followed by 30 timed calls to terminal.analytics. Every result is checked against expected counts, sums and median delay.

| Synthetic rows | Median ms | p95 ms |
|---:|---:|---:|
|100|2.236|3.226|
|1,000|3.873|5.046|
|5,000|12.510|14.744|

One synthetic wallet, one quote currency, balanced buys and sells. Includes Python validation, serialization, process startup, C++ calculations and parsing. Excludes SQLite, HTTP, exchange latency and rendering. Nearest-rank p95. Results are environment-specific. No comparative speedup is claimed.

## Browser regression tests
    python -m pip install playwright
    python -m playwright install chromium
    python test.py

Tests inject synthetic HTTP and WebSocket messages into the test page only. They exercise book synchronization, gap rejection, radar modes, paper fills, wallet filters, strategy UI and neural training. Local Chromium passed. Hosted CI has not been run. Windows and live exchange connectivity remain unverified.

## Research backlog
1. Measure per-venue feed coverage, stale time and reconnect duration over seven days. Include outages in denominators.
2. Replay recorded public samples with duplicates and gaps. Test multiple wallet cardinalities.
3. Compare the neural model with a majority baseline using rolling time splits. Report all windows and costs separately from classification accuracy.

## Source documentation
[Binance Spot](https://github.com/binance/binance-spot-api-docs/blob/master/web-socket-streams.md) · [Bybit](https://bybit-exchange.github.io/docs/v5/websocket/public/orderbook) · [OKX](https://www.okx.com/docs-v5/en/)

## Development
AI-assisted implementation and testing. Public portfolio snapshot. Keep local credentials, wallet lists, private databases and exports outside version control.

## Research context export (experimental)

In Global mode, **Ekspor konteks spot gabungan JSON** saves a local market-context/v1 snapshot of top-five bid/ask notional totals (USDT), exact symbol, browser capture time and exchange book timestamps. At least two unique spot feeds under ten seconds old are required; invalid, crossed, stale, future and perpetual books are excluded. No wallet, account or credential data is exported. Do not infer future returns from imbalance alone. Run `node test_context.js` for isolated offline checks. Use only for prospective research; no order routing exists.
