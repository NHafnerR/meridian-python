"""Meridian API client."""

from __future__ import annotations

from typing import Any

import httpx

from .exceptions import (
    AuthenticationError,
    MeridianError,
    NotFoundError,
    RateLimitError,
    ServerError,
)
from .models import (
    CompareResponse,
    ExplainResponse,
    Series,
    SeriesData,
    Snapshot,
)

DEFAULT_BASE_URL = "https://api.meridianapi.io"
DEFAULT_TIMEOUT = 30.0


class MeridianClient:
    """Python client for the Meridian macroeconomic data API.

    Args:
        api_key: Your Meridian API key (starts with ``mrd_``).
        base_url: Override the default API base URL.
        timeout: Request timeout in seconds.
        httpx_client: Optional pre-configured :class:`httpx.Client`.

    Example::

        from meridian import MeridianClient

        client = MeridianClient(api_key="mrd_xxx")
        snapshot = client.snapshot(indicators=["UNRATE"])
        print(snapshot.regime.label)
    """

    def __init__(
        self,
        api_key: str,
        *,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = DEFAULT_TIMEOUT,
        httpx_client: httpx.Client | None = None,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self._client = httpx_client or httpx.Client(
            base_url=self.base_url,
            timeout=timeout,
            headers={
                "Authorization": f"Bearer {api_key}",
                "User-Agent": "meridian-python/0.1.0",
                "Accept": "application/json",
            },
        )

    # -- internal --------------------------------------------------------

    def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        response = self._client.request(method, path, **kwargs)
        if response.status_code == 401:
            raise AuthenticationError("Invalid or missing API key", status_code=401)
        if response.status_code == 404:
            raise NotFoundError()
        if response.status_code == 429:
            retry = response.headers.get("Retry-After")
            raise RateLimitError(retry_after=float(retry) if retry else None)
        if response.status_code >= 500:
            raise ServerError(f"Server error: {response.status_code}", status_code=response.status_code)
        if response.status_code >= 400:
            raise MeridianError(response.text, status_code=response.status_code)
        return response.json()

    def _get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        return self._request("GET", path, params=params)

    # -- public API ------------------------------------------------------

    def snapshot(
        self,
        *,
        indicators: list[str] | None = None,
    ) -> Snapshot:
        """Get a macroeconomic snapshot.

        Args:
            indicators: Optional list of series IDs to include.

        Returns:
            A :class:`~meridian.models.Snapshot` with regime and indicator data.
        """
        params: dict[str, Any] = {}
        if indicators:
            params["indicators"] = ",".join(indicators)
        data = self._get("/v1/snapshot", params=params or None)
        return Snapshot.model_validate(data)

    def explain(
        self,
        series_id: str,
        *,
        period: str = "3m",
    ) -> ExplainResponse:
        """Explain changes in a macro series.

        Args:
            series_id: The series to explain (e.g. ``"UNRATE"``).
            period: Lookback period (e.g. ``"1m"``, ``"3m"``, ``"1y"``).

        Returns:
            An :class:`~meridian.models.ExplainResponse`.
        """
        data = self._get("/v1/explain", params={"series_id": series_id, "period": period})
        return ExplainResponse.model_validate(data)

    def compare(
        self,
        *,
        compare_to: list[str] | None = None,
    ) -> CompareResponse:
        """Compare the current regime to historical periods.

        Args:
            compare_to: IDs of historical periods to compare against.

        Returns:
            A :class:`~meridian.models.CompareResponse`.
        """
        params: dict[str, Any] = {}
        if compare_to:
            params["compare_to"] = ",".join(compare_to)
        data = self._get("/v1/compare", params=params or None)
        return CompareResponse.model_validate(data)

    def series(self, *, category: str | None = None) -> list[Series]:
        """List available data series.

        Args:
            category: Filter by category.

        Returns:
            List of :class:`~meridian.models.Series`.
        """
        params: dict[str, Any] = {}
        if category:
            params["category"] = category
        data = self._get("/v1/series", params=params or None)
        return [Series.model_validate(s) for s in data]

    def series_data(
        self,
        series_id: str,
        *,
        start: str | None = None,
        end: str | None = None,
    ) -> SeriesData:
        """Get observation data for a series.

        Args:
            series_id: The series ID (e.g. ``"UNRATE"``).
            start: Start date (``YYYY-MM-DD``).
            end: End date (``YYYY-MM-DD``).

        Returns:
            A :class:`~meridian.models.SeriesData`.
        """
        params: dict[str, Any] = {}
        if start:
            params["start"] = start
        if end:
            params["end"] = end
        data = self._get(f"/v1/series/{series_id}", params=params or None)
        return SeriesData.model_validate(data)

    def close(self) -> None:
        """Close the underlying HTTP client."""
        self._client.close()

    def __enter__(self) -> MeridianClient:
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()
