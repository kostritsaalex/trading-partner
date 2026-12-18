"""Stand-in for the MetaTrader5 package, so tests run on any PC without a terminal.

Only the calls and constants the server may use exist here; anything else is an
AttributeError, the same as a forbidden call would be in review.
"""

import time
from types import SimpleNamespace

TIMEFRAME_M1 = 1
TIMEFRAME_M5 = 5
TIMEFRAME_M15 = 15
TIMEFRAME_M30 = 30
TIMEFRAME_H1 = 16385
TIMEFRAME_H4 = 16388
TIMEFRAME_D1 = 16408

SYMBOL_TRADE_MODE_DISABLED = 0
SYMBOL_TRADE_MODE_LONGONLY = 1
SYMBOL_TRADE_MODE_SHORTONLY = 2
SYMBOL_TRADE_MODE_CLOSEONLY = 3
SYMBOL_TRADE_MODE_FULL = 4

COPY_TICKS_ALL = -1
TICK_FLAG_BID = 2
TICK_FLAG_ASK = 4

NO_IPC = (-10004, "No IPC connection")

state = SimpleNamespace()


def reset():
    """Healthy terminal: connected, logged in, EURUSD selected with a tick."""
    state.calls = []
    state.initialize_result = True
    state.initialized = False
    state.last_error = (1, "Success")
    state.terminal = SimpleNamespace(connected=True, trade_allowed=False, build=5430)
    state.account = SimpleNamespace(server="OANDA-One-MT5", trade_allowed=True)
    state.symbols = {
        "EURUSD": SimpleNamespace(
            name="EURUSD", description="Euro vs US Dollar", digits=5, point=0.00001,
            trade_contract_size=100000.0, trade_mode=SYMBOL_TRADE_MODE_FULL,
            select=True, visible=True),
    }
    state.ticks = {}
    state.history = {}
    state.rates = {}
    state.select_result = True
    state.tick_after_select = None
    state.symbols_get_result = None
    # One IPC connection per process, as in MetaTrader5: shutdown() closes it for every
    # thread (step 7). attached_now / attached_max count calls between initialize and
    # shutdown; read_delay_s widens the window so overlapping calls show up.
    state.attached_now = 0
    state.attached_max = 0
    state.read_delay_s = 0.0


reset()


def _record(name, *args, **kwargs):
    state.calls.append((name, args, kwargs))


def initialize(*args, **kwargs):
    _record("initialize", *args, **kwargs)
    if state.initialize_result:
        state.initialized = True
        state.attached_now += 1
        state.attached_max = max(state.attached_max, state.attached_now)
    else:
        state.last_error = (-10003, "IPC initialize failed")
    return state.initialize_result


def shutdown():
    _record("shutdown")
    if state.initialized:
        state.attached_now -= 1
    state.initialized = False
    return True


def _connected():
    """False, with last_error -10004, for a read after shutdown (measured in step 7)."""
    if not state.initialized:
        state.last_error = NO_IPC
        return False
    return True


def last_error():
    return state.last_error


def terminal_info():
    _record("terminal_info")
    time.sleep(state.read_delay_s)
    if not _connected():
        return None
    return state.terminal


def account_info():
    _record("account_info")
    if not _connected():
        return None
    return state.account


def symbol_info(symbol):
    _record("symbol_info", symbol)
    if not _connected():
        return None
    info = state.symbols.get(symbol)
    if info is None:
        state.last_error = (-1, "Terminal: Call failed")
    return info


def symbol_info_tick(symbol):
    _record("symbol_info_tick", symbol)
    if not _connected():
        return None
    tick = state.ticks.get(symbol)
    if tick is None:
        state.last_error = (-1, "Terminal: Call failed")
    return tick


def symbol_select(symbol, enable):
    _record("symbol_select", symbol, enable)
    if not state.select_result:
        state.last_error = (-1, "Terminal: Call failed")
        return False
    state.symbols[symbol].select = True
    if state.tick_after_select is not None:
        state.ticks[symbol] = state.tick_after_select
    return True


def symbols_get(group=None):
    _record("symbols_get", group=group)
    if not _connected():
        return None
    if state.symbols_get_result is None:
        state.last_error = (-1, "Terminal: Call failed")
    return state.symbols_get_result


def copy_rates_from_pos(symbol, timeframe, start_pos, count):
    _record("copy_rates_from_pos", symbol, timeframe, start_pos, count)
    if not _connected():
        return None
    rates = state.rates.get((symbol, timeframe))
    if rates is None:
        state.last_error = (-1, "Terminal: Call failed")
        return None
    return rates[-count:]


def copy_ticks_range(symbol, date_from, date_to, flags):
    """Rows of state.history[symbol] from date_from to date_to (raw epoch seconds).

    No entry: no ticks in the range. An entry of None: the call failed.
    """
    _record("copy_ticks_range", symbol, date_from, date_to, flags)
    if not _connected():
        return None
    rows = state.history.get(symbol, [])
    if rows is None:
        state.last_error = (-1, "Terminal: Call failed")
        return None
    return [r for r in rows if date_from * 1000 <= r["time_msc"] < (date_to + 1) * 1000]


def tick(time_s, bid=1.1, ask=1.10012, last=0.0, flags=TICK_FLAG_BID | TICK_FLAG_ASK,
         time_msc=None):
    """Build a tick the way MT5 returns it (raw epoch seconds and ms, change flags)."""
    msc = time_s * 1000 if time_msc is None else time_msc
    return SimpleNamespace(time=msc // 1000, time_msc=msc, bid=bid, ask=ask, last=last,
                           flags=flags)


def tick_row(time_msc, bid, ask, flags):
    """One copy_ticks_range row as a mapping, the way a NumPy record is read by name."""
    return {"time_msc": time_msc, "bid": bid, "ask": ask, "flags": flags}


def bar(time_s, price=1.1):
    """Build one rates row as a mapping, the way a NumPy record is read by name."""
    return {"time": time_s, "open": price, "high": price + 0.001, "low": price - 0.001,
            "close": price, "tick_volume": 100, "spread": 12, "real_volume": 0}
