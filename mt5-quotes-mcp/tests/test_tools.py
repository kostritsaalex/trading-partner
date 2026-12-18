"""Tool outputs and every state in TP-US0744 plan section 6, against the fake."""

import json
import sys
from calendar import timegm

import pytest

from mt5_quotes_mcp import timeconv
from mt5_quotes_mcp.server import Tools
from mt5_quotes_mcp.timeconv import TimeBasis

PATH = r"C:\Program Files\OANDA MetaTrader 5\terminal64.exe"
SERVER = "OANDA-One-MT5"
H1 = 3600


def utc(year, month, day, hour=0, minute=0):
    return timegm((year, month, day, hour, minute, 0))


NOW = utc(2026, 12, 18, 10, 30)

UTC_BASIS = TimeBasis(kind="utc", server=SERVER, earliest_anchor_open_utc=None,
                      offset_hours=2, offset_measured_at="2026-12-18T10:00:00Z")
SERVER_BASIS = TimeBasis(kind="server", server=SERVER,
                         earliest_anchor_open_utc=utc(2026, 10, 25, 21),
                         offset_hours=2, offset_measured_at="2026-12-18T10:00:00Z")


def make(basis=UTC_BASIS, pids=({100}, {100}), now=NOW):
    sequence = list(pids)

    def list_pids(path):
        assert path == PATH
        return sequence.pop(0) if sequence else set()

    return Tools(PATH, basis=basis, list_pids=list_pids, now=lambda: now,
                 sleep=lambda seconds: None)


def calls(mt5, name):
    return [c for c in mt5.state.calls if c[0] == name]


# --- attach, connection, account -------------------------------------------------

def test_terminal_not_running_never_calls_initialize(mt5):
    result = make(pids=(set(),)).get_tick("EURUSD")
    assert result["error"] == "MT5 terminal is not running"
    assert calls(mt5, "initialize") == []


def test_initialize_gets_only_the_path_positionally(mt5):
    mt5.state.ticks["EURUSD"] = mt5.tick(NOW - 5)
    make().get_tick("EURUSD")
    assert calls(mt5, "initialize") == [("initialize", (PATH,), {})]


def test_attach_failed(mt5):
    mt5.state.initialize_result = False
    result = make().get_tick("EURUSD")
    assert result == {"error": "could not attach to the MT5 terminal",
                      "mt5_last_error": [-10003, "IPC initialize failed"]}


def test_process_changed_during_attach_closes_connection(mt5):
    result = make(pids=({100}, {200})).status()
    assert result["error"] == ("MT5 changed processes during attach. The Python connection "
                               "was closed. Check whether MT5 is still running.")
    assert calls(mt5, "shutdown") == [("shutdown", (), {})]
    assert calls(mt5, "terminal_info") == []


def test_not_connected_to_broker(mt5):
    mt5.state.terminal.connected = False
    result = make().get_tick("EURUSD")
    assert result["error"] == "MT5 terminal is not connected to the broker server"


def test_not_logged_in(mt5):
    mt5.state.account = None
    result = make().get_bars("EURUSD", "H1")
    assert result["error"] == "MT5 terminal is not logged in"


def test_every_attached_call_ends_with_shutdown(mt5):
    mt5.state.ticks["EURUSD"] = mt5.tick(NOW - 5)
    tools = make(pids=({100},) * 8)
    tools.get_tick("EURUSD")
    tools.get_symbol_info("NOPE")
    tools.status()
    assert len(calls(mt5, "shutdown")) == 3
    assert mt5.state.initialized is False


# --- symbols and Market Watch ----------------------------------------------------

def test_unknown_symbol_hints_search(mt5):
    result = make().get_tick("NOPE")
    assert "NOPE" in result["error"] and "search_symbols" in result["error"]
    assert result["mt5_last_error"] == [-1, "Terminal: Call failed"]


def test_symbol_not_in_market_watch_is_added_and_left(mt5):
    mt5.state.symbols["EURUSD"].select = False
    mt5.state.tick_after_select = mt5.tick(NOW - 5)
    result = make().get_tick("EURUSD")
    assert result["market_watch_added"] is True
    assert calls(mt5, "symbol_select") == [("symbol_select", ("EURUSD", True), {})]
    assert "error" not in result


def test_selected_symbol_is_read_as_is(mt5):
    mt5.state.symbols["EURUSD"].visible = False
    mt5.state.ticks["EURUSD"] = mt5.tick(NOW - 5)
    result = make().get_tick("EURUSD")
    assert result["market_watch_added"] is False
    assert calls(mt5, "symbol_select") == []


