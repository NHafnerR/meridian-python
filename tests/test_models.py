"""Tests for Meridian models."""

from datetime import date, datetime

from meridian.models import (
    CompareResponse,
    ExplainResponse,
    Observation,
    Series,
    SeriesData,
    Snapshot,
)


def test_snapshot_parsing():
    data = {
        "regime": {"label": "expansion", "confidence": 0.85, "description": "Growing economy"},
        "indicators": [
            {
                "id": "UNRATE",
                "name": "Unemployment Rate",
                "category": "labor",
                "latest": {"date": "2025-01-01", "value": 4.4},
                "z_score": -0.3,
                "percentile": 35.0,
                "trend": "stable",
            }
        ],
        "as_of": "2025-01-15T12:00:00",
    }
    snap = Snapshot.model_validate(data)
    assert snap.regime.label == "expansion"
    assert snap.indicators[0].latest.value == 4.4
    assert snap.indicators[0].latest.date == date(2025, 1, 1)


def test_explain_parsing():
    data = {
        "series_id": "UNRATE",
        "period": "3m",
        "start_value": 4.0,
        "end_value": 4.4,
        "absolute_change": 0.4,
        "percent_change": 10.0,
        "z_score_change": 0.2,
        "narrative": "Unemployment ticked up",
        "drivers": ["seasonal"],
    }
    resp = ExplainResponse.model_validate(data)
    assert resp.absolute_change == 0.4
    assert resp.drivers == ["seasonal"]


def test_compare_parsing():
    data = {
        "current_regime": {"label": "expansion", "confidence": 0.8},
        "periods": [
            {"id": "2008_crisis", "label": "2008 Financial Crisis", "similarity": 0.25}
        ],
    }
    resp = CompareResponse.model_validate(data)
    assert resp.periods[0].similarity == 0.25


def test_series_data_parsing():
    data = {
        "series": {
            "id": "UNRATE",
            "name": "Unemployment Rate",
            "category": "labor",
            "frequency": "monthly",
            "units": "percent",
        },
        "observations": [
            {"date": "2020-01-01", "value": 3.6},
            {"date": "2020-02-01", "value": 3.5},
        ],
        "count": 2,
    }
    resp = SeriesData.model_validate(data)
    assert len(resp.observations) == 2
    assert resp.series.id == "UNRATE"
