"""Pydantic models for Meridian API responses."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, Field


# --- Snapshot models ---

class Observation(BaseModel):
    """A single data observation."""
    date: date
    value: float


class IndicatorSnapshot(BaseModel):
    """Snapshot data for one indicator."""
    id: str
    name: str
    category: str
    latest: Observation
    z_score: float | None = None
    percentile: float | None = None
    trend: str | None = None


class Regime(BaseModel):
    """Current macroeconomic regime classification."""
    label: str
    confidence: float
    description: str | None = None


class Snapshot(BaseModel):
    """Response from GET /v1/snapshot."""
    regime: Regime
    indicators: list[IndicatorSnapshot]
    as_of: datetime


# --- Explain models ---

class ExplainResponse(BaseModel):
    """Response from GET /v1/explain."""
    series_id: str
    period: str
    start_value: float
    end_value: float
    absolute_change: float
    percent_change: float
    z_score_change: float | None = None
    narrative: str | None = None
    drivers: list[str] = Field(default_factory=list)


# --- Compare models ---

class ComparePeriod(BaseModel):
    """A historical period used for comparison."""
    id: str
    label: str
    similarity: float
    description: str | None = None


class CompareResponse(BaseModel):
    """Response from GET /v1/compare."""
    current_regime: Regime
    periods: list[ComparePeriod]


# --- Series models ---

class Series(BaseModel):
    """Metadata for a single data series."""
    id: str
    name: str
    category: str
    frequency: str | None = None
    units: str | None = None
    source: str | None = None
    last_updated: datetime | None = None


class SeriesData(BaseModel):
    """Response from GET /v1/series/:id with observation data."""
    series: Series
    observations: list[Observation]
    count: int
