# Design decisions

Short records of choices worth defending in a review or interview.

## D1: NYC taxi passengers as the demand series

The series is real demand with strong daily and weekly patterns, so a seasonal baseline is a
serious opponent. It is a single 266 KB file under the MIT license, and seven months of half
hours leave room for many backtest windows. Trade-off: it is too short for yearly seasonality,
and it is one series rather than a catalog of products.

## D2: Pin the commit and the checksum

The URL contains a commit, so upstream changes do not reach this repo. The SHA-256 covers what
the URL cannot: truncated downloads, proxies that rewrite content and edited cache files. It is
checked on every load because hashing 266 KB costs almost nothing.

## D3: Download the data instead of committing it

Only a three-day excerpt is in git, for the tests. Trade-off: the first run needs the network.
CI runs the real download in a separate step, so a source failure is not confused with a failing
test.

## D4: Reject irregular series instead of repairing them

Backtest windows and lags count rows. One missing half hour would shift every later lag without
an error, and filling it would invent demand. The loader fails and names the first wrong row.

## D5: Keep the clock-change hour as published

On 2014-11-02 two real hours are summed under one label. Correcting them would need an assumption
about how to split the total, and would make the data differ from its checksum. The README
documents the rows so that large errors there can be explained.
