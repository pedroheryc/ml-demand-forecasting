"""Download a pinned file once and verify its checksum on every use."""

from __future__ import annotations

import hashlib
import os
import tempfile
import urllib.request
from dataclasses import dataclass
from pathlib import Path

TIMEOUT_SECONDS = 30


class ChecksumError(ValueError):
    """The downloaded bytes are not the pinned file."""


@dataclass(frozen=True)
class RemoteFile:
    filename: str
    url: str
    sha256: str


def sha256_of(path: Path) -> str:
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def fetch(source: RemoteFile, cache_dir: Path) -> Path:
    """Return the cached file, downloading it when it is missing or fails its checksum.

    The download only reaches its final name after the checksum matches, so an interrupted or
    altered download never looks like a valid cache entry.
    """
    target = cache_dir / source.filename
    if target.is_file() and sha256_of(target) == source.sha256:
        return target

    with urllib.request.urlopen(source.url, timeout=TIMEOUT_SECONDS) as response:
        content = response.read()
    actual = hashlib.sha256(content).hexdigest()
    if actual != source.sha256:
        raise ChecksumError(
            f"{source.url}: expected sha256 {source.sha256}, got {actual}; nothing was cached"
        )

    cache_dir.mkdir(parents=True, exist_ok=True)
    descriptor, partial = tempfile.mkstemp(dir=cache_dir, prefix=f".{source.filename}.")
    try:
        with os.fdopen(descriptor, "wb") as file:
            file.write(content)
        os.replace(partial, target)
    except BaseException:
        Path(partial).unlink(missing_ok=True)
        raise
    return target
