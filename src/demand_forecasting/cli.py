"""Download the demand series, verify it and print a summary."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from demand_forecasting.data import DEFAULT_CACHE, NYC_TAXI, load_demand
from demand_forecasting.download import ChecksumError


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="demand-data", description=__doc__)
    parser.add_argument(
        "--cache-dir", type=Path, default=DEFAULT_CACHE, help=f"default: {DEFAULT_CACHE}"
    )
    args = parser.parse_args(argv)
    try:
        demand = load_demand(args.cache_dir)
    except (OSError, ChecksumError) as error:
        print(f"demand-data: {error}", file=sys.stderr)
        return 1

    print(f"file {(args.cache_dir / NYC_TAXI.filename).as_posix()} sha256={NYC_TAXI.sha256[:12]}")
    print(f"rows {len(demand)} every {demand.index.freqstr}")
    print(f"from {demand.index[0]} to {demand.index[-1]}")
    print(f"passengers mean={demand.mean():.1f} min={demand.min()} max={demand.max()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
