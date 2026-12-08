# timespace-units

Say durations in **Bitcoin blocks first, regular units second**.

```text
about 36 blocks (6 hours)
about 430 blocks ago (3 days)
in about 144 blocks (1 day)
around block 979,084 (Dec 6, ~12 PM CT)
```

One block is about 10 minutes, so 6 blocks is an hour, 144 is a day and 1,008 is a week. The library does the arithmetic, the rounding people actually want to read, and the phrasing, and can look up the current chain height from any mempool.space-style API (including your own node). Python and JavaScript, zero dependencies.

I use this so that a team of AI agents I run reports time in block terms by default, following the written [spec](SPEC.md). It is a small, opinionated library for anyone who wants block time to be the default clock in their app, bot, or dashboard.

*Built with Grok: the spec and both implementations were written with Grok-powered agents.*

## Python

```sh
pip install .            # or just copy timespace_units/
```

```python
from datetime import timedelta
from timespace_units import format_duration, format_ago, get_tip_height

format_duration(timedelta(hours=6))   # 'about 36 blocks (6 hours)'
format_ago(timedelta(days=3))         # 'about 430 blocks ago (3 days)'
get_tip_height()                      # current height, from $TIMESPACE_API or mempool.space
```

CLI:

```sh
python -m timespace_units 6h                 # about 36 blocks (6 hours)
python -m timespace_units --ago 3d           # about 430 blocks ago (3 days)
python -m timespace_units --in 1w            # in about 1,000 blocks (7 days)
python -m timespace_units --height           # current tip height
python -m timespace_units --at 30h --tip 978652   # around block 978,832 (Dec 10, ~2:47 AM UTC)
```

Durations: `90m`, `6h`, `3d`, `2w`, `1mo`, `1y`, or `36b` (blocks).

## JavaScript

```js
import { formatDuration, getTipHeight } from "./js/timespace-units.mjs";

formatDuration(6 * 3600);   // 'about 36 blocks (6 hours)'
await getTipHeight();       // uses TIMESPACE_API or mempool.space
```

## Your own node

Set `TIMESPACE_API` (or pass `api=`) to any server that implements `GET {api}/blocks/tip/height` returning the height as plain text, such as a self-hosted mempool instance in front of your own Bitcoin node.

```sh
export TIMESPACE_API=https://mempool.example.com/api
```

## Tests

```sh
python -m unittest discover -s tests     # 15 tests
node --test js/timespace-units.test.mjs  # 9 tests
```

## License

MIT
