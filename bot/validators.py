"""Validation helpers for CLI inputs."""

from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation

from .exceptions import ValidationError

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP"}
VALID_TIME_IN_FORCE = {"GTC", "IOC", "FOK", "GTD"}
SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{5,20}$")


def normalize_symbol(symbol: str) -> str:
    normalized = symbol.strip().upper()
    if not SYMBOL_PATTERN.fullmatch(normalized):
        raise ValidationError(
            "Invalid symbol. Use Binance Futures symbols such as BTCUSDT."
        )
    return normalized


def normalize_side(side: str) -> str:
    normalized = side.strip().upper()
    if normalized not in VALID_SIDES:
        raise ValidationError("Invalid side. Allowed values: BUY, SELL.")
    return normalized


def normalize_order_type(order_type: str) -> str:
    normalized = order_type.strip().upper()
    if normalized not in VALID_ORDER_TYPES:
        raise ValidationError(
            "Invalid order type. Allowed values: MARKET, LIMIT, STOP."
        )
    return normalized


def normalize_time_in_force(time_in_force: str | None) -> str | None:
    if time_in_force is None:
        return None

    normalized = time_in_force.strip().upper()
    if normalized not in VALID_TIME_IN_FORCE:
        raise ValidationError(
            "Invalid time-in-force. Allowed values: GTC, IOC, FOK, GTD."
        )
    return normalized


def parse_decimal(value: str | None, field_name: str) -> Decimal | None:
    if value is None:
        return None

    try:
        decimal_value = Decimal(value)
    except InvalidOperation as exc:
        raise ValidationError(f"Invalid {field_name}. Expected a numeric value.") from exc

    if decimal_value <= 0:
        raise ValidationError(f"Invalid {field_name}. Value must be greater than zero.")

    return decimal_value


def validate_order_rules(
    order_type: str,
    price: Decimal | None,
    stop_price: Decimal | None,
    time_in_force: str | None,
) -> tuple[Decimal | None, Decimal | None, str | None]:
    if order_type == "MARKET":
        if price is not None:
            raise ValidationError("Price is not allowed for MARKET orders.")
        if stop_price is not None:
            raise ValidationError("Stop price is not allowed for MARKET orders.")
        return None, None, None

    if order_type == "LIMIT":
        if price is None:
            raise ValidationError("Price is required for LIMIT orders.")
        if stop_price is not None:
            raise ValidationError("Stop price is not used for LIMIT orders.")
        return price, None, time_in_force or "GTC"

    if price is None:
        raise ValidationError("Price is required for STOP orders.")
    if stop_price is None:
        raise ValidationError("Stop price is required for STOP orders.")

    return price, stop_price, time_in_force or "GTC"
