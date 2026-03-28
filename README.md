# Binance Futures Testnet Trading Bot

A small Python CLI application for placing USDT-M Futures orders on the Binance Futures Testnet using direct REST calls.

This project was built as a Python developer assessment submission. It demonstrates a clean, reusable structure for exchange integration work, including CLI input validation, signed Binance REST requests, structured logging, and clear error handling.

## Features

- Places `MARKET` and `LIMIT` orders on Binance Futures Testnet.
- Supports both `BUY` and `SELL`.
- Bonus: supports `STOP` orders (`STOP` on Binance Futures, which acts as a stop-limit order).
- Validates CLI inputs before sending requests.
- Uses a separate API client layer and CLI layer.
- Logs API requests, responses, and errors to a structured JSON log file.
- Handles validation, configuration, API, and network failures with clear CLI messages.
- Includes successful Testnet log artifacts for one `LIMIT` order and one `MARKET` order.

## Deliverables Included

- Source code for the trading bot
- `README.md` with setup and usage instructions
- `requirements.txt`
- `logs/limit_order.log` from a successful Testnet `LIMIT` order
- `logs/market_order.log` from a successful Testnet `MARKET` order

## Project Structure

```text
bot/
  __init__.py
  client.py
  exceptions.py
  logging_config.py
  orders.py
  validators.py
cli.py
README.md
requirements.txt
```

## Setup

1. Create and activate a Python 3.10+ virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Copy the environment template and set your Binance Futures Testnet credentials:

```bash
cp .env.example .env
```

4. Add your testnet API keys to `.env`:

```env
BINANCE_API_KEY=your_testnet_api_key
BINANCE_API_SECRET=your_testnet_api_secret
```

5. Use the Binance Futures Testnet base URL:

```text
https://testnet.binancefuture.com
```

## How to Run

### MARKET order

```bash
python cli.py --symbol BTCUSDT --side BUY --order-type MARKET --quantity 0.001 --log-file logs/market_order.log
```

### LIMIT order

```bash
python cli.py --symbol BTCUSDT --side SELL --order-type LIMIT --quantity 0.001 --price 100000 --log-file logs/limit_order.log
```

### Bonus STOP order

```bash
python cli.py --symbol BTCUSDT --side SELL --order-type STOP --quantity 0.001 --price 95000 --stop-price 96000 --log-file logs/stop_order.log
```

## Example CLI Output

```text
Order Request Summary
---------------------
symbol: BTCUSDT
side: BUY
order_type: MARKET
quantity: 0.001
price: N/A
stop_price: N/A
time_in_force: N/A

Order Response
--------------
orderId: 123456789
status: FILLED
executedQty: 0.001
avgPrice: 64000.50

SUCCESS: Order was accepted by Binance Futures Testnet.
Log file: C:\path\to\logs\market_order.log
```

## Logging

Each run writes JSON log lines to the file specified with `--log-file`. Logs include:

- outbound request metadata
- inbound response payloads
- API errors
- network exceptions

The request signature is masked before logging so secrets are not written to disk.

Included artifacts in this workspace:

- `logs/limit_order.log`
- `logs/market_order.log`

Those two log files were generated from successful Binance Futures Testnet runs and can be used as the required submission artifacts for one `LIMIT` order and one `MARKET` order.

## Assumptions

- API credentials are supplied through environment variables in `.env`.
- The user has already activated a Binance Futures Testnet account and enabled Futures API permissions.
- Symbol formatting is validated locally, but instrument-level constraints such as tick size and lot size are enforced by Binance at runtime.
- The included successful logs were produced on Binance Futures Testnet with valid credentials available locally during verification.
