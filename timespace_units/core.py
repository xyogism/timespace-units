"""Express durations in Bitcoin blocks first, regular units second.

    >>> from datetime import timedelta
    >>> from timespace_units import format_duration
    >>> format_duration(timedelta(hours=6))
    'about 36 blocks (6 hours)'

Rule of thumb: 1 block is about 10 minutes. That is an *estimate* (real blocks
vary), so everything this library prints is marked "about" / "~".
"""
from __future__ import annotations

import os
import urllib.request
from datetime import datetime, timedelta, timezone
from typing import Optional, Union

BLOCK_SECONDS = 600
BLOCKS_PER_HOUR = 6
BLOCKS_PER_DAY = 144
BLOCKS_PER_WEEK = 1_008
BLOCKS_PER_MONTH = 4_383      # 30.44 days
BLOCKS_PER_YEAR = 52_596      # 365.25 days

DEFAULT_API = "https://mempool.space/api"

Seconds = Union[int, float, timedelta]


def _seconds(value: Seconds) -> float:
    if isinstance(value, timedelta):
        return value.total_seconds()
    return float(value)


def blocks_for(value: Seconds) -> float:
    """Exact (unrounded) number of ~10 minute blocks in a duration."""
    return abs(_seconds(value)) / BLOCK_SECONDS


def round_blocks(n: float) -> int:
    """Round a block count the way people want to read it.

    Up to a day (144 blocks): whole blocks. Over a day, up to a week: nearest 10.
    Beyond that: nearest 100.
    """
    n = abs(n)
    if n <= BLOCKS_PER_DAY + 0.5:
        return int(round(n))
    if n < BLOCKS_PER_WEEK:
        return int(round(n / 10.0)) * 10
    return int(round(n / 100.0)) * 100


def _num(x: float) -> str:
    s = f"{x:.1f}"
    return s[:-2] if s.endswith(".0") else s


def _plural(x: float, unit: str) -> str:
    return f"{_num(x)} {unit}" + ("" if _num(x) == "1" else "s")


def human_unit(value: Seconds) -> str:
    """'6 hours', '3 days', '2 weeks' ... the regular-unit half of the phrase."""
    s = abs(_seconds(value))
    if s < 3600:
        return _plural(s / 60, "minute")
    if s < 86400:
        return _plural(s / 3600, "hour")
    days = s / 86400
    if days < 14:
        return _plural(days, "day")
    if days < 56:
        return _plural(days / 7, "week")
    if days < 365:
        return _plural(days / 30.44, "month")
    return _plural(days / 365.25, "year")


def _blocks_word(n: int) -> str:
    return f"{n:,} block" + ("" if n == 1 else "s")


def format_duration(value: Seconds) -> str:
    """'about 36 blocks (6 hours)': blocks first, regular unit in parentheses."""
    n = round_blocks(blocks_for(value))
    return f"about {_blocks_word(n)} ({human_unit(value)})"


def format_ago(value: Seconds) -> str:
    """'about 432 blocks ago (3 days)'."""
    n = round_blocks(blocks_for(value))
    return f"about {_blocks_word(n)} ago ({human_unit(value)})"


def format_in(value: Seconds) -> str:
    """'in about 144 blocks (1 day)'."""
    n = round_blocks(blocks_for(value))
    return f"in about {_blocks_word(n)} ({human_unit(value)})"


def target_height(current_height: int, seconds_until: Seconds) -> int:
    """Estimated block height at a moment `seconds_until` from now (negative = past)."""
    return int(round(current_height + _seconds(seconds_until) / BLOCK_SECONDS))


def format_point_in_time(
    when: datetime,
    tip_height: int,
    now: Optional[datetime] = None,
    tz_label: Optional[str] = None,
) -> str:
    """'around block 979,084 (Dec 6, ~12 PM CT)'.

    `when` and `now` should be timezone-aware; `when`'s own zone is used for the
    clock text. Pass `tz_label` ("CT", "UTC", ...) to override the zone name.
    """
    now = now or datetime.now(timezone.utc)
    if when.tzinfo is None or now.tzinfo is None:
        raise ValueError("pass timezone-aware datetimes")
    height = target_height(tip_height, (when - now).total_seconds())
    label = tz_label or when.tzname() or ""
    hour = when.strftime("%I").lstrip("0") or "12"
    minute = when.strftime(":%M") if when.minute >= 8 and when.minute <= 52 else ""
    # snap to the nearest hour when close, otherwise show minutes
    if when.minute > 52:
        when = when + timedelta(hours=1)
        hour = when.strftime("%I").lstrip("0") or "12"
    clock = f"{hour}{minute} {when.strftime('%p')}"
    date = f"{when.strftime('%b')} {when.day}"
    return f"around block {height:,} ({date}, ~{clock} {label})".replace(" )", ")")


_UNITS = {
    "s": 1,
    "m": 60,
    "min": 60,
    "h": 3600,
    "d": 86400,
    "w": 7 * 86400,
    "mo": 30.44 * 86400,
    "y": 365.25 * 86400,
    "b": BLOCK_SECONDS,
}


def parse_duration(text: str) -> timedelta:
    """Parse '90m', '6h', '3d', '2w', '1mo', '1y', '36b' (blocks) into a timedelta."""
    import re

    m = re.fullmatch(r"\s*([0-9]*\.?[0-9]+)\s*([a-zA-Z]+)\s*", text)
    if not m or m.group(2).lower() not in _UNITS:
        raise ValueError(f"cannot parse duration {text!r} (try 90m, 6h, 3d, 2w, 1mo, 1y, 36b)")
    return timedelta(seconds=float(m.group(1)) * _UNITS[m.group(2).lower()])


def get_tip_height(api: Optional[str] = None, timeout: float = 10.0) -> int:
    """Current chain tip height from a mempool.space-style API.

    `api` defaults to $TIMESPACE_API, then https://mempool.space/api. Point it at
    your own node's mempool instance to avoid third parties. The endpoint used is
    GET {api}/blocks/tip/height, which returns the height as plain text.
    """
    base = (api or os.environ.get("TIMESPACE_API") or DEFAULT_API).rstrip("/")
    req = urllib.request.Request(f"{base}/blocks/tip/height", headers={"User-Agent": "timespace-units"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return int(resp.read().decode().strip())
