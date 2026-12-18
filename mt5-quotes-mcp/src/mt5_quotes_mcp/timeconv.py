"""Time basis of MT5 epochs and the OANDA server-time rule (TP-US0744 plan section 5).

OANDA's MT5 clock shows midnight at 17:00 New York and follows New York DST, so
server time = New York time + 7 h: UTC + 3 h while the US is on daylight time,
UTC + 2 h on standard time. Sources: oanda.com/uk-en/trading/hours-of-operation/
and oanda.com/uk-en/trading/standard-account/differences/.
"""

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Literal
from zoneinfo import ZoneInfo

NEW_YORK = ZoneInfo("America/New_York")
SERVER_AHEAD_OF_NEW_YORK = timedelta(hours=7)


@dataclass(frozen=True)
class TimeBasis:
    """What plan step 3 established about raw MT5 times on one broker server.

    kind: "utc" (raw times are UTC), "server" (raw times are OANDA server time,
    converted by the New York rule) or "unresolved" (nothing may be returned).
    earliest_anchor_open_utc: open of the earliest week-open anchor bar; server
    kind only, bars before it cannot be shown to be UTC.
    offset_hours, offset_measured_at: claim 3, the server offset and when it was
    measured.
    """

    kind: Literal["utc", "server", "unresolved"]
    server: str | None
    earliest_anchor_open_utc: int | None
    offset_hours: float | None
    offset_measured_at: str | None


UNRESOLVED = TimeBasis("unresolved", None, None, None, None)

# Plan step 3, measured 2026-12-18 on Alex's terminal (TP-US0744 ticket folder,
# step3-time-basis-0.0.1.md): 74 week-open EURUSD.sml H1 bars from 2025-07-21 open at
# raw Monday 00:00, and the converted live tick was within 0.22 s of PC UTC. The
# offset is measured from tick timestamps against PC UTC.
CURRENT = TimeBasis(
    kind="server",
    server="OANDA_Global-Live-1",
    earliest_anchor_open_utc=1753045200,  # 2025-07-21 00:00 raw = 2025-07-20 21:00 UTC
    offset_hours=2,
    offset_measured_at="2026-12-18T11:05:44Z",
)


def server_offset_for_raw(raw_epoch: int) -> int:
    """Hours OANDA server time is ahead of UTC at a raw server-time epoch (3 or 2)."""
    server_wall = datetime.fromtimestamp(raw_epoch, UTC).replace(tzinfo=None)
    new_york = (server_wall - SERVER_AHEAD_OF_NEW_YORK).replace(tzinfo=NEW_YORK)
    return 7 + int(new_york.utcoffset().total_seconds() // 3600)


def server_offset_for_utc(utc_epoch: int) -> int:
    """Hours OANDA server time is ahead of UTC at a UTC epoch (3 or 2)."""
    new_york = datetime.fromtimestamp(utc_epoch, NEW_YORK)
    return 7 + int(new_york.utcoffset().total_seconds() // 3600)


def server_to_utc(raw_epoch: int) -> int:
    """Convert a raw OANDA server-time epoch in seconds to a UTC epoch."""
    return raw_epoch - server_offset_for_raw(raw_epoch) * 3600


def iso_utc(epoch: float, milliseconds: bool = False) -> str:
    moment = datetime.fromtimestamp(epoch, UTC)
    if milliseconds:
        return moment.strftime("%Y-%m-%dT%H:%M:%S.") + f"{moment.microsecond // 1000:03d}Z"
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")