def test_market_watch_add_refused(mt5):
    mt5.state.symbols["EURUSD"].select = False
    mt5.state.select_result = False
    result = make().get_tick("EURUSD")
    assert result["error"] == "MT5 refused to add EURUSD to Market Watch"
    assert result["mt5_last_error"] == [-1, "Terminal: Call failed"]


def test_no_first_tick_after_add_keeps_the_flag(mt5):
    mt5.state.symbols["EURUSD"].select = False
    result = make().get_tick("EURUSD")
    assert result["error"] == "no tick from MT5 for EURUSD"
    assert result["market_watch_added"] is True


def test_error_after_add_in_bars_keeps_the_flag(mt5):
    mt5.state.symbols["EURUSD"].select = False
    mt5.state.tick_after_select = mt5.tick(NOW - 5)
    result = make().get_bars("EURUSD", "H1")
    assert result["error"] == "MT5 returned no H1 bars for EURUSD"
    assert result["market_watch_added"] is True


def test_symbol_not_tradable_names_trade_mode(mt5):
    mt5.state.symbols["EURUSD"].trade_mode = mt5.SYMBOL_TRADE_MODE_CLOSEONLY
    mt5.state.ticks["EURUSD"] = mt5.tick(NOW - 5)
    assert make().get_tick("EURUSD")["trade_mode"] == "close-only"
    mt5.state.symbols["EURUSD"].trade_mode = mt5.SYMBOL_TRADE_MODE_DISABLED
    assert make().get_symbol_info("EURUSD")["trade_mode"] == "disabled"


# --- ticks -----------------------------------------------------------------------

BID, ASK, LAST = 2, 4, 8   # MT5 TICK_FLAG_BID, TICK_FLAG_ASK, TICK_FLAG_LAST
T = (NOW - 1) * 1000       # snapshot time in raw ms for the quote-pair cases


def quote(mt5, time_s, bid=1.1, ask=1.10012):
    """A BID+ASK snapshot and its own history row: a verified pair at time_s."""
    mt5.state.ticks["EURUSD"] = mt5.tick(time_s, bid=bid, ask=ask)
    mt5.state.history["EURUSD"] = [mt5.tick_row(time_s * 1000, bid, ask, BID | ASK)]


def snapshot(mt5, flags, bid=1.1, ask=1.10012, history=()):
    mt5.state.ticks["EURUSD"] = mt5.tick(None, bid=bid, ask=ask, flags=flags, time_msc=T)
    mt5.state.history["EURUSD"] = [mt5.tick_row(*row) for row in history]


def iso(raw_ms):
    return timeconv.iso_utc(raw_ms / 1000, milliseconds=True)


def test_tick_fields_on_utc_basis(mt5):
    quote(mt5, NOW - 5)
    result = make().get_tick("EURUSD")
    assert result["source"] == f"MT5 {SERVER}"
    assert result["feed"] == "broker CFD"
    assert result["symbol"] == "EURUSD"
    assert result["bid"] == 1.1 and result["ask"] == 1.10012
    assert result["spread_points"] == pytest.approx(12)
    assert result["pair_verified"] is True
    assert result["time_utc"] == "2026-12-18T10:29:55.000Z"
    assert result["bid_time_utc"] == result["ask_time_utc"] == result["time_utc"]
    assert result["tick_time_utc"] == "2026-12-18T10:29:55.000Z"
    assert result["age_seconds"] == pytest.approx(5)
    assert result["stale"] is False
    assert result["server_utc_offset_hours"] == 2
    assert result["offset_measured_at"] == "2026-12-18T10:00:00Z"


def test_history_is_read_by_time_range_around_the_snapshot(mt5):
    quote(mt5, NOW - 5)
    make().get_tick("EURUSD")
    assert calls(mt5, "copy_ticks_range") == [
        ("copy_ticks_range", ("EURUSD", NOW - 5 - 3600, NOW - 5 + 2, mt5.COPY_TICKS_ALL), {})]


def test_tick_read_failed(mt5):
    result = make().get_tick("EURUSD")
    assert result["error"] == "no tick from MT5 for EURUSD"


def test_tick_history_read_failed(mt5):
    mt5.state.ticks["EURUSD"] = mt5.tick(NOW - 5)
    mt5.state.history["EURUSD"] = None
    result = make().get_tick("EURUSD")
    assert result["error"] == "MT5 returned no tick history for EURUSD"


