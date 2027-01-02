"""Load the NYC taxi demand series: passengers per half hour, July 2014 to January 2015."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from demand_forecasting.download import RemoteFile, fetch

FREQUENCY = "30min"
DEFAULT_CACHE = Path("data/raw")

# Pinned to a commit: the same URL always serves the same bytes.
NYC_TAXI = RemoteFile(
    filename="nyc_taxi.csv",
    url=(
        "https://raw.githubusercontent.com/numenta/NAB/"
        "ea702d75cc2258d9d7dd35ca8e5e2539d71f3140/data/realKnownCause/nyc_taxi.csv"
    ),
    sha256="d8fa6f7f0734bf5c8be12c52a94e20a82664c397d9dec4449156bd453d32856d",
)


def read_demand(path: Path) -> pd.Series:
    """Parse the CSV and reject anything a backtest would silently get wrong.

    Backtest windows and lags count rows, so a missing, repeated or unordered half hour would
    shift every later value in time.
    """
    table = pd.read_csv(path)
    if list(table.columns) != ["timestamp", "value"]:
        raise ValueError(f"{path}: expected columns timestamp,value; got {list(table.columns)}")
    if table.empty:
        raise ValueError(f"{path}: no rows")
    if not pd.api.types.is_integer_dtype(table["value"]) or (table["value"] < 0).any():
        raise ValueError(f"{path}: value must be a non-negative integer in every row")

    index = pd.DatetimeIndex(
        pd.to_datetime(table["timestamp"], format="%Y-%m-%d %H:%M:%S"), name="timestamp"
    )
    expected = pd.date_range(index[0], periods=len(index), freq=FREQUENCY)
    misplaced = index != expected
    if misplaced.any():
        row = int(misplaced.argmax())
        raise ValueError(
            f"{path}: expected {expected[row]} in data row {row + 1}, got {index[row]}"
        )
    return pd.Series(
        table["value"].to_numpy(), index=expected.rename("timestamp"), name="passengers"
    )


def load_demand(cache_dir: Path = DEFAULT_CACHE) -> pd.Series:
    """Return the full series, downloading it on first use."""
    return read_demand(fetch(NYC_TAXI, cache_dir))
