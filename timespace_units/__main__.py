"""CLI: python -m timespace_units 6h | --ago 3d | --in 1w | --height [--api URL]"""
import argparse
import sys
from datetime import datetime, timedelta, timezone

from . import (format_ago, format_duration, format_in, format_point_in_time,
               get_tip_height, parse_duration)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        prog="timespace-units",
        description="Say durations in Bitcoin blocks first, regular units second (1 block ~ 10 minutes).")
    ap.add_argument("duration", nargs="?", help="e.g. 90m, 6h, 3d, 2w, 1mo, 1y, 36b")
    ap.add_argument("--ago", action="store_true", help="phrase it as a past event")
    ap.add_argument("--in", dest="future", action="store_true", help="phrase it as a future event")
    ap.add_argument("--height", action="store_true", help="print the current tip height (needs network)")
    ap.add_argument("--at", metavar="HOURS_FROM_NOW", help="point in time this far from now, e.g. 30h; "
                    "needs --height lookup or --tip")
    ap.add_argument("--tip", type=int, help="use this tip height instead of looking it up")
    ap.add_argument("--api", help="mempool-style API base (default $TIMESPACE_API or mempool.space)")
    a = ap.parse_args(argv)

    if a.height and not a.at:
        print(get_tip_height(a.api))
        return 0
    if a.at:
        tip = a.tip if a.tip is not None else get_tip_height(a.api)
        when = datetime.now(timezone.utc) + parse_duration(a.at)
        print(format_point_in_time(when, tip, tz_label="UTC"))
        return 0
    if not a.duration:
        ap.print_usage(sys.stderr)
        return 2
    td = parse_duration(a.duration)
    print(format_ago(td) if a.ago else format_in(td) if a.future else format_duration(td))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