def test_stale_quote(mt5):
    quote(mt5, NOW - 11 * 60)
    result = make().get_tick("EURUSD")
    assert result["stale"] is True
    assert result["session"] == "unknown"
    assert result["note"] == ("no quote for 11 minutes: market closed, in a session break "
                              "or illiquid; MT5's Python API does not say which")


def test_tick_on_server_basis_is_converted(mt5):
    # Server time is UTC+2 in December (US standard time).
    quote(mt5, NOW + 2 * H1 - 5)
    result = make(basis=SERVER_BASIS).get_tick("EURUSD")
    assert result["time_utc"] == "2026-12-18T10:29:55.000Z"
    assert result["age_seconds"] == pytest.approx(5)


def test_fresh_last_only_tick_does_not_refresh_old_sides(mt5):
    # PR5-01: the snapshot moved only Last; both sides are 20 minutes old.
    old = T - 20 * 60 * 1000
    snapshot(mt5, LAST, history=[(old, 1.1, 1.10012, BID | ASK), (T, 1.1, 1.10012, LAST)])
    result = make().get_tick("EURUSD")
    assert result["pair_verified"] is True
    assert result["time_utc"] == iso(old)
    assert result["age_seconds"] == pytest.approx(20 * 60 + 1)
    assert result["tick_time_utc"] == iso(T)


def test_one_sided_ask_update_keeps_the_older_bid_time(mt5):
    snapshot(mt5, ASK, ask=1.10015, history=[
        (T - 60_000, 1.1, 1.10012, BID | ASK), (T, 1.1, 1.10015, ASK)])
    result = make().get_tick("EURUSD")
    assert result["ask_time_utc"] == iso(T)
    assert result["bid_time_utc"] == iso(T - 60_000)
    assert result["time_utc"] == iso(T - 60_000)


def test_bid_ask_row_counts_for_both_sides(mt5):
    # US500 and US100 have only LAST and BID+ASK rows (step 7).
    snapshot(mt5, LAST, history=[(T - 500, 1.1, 1.10012, BID | ASK), (T, 1.1, 1.10012, LAST)])
    result = make().get_tick("EURUSD")
    assert result["bid_time_utc"] == result["ask_time_utc"] == iso(T - 500)


def test_later_same_price_row_does_not_move_a_side_forward(mt5):
    # Sol R15-01: history read after the snapshot can run past it.
    snapshot(mt5, ASK, history=[
        (T - 300_000, 1.1, 1.10010, BID | ASK), (T, 1.1, 1.10012, ASK),
        (T + 800, 1.1, 1.10012, BID | ASK)])
    result = make().get_tick("EURUSD")
    assert result["bid_time_utc"] == iso(T - 300_000)


def test_same_millisecond_round_trip_keeps_the_older_bid_time(mt5):
    # Sol R16-01: bid 100 -> 99 -> 100 inside the snapshot's millisecond, snapshot ASK only.
    snapshot(mt5, ASK, bid=100.0, ask=100.5, history=[
        (T - 300_000, 100.0, 100.4, BID | ASK), (T, 99.0, 100.4, BID),
        (T, 100.0, 100.4, BID), (T, 100.0, 100.5, ASK)])
    result = make().get_tick("EURUSD")
    assert result["pair_verified"] is True
    assert result["bid_time_utc"] == iso(T - 300_000)
    assert result["ask_time_utc"] == iso(T)


def test_unflagged_side_disagreeing_with_history_is_unverified_after_one_reread(mt5):
    # Sol review 0.0.17: ASK-only snapshot with bid 99 over a strictly earlier BID row of 100.
    snapshot(mt5, ASK, bid=99.0, ask=100.5, history=[
        (T - 300_000, 100.0, 100.4, BID | ASK), (T, 99.0, 100.4, BID), (T, 99.0, 100.5, ASK)])
    result = make().get_tick("EURUSD")
    assert result["pair_verified"] is False
    assert result["pair_reason"] == "snapshot and history disagree"
    assert len(calls(mt5, "symbol_info_tick")) == 2
    assert len(calls(mt5, "copy_ticks_range")) == 2


def test_history_ending_before_the_snapshot_is_unverified_after_one_reread(mt5):
    snapshot(mt5, BID | ASK, history=[(T - 10_000, 1.1, 1.10012, BID | ASK)])
    result = make().get_tick("EURUSD")
    assert result["pair_verified"] is False
    assert result["pair_reason"] == "history ends before the latest tick"
    assert len(calls(mt5, "copy_ticks_range")) == 2


