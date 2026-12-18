"""MCP server (mcp 2.x MCPServer): five read-only tools over a running MT5 terminal (TP-US0744 plan sections 3, 6, 7).

Protocol on stdout only; every log line goes to stderr.
"""

import logging
import os
import sys
import time

from . import mt5_read, quotepair, timeconv
from .mt5_read import TIMEFRAMES, TRADE_MODES, ToolError

log = logging.getLogger("mt5_quotes_mcp")

FEED = "broker CFD"
STALE_AFTER_S = 600
# Tick history read for the side times: an hour before the snapshot (a quiet side older
# than that is unverified) and 2 s after it, so the second holding the snapshot is whole.
PAIR_LOOKBACK_S = 3600
PAIR_LOOKAHEAD_S = 2
MAX_BARS = 5000
# A bar can trail the tick time when only the other side of the quote moves; the floor keeps a quiet
# minute from failing M1..M30, and the stale cache seen in step 3 was weeks old.
HISTORY_LAG_FLOOR_S = 3600
MAX_SEARCH_RESULTS = 50
VOLUME_NOTE = "tick_volume counts ticks; real volume is 0 for FX CFDs"
TIME_BASIS_LABELS = {
    "utc": "utc (MT5)",
    "server": "OANDA server time converted by New York close rule",
}


def _server_text(raw_epoch):
    """A raw MT5 epoch as MT5 server clock text; no UTC claim, so no basis is needed."""
    return time.strftime("%Y-%m-%d %H:%M", time.gmtime(raw_epoch)) + " server time"


def _iso_ms(utc_epoch):
    return None if utc_epoch is None else timeconv.iso_utc(utc_epoch, milliseconds=True)


def _check_symbol(symbol):
    if not isinstance(symbol, str) or not symbol.strip():
        raise ToolError("symbol must be a non-empty broker symbol name")
    return symbol.strip()


