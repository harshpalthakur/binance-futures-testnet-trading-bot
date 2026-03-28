"""Order models and orchestration."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Any

from .client import decimal_to_string
from .validators import (
    normalize_order_type,
    normalize_side,
    normalize_symbol,
    normalize_time_in_force,
    parse_decimal,
    validate_order_rules,
)


@dataclass(frozen=True)
class OrderRequest:
    """Validated order input."""

    symbol: str
    side: str
    order_type: str
    quantity: Decimal
    price: Decimal | None = None
    stop_price: Decimal | None = None
    time_in_force: str | None = None

    @classmethod
    def from_cli_args(
        cls,
        *,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: str | None,
        stop_price: str | None,
        time_in_force: str | None,
    ) -> "OrderRequest":
        normalized_symbol = normalize_symbol(symbol)
        normalized_side = normalize_side(side)
        normalized_order_type = normalize_order_type(order_type)
        normalized_quantity = parse_decimal(quantity, "quantity")
        normalized_price = parse_decimal(price, "price")
        normalized_stop_price = parse_decimal(stop_price, "stop price")
        normalized_time_in_force = normalize_time_in_force(time_in_force)
        validated_price, validated_stop_price, validated_time_in_force = (
            validate_order_rules(
                normalized_order_type,
                normalized_price,
                normalized_stop_price,
                normalized_time_in_force,
            )
        )

        return cls(
            symbol=normalized_symbol,
            side=normalized_side,
            order_type=normalized_order_type,
            quantity=normalized_quantity,
            price=validated_price,
            stop_price=validated_stop_price,
            time_in_force=validated_time_in_force,
        )

    def summary(self) -> dict[str, str]:
        return {
            "symbol": self.symbol,
            "side": self.side,
            "order_type": self.order_type,
            "quantity": decimal_to_string(self.quantity),
            "price": decimal_to_string(self.price) if self.price is not None else "N/A",
            "stop_price": (
                decimal_to_string(self.stop_price) if self.stop_price is not None else "N/A"
            ),
            "time_in_force": self.time_in_force or "N/A",
        }


class OrderService:
    """Coordinates order placement through the Binance client."""

    def __init__(self, client: Any) -> None:
        self.client = client

    def place_order(self, order_request: OrderRequest) -> dict[str, Any]:
        return self.client.create_order(
            symbol=order_request.symbol,
            side=order_request.side,
            order_type=order_request.order_type,
            quantity=order_request.quantity,
            price=order_request.price,
            stop_price=order_request.stop_price,
            time_in_force=order_request.time_in_force,
        )


def build_response_summary(response: dict[str, Any]) -> dict[str, str]:
    avg_price = response.get("avgPrice")
    return {
        "orderId": str(response.get("orderId", "N/A")),
        "status": str(response.get("status", "N/A")),
        "executedQty": str(response.get("executedQty", "N/A")),
        "avgPrice": str(avg_price if avg_price not in (None, "") else "N/A"),
    }