def test_no_side_change_in_the_hour_is_unverified(mt5):
    snapshot(mt5, LAST, history=[(T - 5_000, 1.1, 1.10012, LAST), (T, 1.1, 1.10012, LAST)])
    result = make().get_tick("EURUSD")
    assert result["pair_verified"] is False
    assert result["pair_reason"] == "no bid change in the hour before the latest tick"
    assert result["time_utc"] is None and result["age_seconds"] is None
    assert result["bid_time_utc"] is None and result["ask_time_utc"] is None
    assert result["tick_time_utc"] == iso(T)
    assert "spread_points" not in result
    assert len(calls(mt5, "copy_ticks_range")) == 1


HIGH = 1024   # the extra bit OANDA sets on every row (step 8: flags 1030 and 1032)


def test_both_flagged_snapshot_with_the_same_mid_as_the_row_at_t_is_verified(mt5):
    # Plan 11.3 same mid (Alex option E): step 8 run 5, US500 shape. The snapshot is one
    # step wider on each side than the BID+ASK row at T; the LAST row has other prices.
    snapshot(mt5, HIGH | BID | ASK, bid=1.09999, ask=1.10013, history=[
        (T - 60_000, 1.1, 1.10012, HIGH | BID | ASK),
        (T, 1.10005, 1.10017, HIGH | LAST), (T, 1.1, 1.10012, HIGH | BID | ASK)])
    result = make().get_tick("EURUSD")
    assert result["pair_verified"] is True
    assert result["bid_time_utc"] == result["ask_time_utc"] == result["time_utc"] == iso(T)
    assert len(calls(mt5, "copy_ticks_range")) == 1


def test_both_flagged_snapshot_with_another_mid_is_unverified_after_one_reread(mt5):
    snapshot(mt5, BID | ASK, bid=1.09999, ask=1.10012, history=[
        (T, 1.1, 1.10012, BID | ASK)])
    result = make().get_tick("EURUSD")
    assert result["pair_verified"] is False
    assert result["pair_reason"] == "snapshot and history disagree"
    assert len(calls(mt5, "copy_ticks_range")) == 2


def test_same_mid_on_a_last_row_only_is_unverified(mt5):
    snapshot(mt5, BID | ASK, bid=1.09999, ask=1.10013, history=[
        (T, 1.1, 1.10012, LAST), (T, 1.10003, 1.10015, BID | ASK)])
    result = make().get_tick("EURUSD")
    assert result["pair_verified"] is False
    assert result["pair_reason"] == "snapshot and history disagree"


def test_one_sided_snapshot_with_an_offset_is_unverified(mt5):
    # The same-mid rule needs a snapshot that flags both sides.
    snapshot(mt5, BID, bid=1.09999, ask=1.10013, history=[
        (T - 60_000, 1.09999, 1.10013, BID | ASK), (T, 1.1, 1.10012, BID | ASK)])
    result = make().get_tick("EURUSD")
    assert result["pair_verified"] is False
    assert result["pair_reason"] == "snapshot and history disagree"


@pytest.mark.parametrize("bid, ask", [(0.0, 1.10012), (1.1, 0.0), (1.1, 1.09)])
def test_zero_or_crossed_pair_is_an_error(mt5, bid, ask):
    snapshot(mt5, BID | ASK, bid=bid, ask=ask, history=[(T, bid, ask, BID | ASK)])
    result = make().get_tick("EURUSD")
    assert result["error"] == "MT5 has no valid bid/ask for EURUSD"
    assert result["bid"] == bid and result["ask"] == ask
    assert "spread_points" not in result



# --- bars ------------------------------------------------------------------------

def hourly(mt5, first_open, n):
    rows(mt5, [first_open + i * H1 for i in range(n)])


def rows(mt5, opens, tick_after_newest_s=60):
    """H1 rows at these raw opens, and a latest tick inside the newest bar."""
    mt5.state.rates[("EURUSD", mt5.TIMEFRAME_H1)] = [mt5.bar(t) for t in opens]
    mt5.state.ticks["EURUSD"] = mt5.tick(opens[-1] + tick_after_newest_s)