class Tools:
    """Tool logic. Collaborators are passed in so tests run against a fake terminal."""

    def __init__(self, mt5_path, basis=timeconv.CURRENT,
                 list_pids=mt5_read.running_terminal_pids, now=time.time, sleep=time.sleep):
        self.mt5_path = mt5_path
        self.basis = basis
        self.list_pids = list_pids
        self.now = now
        self.sleep = sleep

    # --- shared steps ------------------------------------------------------------

    def _respond(self, work):
        try:
            return work()
        except ToolError as error:
            log.info("tool error: %s", error.message)
            return error.as_response()

    def _connected_account(self):
        if not mt5_read.terminal_info().connected:
            raise ToolError("MT5 terminal is not connected to the broker server")
        account = mt5_read.account_info()
        if account is None:
            raise mt5_read.mt5_failure("MT5 terminal is not logged in")
        return account

    def _basis_state(self, server):
        if self.basis.kind == "unresolved":
            return "unresolved"
        if server is None or server != self.basis.server:
            return "unverified"
        return self.basis.kind

    def _require_basis(self, server):
        state = self._basis_state(server)
        if state == "unresolved":
            raise ToolError("MT5 time basis is unresolved")
        if state == "unverified":
            raise ToolError(f"MT5 time basis is not verified for server {server}")

    def _to_utc(self, raw_epoch):
        """UTC epoch for a raw MT5 epoch in seconds; never returns an unproven time."""
        if self.basis.kind == "utc":
            return raw_epoch
        converted = timeconv.server_to_utc(raw_epoch)
        if converted < self.basis.earliest_anchor_open_utc:
            first = timeconv.iso_utc(self.basis.earliest_anchor_open_utc)
            raise ToolError(f"MT5 bar times before {first} cannot be shown to be UTC",
                            diagnostic={"raw_epoch": raw_epoch})
        return converted

    def _offset_metadata(self):
        return {"server_utc_offset_hours": self.basis.offset_hours,
                "offset_measured_at": self.basis.offset_measured_at}

    def _symbol_ready(self, symbol, account):
        """Basis check before any Market Watch change, then add the symbol if needed."""
        self._require_basis(account.server)
        info = mt5_read.symbol_info(symbol)
        return info, mt5_read.ensure_in_market_watch(symbol, info, self.sleep)

    @staticmethod
    def _labels(account, symbol=None):
        labels = {"source": f"MT5 {account.server}", "feed": FEED}
        if symbol is not None:
            labels["symbol"] = symbol
        return labels

    # --- tools -------------------------------------------------------------------

    def get_tick(self, symbol):
        def work():
            name = _check_symbol(symbol)
            with mt5_read.attached(self.mt5_path, self.list_pids):
                account = self._connected_account()
                info, added = self._symbol_ready(name, account)
                try:
                    tick, sides = self._read_quote(name, info.digits)
                    tick_utc = self._utc_msc(tick.time_msc)
                    bid_utc = ask_utc = None
                    if sides.reason is None:
                        bid_utc = self._utc_msc(sides.bid_msc)
                        ask_utc = self._utc_msc(sides.ask_msc)
                except ToolError as error:
                    if added:
                        error.extra["market_watch_added"] = True
                    raise
                verified = sides.reason is None
                # The pair is as old as its older side; tick_time_utc never proves age.
                pair_utc = min(bid_utc, ask_utc) if verified else None
                age_s = self.now() - (pair_utc if verified else tick_utc)
                result = {
                    **self._labels(account, name),
                    "bid": tick.bid, "ask": tick.ask, "last": tick.last,
                    "pair_verified": verified,
                    "time_utc": _iso_ms(pair_utc),
                    "age_seconds": age_s if verified else None,
                    "bid_time_utc": _iso_ms(bid_utc),
                    "ask_time_utc": _iso_ms(ask_utc),
                    "tick_time_utc": _iso_ms(tick_utc),
                    "stale": age_s > STALE_AFTER_S,
                    "trade_mode": TRADE_MODES.get(info.trade_mode, str(info.trade_mode)),
                    "market_watch_added": added,
                    **self._offset_metadata(),
                }
                if verified:
                    result["spread_points"] = (tick.ask - tick.bid) / info.point
                else:
                    result["pair_reason"] = sides.reason
                if result["stale"]:
                    result["session"] = "unknown"
                    result["note"] = (f"no quote for {int(age_s // 60)} minutes: market closed, "
                                      "in a session break or illiquid; MT5's Python API does "
                                      "not say which")
                return result
        return self._respond(work)

    @staticmethod
    def _read_quote(symbol, digits):
        """Snapshot and side times (plan 11.3); one re-read when the reason may clear."""
        tick, sides = Tools._read_quote_once(symbol, digits)
        if sides.retry:
            tick, sides = Tools._read_quote_once(symbol, digits)
        return tick, sides

    @staticmethod
    def _read_quote_once(symbol, digits):
        tick = mt5_read.tick(symbol)
        if tick.bid <= 0 or tick.ask <= 0 or tick.ask < tick.bid:
            raise ToolError(f"MT5 has no valid bid/ask for {symbol}", bid=tick.bid, ask=tick.ask)
        t_s = int(tick.time_msc) // 1000
        rows = mt5_read.tick_history(symbol, t_s - PAIR_LOOKBACK_S, t_s + PAIR_LOOKAHEAD_S)
        return tick, quotepair.side_times(tick, rows, mt5_read.TICK_FLAG_BID,
                                          mt5_read.TICK_FLAG_ASK, digits)

    def _utc_msc(self, raw_msc):
        raw_msc = int(raw_msc)
        return self._to_utc(raw_msc // 1000) + (raw_msc % 1000) / 1000

    def get_bars(self, symbol, timeframe, count=300, closed_only=True):
        def work():
            name = _check_symbol(symbol)
            if timeframe not in TIMEFRAMES:
                raise ToolError("timeframe must be one of " + ", ".join(TIMEFRAMES))
            if isinstance(count, bool) or not isinstance(count, int) or not 1 <= count <= MAX_BARS:
                raise ToolError(f"count must be a whole number from 1 to {MAX_BARS}")
            if not isinstance(closed_only, bool):
                raise ToolError("closed_only must be true or false")
            with mt5_read.attached(self.mt5_path, self.list_pids):
                account = self._connected_account()
                _, added = self._symbol_ready(name, account)
                try:
                    bars, held, history_note = self._read_bars(
                        name, timeframe, count, closed_only)
                except ToolError as error:
                    if added:
                        error.extra["market_watch_added"] = True
                    raise
                result = {
                    **self._labels(account, name),
                    "timeframe": timeframe,
                    "time_basis": TIME_BASIS_LABELS[self.basis.kind],
                    "requested": count, "returned": len(bars),
                    "bars": bars,
                    "volume_note": VOLUME_NOTE,
                    "market_watch_added": added,
                }
                if history_note:
                    result["history_note"] = history_note
                if len(bars) < count:
                    result["note"] = f"terminal history holds {held} {timeframe} bars"
                return result
        return self._respond(work)

    @staticmethod
    def _check_history_current(symbol, rows, length_s):
        """Fail when the newest bar trails the latest tick (plan section 6, Alex H1 (a), H2 (a)).

        In steps 3 and 5 a first call per attach served bars from 2026-10-26, the
        terminal's cache before its history synced; the next call was current. Both
        times are raw epochs in the same clock. In a closed market the last tick falls
        inside the last bar, so valid history passes. Every symbol is checked: OANDA
        reports chart mode Last for FX, gold and indices alike (step 5). The latest tick is
        the reference whatever its age (H2, stale tick yes), so weeks-old cached bars are
        caught on a weekend too. The error names the gap and both possible causes.
        """
        try:
            tick_raw = int(mt5_read.tick(symbol).time)
        except ToolError:
            # No reference tick: keep the history MT5 has, unchecked (Sol R5-01).
            return "not checked against a tick: MT5 returned no tick for this symbol"
        newest_raw = int(rows[-1]["time"])
        lag_s = tick_raw - newest_raw
        if lag_s >= max(2 * length_s, HISTORY_LAG_FLOOR_S):
            raise ToolError(f"MT5 bars for {symbol} are not up to date yet: the newest bar opens "
                            f"{_server_text(newest_raw)}, the latest tick is at "
                            f"{_server_text(tick_raw)}, {lag_s / 3600:.1f} h later. "
                            "Possible causes: old cached history or a sparse series. "
                            "Try again in a few seconds",
                            diagnostic={"newest_bar_raw_epoch": newest_raw,
                                        "tick_raw_epoch": tick_raw})
        return None

    def _read_bars(self, symbol, timeframe, count, closed_only):
        """Bars oldest first, the number of rows MT5 held and the history check note.

        One row more than asked: the forming bar, if any, is the last row. A time
        test decides "closed", because over a weekend the last row is already closed.
        """
        rows = mt5_read.rates(symbol, timeframe, count + 1)
        length_s = TIMEFRAMES[timeframe][1]
        history_note = self._check_history_current(symbol, rows, length_s)
        now = self.now()
        bars = []
        for row in rows:
            open_utc = self._to_utc(int(row["time"]))
            if closed_only and open_utc + length_s > now:
                continue
            bars.append({
                "time_utc": timeconv.iso_utc(open_utc),
                "open": float(row["open"]), "high": float(row["high"]),
                "low": float(row["low"]), "close": float(row["close"]),
                "tick_volume": int(row["tick_volume"]), "spread": int(row["spread"]),
                "server_utc_offset_hours": timeconv.server_offset_for_utc(open_utc),
            })
        return bars[-count:], len(rows), history_note

    def get_symbol_info(self, symbol):
        def work():
            name = _check_symbol(symbol)
            with mt5_read.attached(self.mt5_path, self.list_pids):
                account = self._connected_account()
                info = mt5_read.symbol_info(name)
                return {
                    **self._labels(account, name),
                    "description": info.description, "digits": info.digits,
                    "point": info.point, "contract_size": info.trade_contract_size,
                    "trade_mode": TRADE_MODES.get(info.trade_mode, str(info.trade_mode)),
                    # The MT5 Python API has no session functions (Alex, D1 (a)).
                    "session": "unknown",
                }
        return self._respond(work)

    def search_symbols(self, pattern):
        def work():
            if not isinstance(pattern, str) or not pattern.strip():
                raise ToolError("pattern must be a non-empty text")
            with mt5_read.attached(self.mt5_path, self.list_pids):
                account = self._connected_account()
                found = mt5_read.symbols(pattern)
                return {
                    "source": f"MT5 {account.server}", "feed": FEED,
                    "symbols": [{"name": s.name, "description": s.description}
                                for s in found[:MAX_SEARCH_RESULTS]],
                    "total": len(found),
                }
        return self._respond(work)

    def status(self):
        def work():
            with mt5_read.attached(self.mt5_path, self.list_pids):
                terminal = mt5_read.terminal_info()
                account = mt5_read.account_info()
                server = account.server if account is not None else None
                state = self._basis_state(server)
                verified = state in TIME_BASIS_LABELS
                return {
                    "source": f"MT5 {server}" if server else "MT5", "feed": FEED,
                    "terminal_connected": terminal.connected,
                    "account_server": server,
                    "terminal_trade_allowed": terminal.trade_allowed,
                    "account_trade_allowed": account.trade_allowed if account else None,
                    "terminal_build": terminal.build,
                    "time_basis": TIME_BASIS_LABELS.get(state, state),
                    "server_utc_offset_hours": self.basis.offset_hours if verified else None,
                    "offset_measured_at": self.basis.offset_measured_at if verified else None,
                }
        return self._respond(work)


def build_app(tools):
    # mcp 2.x renamed FastMCP to MCPServer (SDK migration guide, "FastMCP renamed to MCPServer").
    from mcp.server.mcpserver import MCPServer

    app = MCPServer("mt5-quotes", version="0.1.1")

    @app.tool()
    def get_tick(symbol: str) -> dict:
        """Latest bid and ask of an exact broker symbol; time_utc is the older side, valid only with pair_verified true."""
        return tools.get_tick(symbol)

    @app.tool()
    def get_bars(symbol: str, timeframe: str, count: int = 300, closed_only: bool = True) -> dict:
        """Bars oldest first (M1 M5 M15 M30 H1 H4 D1), count 1..5000; time_utc is the bar open."""
        return tools.get_bars(symbol, timeframe, count, closed_only)

    @app.tool()
    def get_symbol_info(symbol: str) -> dict:
        """Description, digits, point, contract size and trade mode of a broker symbol."""
        return tools.get_symbol_info(symbol)

    @app.tool()
    def search_symbols(pattern: str) -> dict:
        """Broker symbols matching an MT5 group pattern such as *500*, at most 50."""
        return tools.search_symbols(pattern)

    @app.tool()
    def status() -> dict:
        """Terminal connection, account server, trade switches, build and time basis."""
        return tools.status()

    return app


def main():
    logging.basicConfig(stream=sys.stderr, level=logging.INFO,
                        format="%(asctime)s %(name)s %(levelname)s %(message)s")
    mt5_path = os.environ.get("MT5_PATH", "").strip()
    if not mt5_path:
        log.error("MT5_PATH is required: the terminal64.exe of the MT5 terminal that is running")
        sys.exit(2)
    build_app(Tools(mt5_path)).run()
