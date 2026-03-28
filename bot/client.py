"""Binance Futures Testnet API client."""

from __future__ import annotations

import hashlib
import hmac
import logging
import time
from decimal import Decimal
from typing import Any
from urllib.parse import urlencode

import requests

from .exceptions import BinanceAPIError, ConfigError, NetworkError

TESTNET_BASE_URL = "https://testnet.binancefuture.com"


def decimal_to_string(value: Decimal) -> str:
    normalized = format(value, "f")
    if "." in normalized:
        normalized = normalized.rstrip("0").rstrip(".")
    return normalized or "0"


class BinanceFuturesClient:
    """Small wrapper around the Binance Futures USDT-M REST API."""

    def __init__(
        self,
        api_key: str,
        api_secret: str,
        base_url: str = TESTNET_BASE_URL,
        timeout: int = 10,
        recv_window: int = 5_000,
    ) -> None:
        if not api_key:
            raise ConfigError("Missing BINANCE_API_KEY environment variable.")
        if not api_secret:
            raise ConfigError("Missing BINANCE_API_SECRET environment variable.")

        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.recv_window = recv_window
        self.session = requests.Session()
        self.logger = logging.getLogger(self.__class__.__name__)

    def create_order(
        self,
        *,
        symbol: str,
        side: str,
        order_type: str,
        quantity: Decimal,
        price: Decimal | None = None,
        stop_price: Decimal | None = None,
        time_in_force: str | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": decimal_to_string(quantity),
            "newOrderRespType": "RESULT",
        }

        if price is not None:
            payload["price"] = decimal_to_string(price)
        if stop_price is not None:
            payload["stopPrice"] = decimal_to_string(stop_price)
        if time_in_force is not None:
            payload["timeInForce"] = time_in_force

        response = self._request("POST", "/fapi/v1/order", payload, signed=True)
        if not isinstance(response, dict):
            raise BinanceAPIError(None, None, "Unexpected Binance response format.", response)
        return response

    def _request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
        *,
        signed: bool = False,
    ) -> Any:
        request_params = dict(params or {})
        headers: dict[str, str] = {}

        if signed:
            request_params["timestamp"] = int(time.time() * 1000)
            request_params["recvWindow"] = self.recv_window
            request_params["signature"] = self._sign(request_params)
            headers["X-MBX-APIKEY"] = self.api_key

        self.logger.info(
            "api_request",
            extra={
                "event": "api_request",
                "method": method.upper(),
                "path": path,
                "params": self._sanitize_params(request_params),
            },
        )

        try:
            response = self.session.request(
                method=method.upper(),
                url=f"{self.base_url}{path}",
                params=request_params if method.upper() == "GET" else None,
                data=request_params if method.upper() != "GET" else None,
                headers=headers,
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            self.logger.exception(
                "api_network_error",
                extra={"event": "api_network_error", "method": method.upper(), "path": path},
            )
            raise NetworkError(f"Network error while calling Binance: {exc}") from exc

        payload = self._decode_json(response)

        if response.ok:
            self.logger.info(
                "api_response",
                extra={
                    "event": "api_response",
                    "method": method.upper(),
                    "path": path,
                    "status_code": response.status_code,
                    "response": payload,
                },
            )
            return payload

        error_code = payload.get("code") if isinstance(payload, dict) else None
        error_message = (
            payload.get("msg")
            if isinstance(payload, dict) and payload.get("msg")
            else response.text.strip() or "Unknown Binance API error."
        )

        self.logger.error(
            "api_error",
            extra={
                "event": "api_error",
                "method": method.upper(),
                "path": path,
                "status_code": response.status_code,
                "response": payload,
            },
        )

        raise BinanceAPIError(response.status_code, error_code, error_message, payload)

    def _sign(self, params: dict[str, Any]) -> str:
        query_string = urlencode(params, doseq=True)
        return hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

    @staticmethod
    def _decode_json(response: requests.Response) -> Any:
        try:
            return response.json()
        except ValueError:
            return {"raw": response.text}

    @staticmethod
    def _sanitize_params(params: dict[str, Any]) -> dict[str, Any]:
        sanitized = dict(params)
        if "signature" in sanitized:
            sanitized["signature"] = "***"
        return sanitized
