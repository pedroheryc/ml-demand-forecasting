# ml-demand-forecasting

Demand forecasting on a public half-hourly series, built for a leakage-safe backtest. Runs on
a laptop CPU.

Part of a five-project MLOps portfolio; see the
[roadmap](https://github.com/pedroheryc/ml-churn-serving/blob/main/ROADMAP.md).

## Status

Milestone 1 in progress:

- [x] Public demand series with a checksummed loader (#1)
- [ ] Rolling-origin backtest with a seasonal-naive baseline (#2)
- [ ] Test that detects future information leaking into features (#3)
- [ ] Gradient-boosting candidate on identical backtest windows (#4)

## Quickstart

Requires Python 3.11 or 3.12 and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/pedroheryc/ml-demand-forecasting.git
cd ml-demand-forecasting
uv sync --locked
uv run --no-sync demand-data
```

`demand-data` downloads the series (266 KB) on first use, verifies it and prints a summary:

```
file data/raw/nyc_taxi.csv sha256=d8fa6f7f0734
rows 10320 every 30min
from 2014-07-01 00:00:00 to 2015-01-31 23:30:00
passengers mean=15137.6 min=8 max=39197
```

Load it from Python as a pandas series:

```python
from demand_forecasting.data import load_demand

demand = load_demand()
```

## Data

Number of New York City taxi passengers per half hour, from July 2014 to January 2015.

| | |
|---|---|
| file | `data/realKnownCause/nyc_taxi.csv` from the [Numenta Anomaly Benchmark](https://github.com/numenta/NAB) (NAB), pinned to commit `ea702d7` |
| license | [MIT](https://github.com/numenta/NAB/blob/ea702d75cc2258d9d7dd35ca8e5e2539d71f3140/LICENSE.txt), Copyright 2014-2024 Numenta Inc. |
| origin | aggregated by NAB from the [NYC Taxi and Limousine Commission](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page) trip records |

The download is cached in `data/raw/`, which git ignores. Its SHA-256 is checked on every load:
a corrupted cache is downloaded again, and a download that does not match is rejected.

Known irregularities, which affect how forecast errors should be read:

- **Clock change.** Timestamps are local time without an offset. When daylight saving time ended
  on 2014-11-02, two real hours shared the label 01:00 to 01:59. The two rows of that hour are
  the two largest values of the series (39197 and 35212).
- **Unusual days.** NAB labels five anomalies: the NYC marathon, Thanksgiving, Christmas, New
  Year's Day and a snow storm in late January 2015.

## Commands

| task | command |
|---|---|
| install | `uv sync --locked` |
| tests | `uv run --no-sync pytest` |
| lint | `uv run --no-sync ruff check . && uv run --no-sync ruff format --check .` |
| use another cache | `uv run --no-sync demand-data --cache-dir /tmp/demand` |
| relock dependencies | `uv lock` |

## Limitations

- Seven months of one aggregated series: no yearly seasonality, no breakdown by zone, and no
  prices or weather.
- The first load needs access to `raw.githubusercontent.com`.
- There is no forecast or backtest yet; see the status list above.

## License

MIT for the code. The series and the excerpt in `tests/fixtures/` are MIT from Numenta; see
[Data](#data) and [`tests/fixtures/README.md`](tests/fixtures/README.md).