def test_closed_only_drops_the_forming_bar(mt5):
    hourly(mt5, NOW - 30 * 60 - 9 * H1, 10)   # last bar opened 10:00, forming
    result = make().get_bars("EURUSD", "H1", count=3)
    assert [b["time_utc"] for b in result["bars"]] == [
        "2026-12-18T07:00:00Z", "2026-12-18T08:00:00Z", "2026-12-18T09:00:00Z"]
    assert calls(mt5, "copy_rates_from_pos")[0][1] == ("EURUSD", mt5.TIMEFRAME_H1, 0, 4)
    assert result["requested"] == 3 and result["returned"] == 3
    assert "note" not in result
    assert result["time_basis"] == "utc (MT5)"


def test_closed_only_keeps_last_bar_when_it_is_closed(mt5):
    # Weekend: every row is closed, so the newest row is kept.
    hourly(mt5, utc(2026, 12, 18, 18), 4)
    result = make(now=utc(2026, 12, 19, 12)).get_bars("EURUSD", "H1", count=3)
    assert [b["time_utc"] for b in result["bars"]] == [
        "2026-12-18T19:00:00Z", "2026-12-18T20:00:00Z", "2026-12-18T21:00:00Z"]


def test_closed_only_false_keeps_forming_bar(mt5):
    hourly(mt5, NOW - 30 * 60 - 9 * H1, 10)
    result = make().get_bars("EURUSD", "H1", count=2, closed_only=False)
    assert [b["time_utc"] for b in result["bars"]] == [
        "2026-12-18T09:00:00Z", "2026-12-18T10:00:00Z"]


def test_bar_fields(mt5):
    hourly(mt5, NOW - 30 * 60 - 2 * H1, 3)
    bar = make().get_bars("EURUSD", "H1", count=1)["bars"][0]
    assert set(bar) == {"time_utc", "open", "high", "low", "close", "tick_volume", "spread",
                        "server_utc_offset_hours"}


def test_short_history(mt5):
    hourly(mt5, NOW - 30 * 60 - 4 * H1, 5)
    result = make().get_bars("EURUSD", "H1", count=300)
    assert result["requested"] == 300 and result["returned"] == 4
    assert result["note"] == "terminal history holds 5 H1 bars"


def test_bars_read_failed(mt5):
    result = make().get_bars("EURUSD", "M15")
    assert result["error"] == "MT5 returned no M15 bars for EURUSD"


def test_empty_history(mt5):
    mt5.state.rates[("EURUSD", mt5.TIMEFRAME_D1)] = []
    result = make().get_bars("EURUSD", "D1")
    assert result["error"] == "no D1 history in the terminal for EURUSD"


def test_server_basis_converts_bars_by_new_york_rule(mt5):
    # Raw Monday 00:00 server time, either side of 1 November 2026.
    rows(mt5, [utc(2026, 10, 26), utc(2026, 11, 2)])
    result = make(basis=SERVER_BASIS).get_bars("EURUSD", "H1", count=2)
    assert [(b["time_utc"], b["server_utc_offset_hours"]) for b in result["bars"]] == [
        ("2026-10-25T21:00:00Z", 3), ("2026-11-01T22:00:00Z", 2)]
    assert result["time_basis"] == "OANDA server time converted by New York close rule"


def test_server_basis_bar_before_covered_range_is_an_error(mt5):
    early = utc(2026, 10, 19)  # raw Monday 00:00, a week before the earliest anchor
    rows(mt5, [early, utc(2026, 10, 26)])
    result = make(basis=SERVER_BASIS).get_bars("EURUSD", "H1", count=2)
    assert result["error"] == ("MT5 bar times before 2026-10-25T21:00:00Z cannot be shown "
                               "to be UTC")
    assert result["diagnostic"] == {"raw_epoch": early}
    assert "bars" not in result


def test_utc_basis_returns_old_bars(mt5):
    rows(mt5, [utc(2020, 1, 6)])
    result = make().get_bars("EURUSD", "H1", count=1)
    assert result["bars"][0]["time_utc"] == "2020-01-06T00:00:00Z"


# --- history check (plan section 6, Alex H1 (a)) ------------------------------------

def test_stale_history_is_an_error(mt5):
    # Step 3 case: the newest H1 row is weeks behind the latest tick.
    newest = utc(2026, 10, 26, 23)
    rows(mt5, [newest - H1, newest])
    mt5.state.ticks["EURUSD"] = mt5.tick(NOW)
    result = make().get_bars("EURUSD", "H1", count=1)
    assert result["error"] == (
        "MT5 bars for EURUSD are not up to date yet: the newest bar opens 2026-10-26 23:00 "
        "server time, the latest tick is at 2026-12-18 10:30 server time, 1259.5 h later. "
        "Possible causes: old cached history or a sparse series. Try again in a few seconds")
    assert result["diagnostic"] == {"newest_bar_raw_epoch": newest, "tick_raw_epoch": NOW}
    assert "bars" not in result


