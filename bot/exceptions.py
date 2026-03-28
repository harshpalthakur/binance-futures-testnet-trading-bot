"""Custom exceptions used by the trading bot."""

from __future__ import annotations


class TradingBotError(Exception):
    """Base exception for application-specific failures."""


class ConfigError(TradingBotError):
    """Raised when required configuration is missing or invalid."""


class ValidationError(TradingBotError):
    """Raised when CLI inputs fail validation."""


class NetworkError(TradingBotError):
    """Raised when network communication with Binance fails."""


class BinanceAPIError(TradingBotError):
    """Raised when Binance returns a non-success API response."""

    def __init__(
        self,
        status_code: int | None,
        error_code: int | None,
        message: str,
        response_payload: object | None = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.error_code = error_code
        self.message = message
        self.response_payload = response_payload

    def __str__(self) -> str:
        details: list[str] = []
        if self.status_code is not None:
            details.append(f"status={self.status_code}")
        if self.error_code is not None:
            details.append(f"code={self.error_code}")
        detail_text = f" ({', '.join(details)})" if details else ""
        return f"{self.message}{detail_text}"
