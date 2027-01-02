# Contributing

Pinned public series → checksummed cache → validated half-hourly series → backtest (planned).

## Commands (run from repo root)

```bash
uv sync --locked                                # install the locked environment
uv run --no-sync pytest                         # must pass before any commit
uv run --no-sync ruff check . && uv run --no-sync ruff format --check .
uv run --no-sync demand-data                    # writes data/raw/
```

After changing dependencies in `pyproject.toml`, run `uv lock` and commit `uv.lock` in the
same commit.

## Structure

- `src/demand_forecasting/download.py`: cached download verified by SHA-256
- `src/demand_forecasting/data.py`: pinned source, CSV validation and `load_demand`
- `src/demand_forecasting/cli.py`: `demand-data`
- `tests/fixtures/`: three-day excerpt of the series and its license
- `docs/decisions.md`: append a decision when making a non-obvious choice

## Conventions

- English for code, docs, issues, PRs. Python 3.11+, ruff, line length 100.
- One logical change per commit; imperative subject (`Add seasonal-naive baseline`).
  No `Co-Authored-By` trailers.
- Work on `feat/<issue-number>-<slug>` branches; open a PR that links the issue.
  Never push to `main`, never merge.
- Tests run offline: `tests/conftest.py` fails any test that opens a connection.
- To change the source, update the URL and the SHA-256 together and check the license again.
- If the README example output changes, update it in the same commit and explain why.

## Publication limits

- Only synthetic or public data with a compatible license. No employer code, data,
  names or infrastructure.
- Never commit `data/raw/`, `.venv/`, secrets or tokens.
- Commit author/email come from the repo-local git config set by the owner; do not
  change them. Do not invent activity: every commit must be a useful, tested change.