def test_history_check_runs_before_any_conversion(mt5):
    # Stale rows outside the covered range report staleness, not the range.
    rows(mt5, [utc(2026, 10, 19)])
    mt5.state.ticks["EURUSD"] = mt5.tick(NOW)
    result = make(basis=SERVER_BASIS).get_bars("EURUSD", "H1", count=1)
    assert result["error"].startswith("MT5 bars for EURUSD are not up to date yet")


def test_weekend_history_passes(mt5):
    # Market closed: last tick Friday 21:59, inside the last H1 bar; request Sunday.
    hourly(mt5, utc(2026, 12, 18, 18), 4)
    mt5.state.ticks["EURUSD"] = mt5.tick(utc(2026, 12, 18, 21, 59))
    result = make(now=utc(2026, 12, 20, 12)).get_bars("EURUSD", "H1", count=3)
    assert result["returned"] == 3


@pytest.mark.parametrize("tick_lag, passes", [(H1 - 1, True), (H1, False)])
def test_m1_lag_floor_is_one_hour(mt5, tick_lag, passes):
    newest = NOW - 2 * H1
    mt5.state.rates[("EURUSD", mt5.TIMEFRAME_M1)] = [mt5.bar(newest)]
    mt5.state.ticks["EURUSD"] = mt5.tick(newest + tick_lag)
    result = make().get_bars("EURUSD", "M1", count=1)
    assert ("error" not in result) is passes


@pytest.mark.parametrize("tick_lag, passes", [(2 * 14400 - 1, True), (2 * 14400, False)])
def test_h4_lag_is_two_bar_lengths(mt5, tick_lag, passes):
    newest = NOW - 3 * 14400
    mt5.state.rates[("EURUSD", mt5.TIMEFRAME_H4)] = [mt5.bar(newest)]
    mt5.state.ticks["EURUSD"] = mt5.tick(newest + tick_lag)
    result = make().get_bars("EURUSD", "H4", count=1)
    assert ("error" not in result) is passes


def test_no_tick_keeps_history_unchecked(mt5):
    # Sol R5-01: without a reference tick the bars MT5 has are returned, with a note.
    rows(mt5, [NOW - 2 * H1])
    mt5.state.ticks.pop("EURUSD")
    result = make().get_bars("EURUSD", "H1", count=1)
    assert result["returned"] == 1
    assert result["history_note"] == ("not checked against a tick: MT5 returned no tick for "
                                      "this symbol")


def test_stale_tick_still_catches_stale_history(mt5):
    # Weekend: the latest tick is two days old, the cached bars are weeks older still.
    rows(mt5, [utc(2026, 10, 26, 23)])
    mt5.state.ticks["EURUSD"] = mt5.tick(utc(2026, 12, 18, 21, 59))
    result = make(now=utc(2026, 12, 20, 12)).get_bars("EURUSD", "H1", count=1)
    assert result["error"].startswith("MT5 bars for EURUSD are not up to date yet")


# --- time basis ------------------------------------------------------------------

@pytest.mark.parametrize("call", [
    lambda t: t.get_tick("EURUSD"),
    lambda t: t.get_bars("EURUSD", "H1"),
])
def test_unresolved_basis_blocks_time_tools(mt5, call):
    mt5.state.symbols["EURUSD"].select = False
    result = call(make(basis=timeconv.UNRESOLVED))
    assert result["error"] == "MT5 time basis is unresolved"
    assert calls(mt5, "symbol_select") == []


@pytest.mark.parametrize("call", [
    lambda t: t.get_tick("EURUSD"),
    lambda t: t.get_bars("EURUSD", "H1"),
])
def test_other_server_is_unverified(mt5, call):
    mt5.state.account.server = "OANDA-Demo"
    result = call(make())
    assert result["error"] == "MT5 time basis is not verified for server OANDA-Demo"


def test_status_unresolved_has_no_offsets(mt5):
    result = make(basis=timeconv.UNRESOLVED).status()
    assert result["time_basis"] == "unresolved"
    assert result["server_utc_offset_hours"] is None
    assert result["offset_measured_at"] is None


def test_status_unverified_server(mt5):
    mt5.state.account.server = "OANDA-Demo"
    result = make().status()
    assert result["time_basis"] == "unverified"
    assert result["server_utc_offset_hours"] is None


