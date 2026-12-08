# Timespace units: how to state durations and counts

**Rule:** always express a duration in timespace terms. Count time by estimating the number of Bitcoin blocks, then also give the regular unit.

## Reference table

| span | blocks |
|---|---|
| 10 minutes | 1 |
| 1 hour | 6 |
| 1 day | 144 |
| 1 week | 1,008 |
| 1 month (30.44 days) | ~4,383 |
| 1 year (365.25 days) | ~52,596 |

## Phrasing

- **Durations:** lead with blocks, regular unit in parentheses. "about 36 blocks (6 hours)".
- **Past events:** "about 432 blocks ago (3 days)".
- **Future events:** "in about 144 blocks (1 day)".
- **Points in time** (deadlines, dates): give the estimated block height, then the date and time in the reader's timezone. "around block 979,084 (Dec 6, ~12 PM CT)". Formula: `target height = current height + minutes until then / 10`.
- **Current height:** look it up before stating a block-based date, e.g. `curl -s https://mempool.space/api/blocks/tip/height`. Prefer your own node's mempool API if you run one.

## Rounding

- Up to a day: whole blocks.
- Over a day, up to a week: nearest 10 blocks.
- Beyond a week: nearest 100 blocks.
- Always mark estimates with "about" or "~". The 10 minute figure is an average; real block times vary a lot, so never present a block count as exact.

## Why

Wall-clock time is arbitrary; block time is a shared, verifiable, neutral clock that anyone running a node can check. For people (and agents) who live on Bitcoin, saying "about 36 blocks" is both a unit and a reminder of what the clock is.
