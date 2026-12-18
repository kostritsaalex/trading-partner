"""Tool outputs and every state in TP-US0744 plan section 6, against the fake."""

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

def test_tick_fields_on_utc_basis(mt5):
    mt5.state.ticks["EURUSD"] = mt5.tick(NOW - 5, bid=1.1, ask=1.10012)
    result = make().get_tick("EURUSD")
    assert result["source"] == f"MT5 {SERVER}"
    assert result["feed"] == "broker CFD"
    assert result["symbol"] == "EURUSD"
    assert result["bid"] == 1.1 and result["ask"] == 1.10012
    assert result["spread_points"] == pytest.approx(12)
    assert result["time_utc"] == "2026-12-18T10:29:55.000Z"
    assert result["age_seconds"] == pytest.approx(5)
    assert result["stale"] is False
    assert result["server_utc_offset_hours"] == 2
    assert result["offset_measured_at"] == "2026-12-18T10:00:00Z"


def test_tick_read_failed(mt5):
    result = make().get_tick("EURUSD")
    assert result["error"] == "no tick from MT5 for EURUSD"


def test_stale_quote(mt5):
    mt5.state.ticks["EURUSD"] = mt5.tick(NOW - 11 * 60)
    result = make().get_tick("EURUSD")
    assert result["stale"] is True
    assert result["session"] == "unknown"
    assert result["note"] == ("no quote for 11 minutes: market closed, in a session break "
                              "or illiquid; MT5's Python API does not say which")


def test_tick_on_server_basis_is_converted(mt5):
    # Server time is UTC+2 in December (US standard time).
    mt5.state.ticks["EURUSD"] = mt5.tick(NOW + 2 * H1 - 5)
    result = make(basis=SERVER_BASIS).get_tick("EURUSD")
    assert result["time_utc"] == "2026-12-18T10:29:55.000Z"
    assert result["age_seconds"] == pytest.approx(5)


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
        "Possible causes: old cached history (a call a few seconds later is usually current) "
        "or a sparse series (keeps failing)")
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
    from types import SimpleNamespace

    from mt5_quotes_mcp.mt5_read import running_terminal_pids
    listing = ('[{"ProcessId":100,"ExecutablePath":"c:\\\\program files\\\\oanda metatrader 5'
               '\\\\TERMINAL64.EXE"},{"ProcessId":200,"ExecutablePath":"C:\\\\Other\\\\terminal64.exe"},'
               '{"ProcessId":300,"ExecutablePath":null}]')

    def run(*args, **kwargs):
        return SimpleNamespace(stdout=listing)

    assert running_terminal_pids(PATH, run=run) == {100}
    assert running_terminal_pids(PATH, run=lambda *a, **k: SimpleNamespace(stdout="")) == set()


def test_app_exposes_exactly_the_five_tools():
    import asyncio

    from mt5_quotes_mcp.server import build_app
    listed = asyncio.run(build_app(make()).list_tools())
    assert sorted(t.name for t in listed) == [
        "get_bars", "get_symbol_info", "get_tick", "search_symbols", "status"]