def test_status_fields(mt5):
    result = make().status()
    assert result == {
        "source": f"MT5 {SERVER}", "feed": "broker CFD",
        "terminal_connected": True, "account_server": SERVER,
        "terminal_trade_allowed": False, "account_trade_allowed": True,
        "terminal_build": 5430, "time_basis": "utc (MT5)",
        "server_utc_offset_hours": 2, "offset_measured_at": "2026-12-18T10:00:00Z",
    }


# --- symbol info and search ------------------------------------------------------

def test_symbol_info_fields(mt5):
    result = make().get_symbol_info("EURUSD")
    assert result == {
        "source": f"MT5 {SERVER}", "feed": "broker CFD", "symbol": "EURUSD",
        "description": "Euro vs US Dollar", "digits": 5, "point": 0.00001,
        "contract_size": 100000.0, "trade_mode": "full", "session": "unknown",
    }


def test_search_symbols_caps_at_50(mt5):
    from types import SimpleNamespace
    mt5.state.symbols_get_result = tuple(
        SimpleNamespace(name=f"S{i}", description=f"d{i}") for i in range(60))
    result = make().search_symbols("*S*")
    assert len(result["symbols"]) == 50
    assert result["symbols"][0] == {"name": "S0", "description": "d0"}
    assert result["total"] == 60
    assert calls(mt5, "symbols_get") == [("symbols_get", (), {"group": "*S*"})]


def test_search_symbols_failed(mt5):
    result = make().search_symbols("*500*")
    assert result["error"] == "MT5 could not search symbols for *500*"


# --- input checks ----------------------------------------------------------------

@pytest.mark.parametrize("kwargs", [
    {"count": 0}, {"count": 5001}, {"count": True}, {"count": "10"},
])
def test_bad_count(mt5, kwargs):
    result = make().get_bars("EURUSD", "H1", **kwargs)
    assert result["error"] == "count must be a whole number from 1 to 5000"
    assert calls(mt5, "initialize") == []


def test_bad_timeframe(mt5):
    result = make().get_bars("EURUSD", "W1")
    assert result["error"] == "timeframe must be one of M1, M5, M15, M30, H1, H4, D1"
    assert result["mt5_last_error"] is None


@pytest.mark.parametrize("symbol", ["", "   ", None])
def test_bad_symbol(mt5, symbol):
    assert make().get_tick(symbol)["error"] == "symbol must be a non-empty broker symbol name"


def test_bad_pattern(mt5):
    assert make().search_symbols("")["error"] == "pattern must be a non-empty text"


# --- time rule and process list --------------------------------------------------

@pytest.mark.parametrize("raw, expected", [
    (utc(2026, 10, 26), utc(2026, 10, 25, 21)),   # summer side of 1 November 2026
    (utc(2026, 11, 2), utc(2026, 11, 1, 22)),     # winter side
])
def test_monday_midnight_server_time_is_sunday_evening_utc(raw, expected):
    assert timeconv.server_to_utc(raw) == expected


# Week-open EURUSD.sml H1 bars measured on OANDA_Global-Live-1 in plan step 3
# (step3-time-basis-0.0.1.md, 2026-12-18), both sides of three US DST changes.
@pytest.mark.parametrize("raw, expected", [
    (utc(2025, 10, 27), utc(2025, 10, 26, 21)),
    (utc(2025, 11, 3), utc(2025, 11, 2, 22)),
    (utc(2026, 3, 2), utc(2026, 3, 1, 22)),
    (utc(2026, 3, 9), utc(2026, 3, 8, 21)),
    (utc(2026, 10, 26), utc(2026, 10, 25, 21)),
    (utc(2026, 11, 2), utc(2026, 11, 1, 22)),
])
def test_measured_week_opens_convert_to_the_new_york_close(raw, expected):
    assert timeconv.server_to_utc(raw) == expected


def test_current_basis_is_the_step3_measurement():
    basis = timeconv.CURRENT
    assert basis.kind == "server"
    assert basis.server == "OANDA_Global-Live-1"
    assert basis.earliest_anchor_open_utc == utc(2025, 7, 20, 21)
    assert timeconv.server_to_utc(utc(2025, 7, 21)) == basis.earliest_anchor_open_utc
    assert basis.offset_hours == 2


