"""CLI entry point for placing Binance Futures Testnet orders."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

from bot.client import BinanceFuturesClient, TESTNET_BASE_URL
from bot.exceptions import BinanceAPIError, ConfigError, NetworkError, ValidationError
from bot.logging_config import configure_logging
from bot.orders import OrderRequest, OrderService, build_response_summary


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Place MARKET, LIMIT, or STOP orders on Binance Futures Testnet."
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument(
        "--order-type",
        required=True,
        help="Order type: MARKET, LIMIT, or STOP (stop-limit bonus).",
    )
    parser.add_argument("--quantity", required=True, help="Order quantity, e.g. 0.001")
    parser.add_argument(
        "--price",
        help="Limit price. Required for LIMIT and STOP orders, forbidden for MARKET.",
    )
    parser.add_argument(
        "--stop-price",
        help="Trigger price for STOP orders. Required only for STOP.",
    )
    parser.add_argument(
        "--time-in-force",
        help="Optional time in force (GTC, IOC, FOK, GTD). Defaults to GTC when needed.",
    )
    parser.add_argument(
        "--log-file",
        default="logs/trading_bot.log",
        help="Path to the structured JSON log file.",
    )
    return parser


def print_section(title: str, values: dict[str, str]) -> None:
    print(title)
    print("-" * len(title))
    for key, value in values.items():
        print(f"{key}: {value}")
    print()


def main() -> int:
    load_dotenv()
    parser = build_parser()
    args = parser.parse_args()

    try:
        order_request = OrderRequest.from_cli_args(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
            time_in_force=args.time_in_force,
        )
        log_path = configure_logging(args.log_file)

        api_key = os.getenv("BINANCE_API_KEY", "").strip()
        api_secret = os.getenv("BINANCE_API_SECRET", "").strip()
        client = BinanceFuturesClient(
            api_key=api_key,
            api_secret=api_secret,
            base_url=TESTNET_BASE_URL,
        )
        order_service = OrderService(client)

        print_section("Order Request Summary", order_request.summary())
        response = order_service.place_order(order_request)
        print_section("Order Response", build_response_summary(response))
        print(f"SUCCESS: Order was accepted by Binance Futures Testnet.")
        print(f"Log file: {log_path}")
        return 0

    except ValidationError as exc:
        print(f"Validation error: {exc}", file=sys.stderr)
        return 2
    except ConfigError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 3
    except NetworkError as exc:
        print(f"Network failure: {exc}", file=sys.stderr)
        if "log_path" in locals():
            print(f"See log file for details: {log_path}", file=sys.stderr)
        return 4
    except BinanceAPIError as exc:
        print(f"Binance API error: {exc}", file=sys.stderr)
        if "log_path" in locals():
            print(f"See log file for details: {log_path}", file=sys.stderr)
        return 5
    except KeyboardInterrupt:
        print("Interrupted by user.", file=sys.stderr)
        return 130
    except Exception as exc:  # pragma: no cover - last-resort safety net
        print(f"Unexpected error: {exc}", file=sys.stderr)
        if "log_path" in locals():
            print(f"See log file for details: {log_path}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
