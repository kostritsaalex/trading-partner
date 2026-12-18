"""When each side of the latest quote last changed (TP-US0744 plan 11.3, PR5-01).

symbol_info_tick() carries the time of the newest change of any field, so a fresh
Last can sit on a bid or ask that is much older (step 7: OANDA flags which side a
tick moved, and half the rows move only Last). The side times come from the tick
history instead, read up to and past the snapshot time T and cut at T.

Pure logic, no terminal access: inputs are the snapshot and the history rows.
"""

from dataclasses import dataclass

HISTORY_ENDS = "history ends before the latest tick"
DISAGREE = "snapshot and history disagree"


@dataclass(frozen=True)
class SideTimes:
    """Raw ms times of the bid and ask, or the reason they cannot be shown.

    retry: the reason may clear on a second read (history not yet synced to the
    snapshot, or a change between the two reads).
    """

    bid_msc: int | None = None
    ask_msc: int | None = None
    reason: str | None = None
    retry: bool = False


class _Unproven(Exception):
    def __init__(self, reason, retry):
        super().__init__(reason)
        self.reason = reason
        self.retry = retry


def side_times(snapshot, rows, bid_flag, ask_flag):
    """Side times at or before snapshot.time_msc (T), or the reason they are unproven."""
    t = int(snapshot.time_msc)
    if len(rows) == 0 or max(int(row["time_msc"]) for row in rows) < t:
        return SideTimes(reason=HISTORY_ENDS, retry=True)
    try:
        return SideTimes(bid_msc=_side_time(snapshot, rows, t, "bid", bid_flag),
                         ask_msc=_side_time(snapshot, rows, t, "ask", ask_flag))
    except _Unproven as unproven:
        return SideTimes(reason=unproven.reason, retry=unproven.retry)


def _side_time(snapshot, rows, t, side, flag):
    """Several updates can share T and their order against the snapshot is unknown
    (Sol R16-01), so T counts only for a side the snapshot itself flags; any other side
    takes its newest change strictly before T. Rows after T never count (Sol R15-01).
    """
    value = getattr(snapshot, side)
    if int(snapshot.flags) & flag:
        if any(int(row["time_msc"]) == t and int(row["flags"]) & flag and row[side] == value
               for row in rows):
            return t
        raise _Unproven(DISAGREE, retry=True)
    earlier = [row for row in rows if int(row["time_msc"]) < t and int(row["flags"]) & flag]
    if not earlier:
        raise _Unproven(f"no {side} change in the hour before the latest tick", retry=False)
    newest = earlier[-1]   # rows come oldest first
    if newest[side] != value:
        raise _Unproven(DISAGREE, retry=True)
    return int(newest["time_msc"])