def test_process_list_matches_exact_path_case_insensitively():
    from mt5_quotes_mcp.mt5_read import running_terminal_pids
    listing = [(100, r"c:\program files\oanda metatrader 5\TERMINAL64.EXE"),
               (200, r"C:\Other\terminal64.exe"), (300, None)]

    def processes(name):
        assert name == "terminal64.exe"
        return listing

    assert running_terminal_pids(PATH, list_processes=processes) == {100}
    assert running_terminal_pids(PATH, list_processes=lambda name: []) == set()


class FakeKernel32:
    """Process walk that yields the given (pid, exe) entries, then ends with end_error."""

    def __init__(self, entries, end_error):
        self.entries, self.end_error, self.closed = list(entries), end_error, []

    def CreateToolhelp32Snapshot(self, flags, pid):
        return 77

    def _next(self, snapshot, ref):
        import ctypes
        if not self.entries:
            ctypes.set_last_error(self.end_error)
            return False
        ref._obj.th32ProcessID, ref._obj.szExeFile = self.entries.pop(0)
        return True

    Process32FirstW = Process32NextW = _next

    def OpenProcess(self, access, inherit, pid):
        return 0   # path not readable: None

    def CloseHandle(self, handle):
        self.closed.append(handle)
        return True


@pytest.mark.parametrize("entries", [[], [(100, "terminal64.exe")]])
def test_process_walk_ending_with_an_error_is_a_failed_listing(entries):
    # Sol W32-01: a walk that stops on an error other than ERROR_NO_MORE_FILES (18),
    # first call or after a successful entry, is never treated as the complete list.
    from mt5_quotes_mcp.mt5_read import ToolError, windows_processes
    kernel32 = FakeKernel32(entries, end_error=5)
    with pytest.raises(ToolError) as raised:
        windows_processes("terminal64.exe", kernel32=kernel32)
    assert raised.value.message == ("could not read the Windows process list: "
                                    "process walk ended with error 5")
    assert kernel32.closed == [77]


def test_process_walk_ending_normally_lists_every_match():
    from mt5_quotes_mcp.mt5_read import windows_processes
    kernel32 = FakeKernel32([(100, "terminal64.exe"), (200, "python.exe"),
                             (300, "TERMINAL64.EXE")], end_error=18)
    assert windows_processes("terminal64.exe", kernel32=kernel32) == [(100, None), (300, None)]


@pytest.mark.skipif(sys.platform != "win32", reason="Win32 process listing")
def test_real_process_listing_finds_this_python():
    import os

    from mt5_quotes_mcp.mt5_read import windows_processes
    name = os.path.basename(sys.executable)
    mine = [path for pid, path in windows_processes(name.upper()) if pid == os.getpid()]
    assert len(mine) == 1
    assert mine[0] and os.path.isfile(mine[0]) and mine[0].lower().endswith(name.lower())


def test_app_exposes_exactly_the_five_tools():
    import asyncio

    from mt5_quotes_mcp.server import build_app
    listed = asyncio.run(build_app(make()).list_tools())
    assert sorted(t.name for t in listed) == [
        "get_bars", "get_symbol_info", "get_tick", "search_symbols", "status"]


def test_ten_parallel_callers_in_one_process(mt5):
    # PR5-02: one MCP client, ten callers at once, each get_tick then get_bars (step 7 shape).
    # Without the lock the first shutdown() cut the IPC connection under the others.
    import anyio
    from mcp import Client

    from mt5_quotes_mcp.server import build_app
    mt5.state.read_delay_s = 0.02
    hourly(mt5, NOW - 30 * 60 - 9 * H1, 10)
    tick_s = NOW - 30 * 60 + 60
    mt5.state.history["EURUSD"] = [mt5.tick_row(tick_s * 1000, 1.1, 1.10012, BID | ASK)]
    tools = Tools(PATH, basis=UTC_BASIS, list_pids=lambda path: {100}, now=lambda: NOW,
                  sleep=lambda seconds: None)
    results = []

    async def caller(client):
        for name, args in (("get_tick", {"symbol": "EURUSD"}),
                           ("get_bars", {"symbol": "EURUSD", "timeframe": "H1", "count": 3})):
            reply = await client.call_tool(name, args)
            results.append(json.loads(reply.content[0].text))

    async def burst():
        async with Client(build_app(tools)) as client, anyio.create_task_group() as group:
            for _ in range(10):
                group.start_soon(caller, client)

    anyio.run(burst)
    assert len(results) == 20
    assert [r for r in results if "error" in r] == []
    assert mt5.state.attached_max == 1
