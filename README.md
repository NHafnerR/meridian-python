# 🌐 Meridian Python SDK

[![PyPI version](https://img.shields.io/pypi/v/meridian-data.svg)](https://pypi.org/project/meridian-data/)
[![Python](https://img.shields.io/pypi/pyversions/meridian-data.svg)](https://pypi.org/project/meridian-data/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Tests](https://github.com/NHafnerR/meridian-python/actions/workflows/tests.yml/badge.svg)](https://github.com/NHafnerR/meridian-python/actions)

**Agent-native macroeconomic data for Python.** Bloomberg-grade economic indicators, regime classification, and AI-ready narratives — all from a clean Python API.

## Installation

```bash
pip install meridian-data
```

## Quick Start

```python
from meridian import MeridianClient

client = MeridianClient(api_key="mrd_xxx")

# Get a macroeconomic snapshot with regime classification
snapshot = client.snapshot(indicators=["UNRATE", "CPIAUCSL"])
print(snapshot.regime.label)               # "expansion"
print(snapshot.indicators[0].latest.value)  # 4.4

# Explain what changed in a series
change = client.explain("UNRATE", period="3m")
print(change.absolute_change)
print(change.narrative)

# Compare current regime to historical periods
comparison = client.compare(compare_to=["2008_crisis"])
print(comparison.periods[0].similarity)

# List all available series
for s in client.series():
    print(s.id, s.category)

# Get historical observations
data = client.series_data("UNRATE", start="2020-01-01")
for obs in data.observations:
    print(obs.date, obs.value)
```

## Authentication

Get your API key at [meridianapi.io](https://meridianapi.io). Keys start with `mrd_`.

```python
# Pass directly
client = MeridianClient(api_key="mrd_xxx")

# Or use an environment variable
import os
client = MeridianClient(api_key=os.environ["MERIDIAN_API_KEY"])
```

## API Reference

### `MeridianClient(api_key, *, base_url, timeout)`

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `api_key` | `str` | *required* | Your Meridian API key |
| `base_url` | `str` | `https://api.meridianapi.io` | API base URL |
| `timeout` | `float` | `30.0` | Request timeout (seconds) |

### Methods

| Method | Returns | Description |
|--------|---------|-------------|
| `snapshot(indicators=)` | `Snapshot` | Macro snapshot with regime classification |
| `explain(series_id, period=)` | `ExplainResponse` | Explain changes in a series |
| `compare(compare_to=)` | `CompareResponse` | Compare current vs historical regimes |
| `series(category=)` | `list[Series]` | List available data series |
| `series_data(series_id, start=, end=)` | `SeriesData` | Get observations for a series |

### Error Handling

```python
from meridian import MeridianClient, AuthenticationError, RateLimitError

try:
    snapshot = client.snapshot()
except AuthenticationError:
    print("Check your API key")
except RateLimitError as e:
    print(f"Rate limited. Retry after {e.retry_after}s")
```

## Context Manager

```python
with MeridianClient(api_key="mrd_xxx") as client:
    snapshot = client.snapshot()
```

## Development

```bash
git clone https://github.com/NHafnerR/meridian-python.git
cd meridian-python
pip install -e ".[dev]"
pytest
```

## License

MIT — see [LICENSE](LICENSE).
