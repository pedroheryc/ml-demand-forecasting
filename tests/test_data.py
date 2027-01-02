import hashlib
from pathlib import Path

import pandas as pd
import pytest

from demand_forecasting import data
from demand_forecasting.data import load_demand, read_demand
from demand_forecasting.download import RemoteFile

SAMPLE = Path(__file__).parent / "fixtures" / "nyc_taxi_sample.csv"


def write_variant(tmp_path, edit):
    """Copy the sample after applying edit to its lines; line 0 is the header."""
    lines = SAMPLE.read_text().splitlines()
    path = tmp_path / "variant.csv"
    path.write_text("\n".join(edit(lines)) + "\n")
    return path


def test_sample_is_a_regular_half_hourly_series():
    demand = read_demand(SAMPLE)
    assert len(demand) == 3 * 48
    assert demand.name == "passengers"
    assert demand.index.freq == pd.tseries.frequencies.to_offset("30min")
    assert demand.index[0] == pd.Timestamp("2014-07-01 00:00")
    assert demand.index[-1] == pd.Timestamp("2014-07-03 23:30")
    assert demand.iloc[:3].tolist() == [10844, 8127, 6210]


@pytest.mark.parametrize(
    "edit",
    [
        pytest.param(lambda lines: lines[:10] + lines[11:], id="missing"),
        pytest.param(lambda lines: lines[:10] + lines[9:], id="repeated"),
        pytest.param(lambda lines: [lines[0], *reversed(lines[1:])], id="unordered"),
    ],
)
def test_irregular_timestamps_are_rejected(tmp_path, edit):
    with pytest.raises(ValueError, match="in data row"):
        read_demand(write_variant(tmp_path, edit))


def test_irregular_timestamp_error_names_the_row(tmp_path):
    path = write_variant(tmp_path, lambda lines: lines[:10] + lines[11:])
    with pytest.raises(
        ValueError, match="expected 2014-07-01 04:30:00 in data row 10, got .*05:00"
    ):
        read_demand(path)


@pytest.mark.parametrize("value", ["", "-1", "12.5", "n/a"])
def test_invalid_values_are_rejected(tmp_path, value):
    path = write_variant(
        tmp_path, lambda lines: [*lines[:5], f"2014-07-01 02:00:00,{value}", *lines[6:]]
    )
    with pytest.raises(ValueError, match="non-negative integer"):
        read_demand(path)


def test_wrong_columns_and_empty_files_are_rejected(tmp_path):
    with pytest.raises(ValueError, match="expected columns"):
        read_demand(write_variant(tmp_path, lambda lines: ["date,sales", *lines[1:]]))
    with pytest.raises(ValueError, match="no rows"):
        read_demand(write_variant(tmp_path, lambda lines: lines[:1]))


def test_load_demand_downloads_once_then_reads_the_cache(tmp_path, monkeypatch):
    origin = tmp_path / "origin.csv"
    origin.write_bytes(SAMPLE.read_bytes())
    digest = hashlib.sha256(origin.read_bytes()).hexdigest()
    monkeypatch.setattr(data, "NYC_TAXI", RemoteFile("nyc_taxi.csv", origin.as_uri(), digest))

    first = load_demand(tmp_path / "cache")
    origin.unlink()
    pd.testing.assert_series_equal(load_demand(tmp_path / "cache"), first)
