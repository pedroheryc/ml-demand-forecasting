import hashlib
from pathlib import Path

import pytest

from demand_forecasting import cli, data
from demand_forecasting.download import RemoteFile

SAMPLE = Path(__file__).parent / "fixtures" / "nyc_taxi_sample.csv"


@pytest.fixture
def use_source(monkeypatch):
    def use(path, sha256):
        source = RemoteFile("nyc_taxi.csv", path.as_uri(), sha256)
        monkeypatch.setattr(data, "NYC_TAXI", source)
        monkeypatch.setattr(cli, "NYC_TAXI", source)

    return use


def test_summary_of_the_sample(use_source, tmp_path, capsys):
    digest = hashlib.sha256(SAMPLE.read_bytes()).hexdigest()
    use_source(SAMPLE, digest)
    assert cli.main(["--cache-dir", str(tmp_path)]) == 0
    assert capsys.readouterr().out.splitlines() == [
        f"file {tmp_path.as_posix()}/nyc_taxi.csv sha256={digest[:12]}",
        "rows 144 every 30min",
        "from 2014-07-01 00:00:00 to 2014-07-03 23:30:00",
        "passengers mean=15206.6 min=2064 max=29985",
    ]


def test_checksum_mismatch_exits_with_an_error(use_source, tmp_path, capsys):
    use_source(SAMPLE, "0" * 64)
    assert cli.main(["--cache-dir", str(tmp_path)]) == 1
    assert "expected sha256 000" in capsys.readouterr().err


def test_failed_download_exits_with_an_error(use_source, tmp_path, capsys):
    use_source(tmp_path / "missing.csv", "0" * 64)
    assert cli.main(["--cache-dir", str(tmp_path / "cache")]) == 1
    assert "demand-data: " in capsys.readouterr().err
