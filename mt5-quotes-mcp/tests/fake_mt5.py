"""Stand-in for the MetaTrader5 package, so tests run on any PC without a terminal.

Only the calls and constants the server may use exist here; anything else is an
AttributeError, the same as a forbidden call would be in review.
"""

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

SYMBOL_CHART_MODE_BID = 0
SYMBOL_CHART_MODE_LAST = 1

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
            select=True, visible=True, chart_mode=SYMBOL_CHART_MODE_BID),
    }
    state.ticks = {}
    state.rates = {}
    state.select_result = True
    state.tick_after_select = None
    state.symbols_get_result = None


reset()


def _record(name, *args, **kwargs):
    state.calls.append((name, args, kwargs))


def initialize(*args, **kwargs):
    _record("initialize", *args, **kwargs)
    if state.initialize_result:
        state.initialized = True
    else:
        state.last_error = (-10003, "IPC initialize failed")
    return state.initialize_result


def shutdown():
    _record("shutdown")
    state.initialized = False
    return True


def last_error():
    return state.last_error


def terminal_info():
    _record("terminal_info")
    return state.terminal


def account_info():
    _record("account_info")
    return state.account


def symbol_info(symbol):
    _record("symbol_info", symbol)
    info = state.symbols.get(symbol)
    if info is None:
        state.last_error = (-1, "Terminal: Call failed")
    return info


def symbol_info_tick(symbol):
    _record("symbol_info_tick", symbol)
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
    if state.symbols_get_result is None:
        state.last_error = (-1, "Terminal: Call failed")
    return state.symbols_get_result


def copy_rates_from_pos(symbol, timeframe, start_pos, count):
    _record("copy_rates_from_pos", symbol, timeframe, start_pos, count)
    rates = state.rates.get((symbol, timeframe))
    if rates is None:
        state.last_error = (-1, "Terminal: Call failed")
        return None
    return rates[-count:]


def tick(time_s, bid=1.1, ask=1.10012, last=0.0):
    """Build a tick the way MT5 returns it (raw epoch seconds and ms)."""
    return SimpleNamespace(time=time_s, time_msc=time_s * 1000, bid=bid, ask=ask, last=last)


def bar(time_s, price=1.1):
    """Build one rates row as a mapping, the way a NumPy record is read by name."""
    return {"time": time_s, "open": price, "high": price + 0.001, "low": price - 0.001,
            "close": price, "tick_volume": 100, "spread": 12, "real_volume": 0}
