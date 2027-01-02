import hashlib
import urllib.request

import pytest

from demand_forecasting.download import ChecksumError, RemoteFile, fetch

CONTENT = b"timestamp,value\n2014-07-01 00:00:00,10844\n"


@pytest.fixture
def origin(tmp_path):
    path = tmp_path / "origin.csv"
    path.write_bytes(CONTENT)
    return path


@pytest.fixture
def source(origin):
    return RemoteFile("series.csv", origin.as_uri(), hashlib.sha256(CONTENT).hexdigest())


def test_download_is_written_to_the_cache(source, tmp_path):
    cache = tmp_path / "new" / "cache"
    path = fetch(source, cache)
    assert path == cache / "series.csv"
    assert path.read_bytes() == CONTENT
    assert list(cache.iterdir()) == [path]


def test_second_fetch_uses_the_cache(source, origin, tmp_path):
    fetch(source, tmp_path / "cache")
    origin.unlink()
    assert fetch(source, tmp_path / "cache").read_bytes() == CONTENT


def test_corrupted_cache_is_downloaded_again(source, tmp_path):
    path = fetch(source, tmp_path / "cache")
    path.write_bytes(CONTENT[:-5])
    assert fetch(source, tmp_path / "cache").read_bytes() == CONTENT


def test_altered_download_is_rejected_and_not_cached(source, origin, tmp_path):
    origin.write_bytes(CONTENT + b"extra")
    with pytest.raises(ChecksumError, match=source.sha256):
        fetch(source, tmp_path / "cache")
    assert not (tmp_path / "cache").exists()


def test_network_guard_blocks_http():
    with pytest.raises(AssertionError, match="offline"):
        urllib.request.urlopen("http://192.0.2.1/", timeout=1)
