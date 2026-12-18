"""The only module that imports MetaTrader5. Read calls only (TP-US0744 plan section 4).

tests/test_read_only.py scans this file: no trading call, no credentials, and
symbol_select only as (symbol, True).
"""

import ctypes
import os
import threading
import time
from contextlib import contextmanager
from ctypes import wintypes

import MetaTrader5 as mt5

TIMEFRAMES = {
    "M1": (mt5.TIMEFRAME_M1, 60),
    "M5": (mt5.TIMEFRAME_M5, 300),
    "M15": (mt5.TIMEFRAME_M15, 900),
    "M30": (mt5.TIMEFRAME_M30, 1800),
    "H1": (mt5.TIMEFRAME_H1, 3600),
    "H4": (mt5.TIMEFRAME_H4, 14400),
    "D1": (mt5.TIMEFRAME_D1, 86400),
}

TRADE_MODES = {
    mt5.SYMBOL_TRADE_MODE_DISABLED: "disabled",
    mt5.SYMBOL_TRADE_MODE_LONGONLY: "long-only",
    mt5.SYMBOL_TRADE_MODE_SHORTONLY: "short-only",
    mt5.SYMBOL_TRADE_MODE_CLOSEONLY: "close-only",
    mt5.SYMBOL_TRADE_MODE_FULL: "full",
}

FIRST_TICK_WAIT_S = 2.0
FIRST_TICK_POLL_S = 0.1

# Change bits of a tick (MqlTick flags): which side a history row or the snapshot moved.
TICK_FLAG_BID = mt5.TICK_FLAG_BID
TICK_FLAG_ASK = mt5.TICK_FLAG_ASK

# MetaTrader5 holds one IPC connection per process, and shutdown() closes it for every
# thread. Step 7 (TP-US0744 plan 11.1): ten parallel calls in one server got 18 of 20
# "No IPC connection". One call at a time per process; other processes are unaffected.
_CONNECTION = threading.Lock()


class ToolError(Exception):
    """A failure the tool reports as {"error": ..., "mt5_last_error": ...}."""

    def __init__(self, message, last_error=None, **extra):
        super().__init__(message)
        self.message = message
        self.last_error = list(last_error) if last_error is not None else None
        self.extra = extra

    def as_response(self):
        return {"error": self.message, "mt5_last_error": self.last_error, **self.extra}


def mt5_failure(message, **extra):
    """ToolError carrying last_error(), read right after the failing call."""
    return ToolError(message, mt5.last_error(), **extra)


TERMINAL_EXE = "terminal64.exe"
_SNAPPROCESS = 0x2
_QUERY_LIMITED_INFORMATION = 0x1000
_INVALID_HANDLE = ctypes.c_void_p(-1).value
_ERROR_NO_MORE_FILES = 18


class _ProcessEntry(ctypes.Structure):
    _fields_ = [("dwSize", wintypes.DWORD), ("cntUsage", wintypes.DWORD),
                ("th32ProcessID", wintypes.DWORD), ("th32DefaultHeapID", ctypes.c_size_t),
                ("th32ModuleID", wintypes.DWORD), ("cntThreads", wintypes.DWORD),
                ("th32ParentProcessID", wintypes.DWORD), ("pcPriClassBase", ctypes.c_long),
                ("dwFlags", wintypes.DWORD), ("szExeFile", ctypes.c_wchar * 260)]


def windows_processes(exe_name, kernel32=None):
    """(pid, full path or None) of every running process named exe_name (case-insensitive).

    Win32 through ctypes (Alex, plan 11.6): the PowerShell listing it replaces took most of
    the ~1.6 s per call. A path that cannot be read (another user's process) is None. The
    walk must end with ERROR_NO_MORE_FILES; any other end is a failed listing, never a
    partial one (Sol W32-01). kernel32 is passed in by tests only.
    """
    if kernel32 is None:
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
        kernel32.OpenProcess.restype = wintypes.HANDLE
    snapshot = kernel32.CreateToolhelp32Snapshot(_SNAPPROCESS, 0)
    if snapshot in (None, _INVALID_HANDLE):
        raise ToolError("could not read the Windows process list: "
                        f"CreateToolhelp32Snapshot error {ctypes.get_last_error()}")
    found = []
    try:
        entry = _ProcessEntry()
        entry.dwSize = ctypes.sizeof(_ProcessEntry)
        more = kernel32.Process32FirstW(snapshot, ctypes.byref(entry))
        while more:
            if entry.szExeFile.lower() == exe_name.lower():
                found.append((entry.th32ProcessID, _image_path(kernel32, entry.th32ProcessID)))
            more = kernel32.Process32NextW(snapshot, ctypes.byref(entry))
        ended_by = ctypes.get_last_error()
        if ended_by != _ERROR_NO_MORE_FILES:
            raise ToolError("could not read the Windows process list: "
                            f"process walk ended with error {ended_by}")
    finally:
        kernel32.CloseHandle(snapshot)
    return found


def _image_path(kernel32, pid):
    handle = kernel32.OpenProcess(_QUERY_LIMITED_INFORMATION, False, pid)
    if not handle:
        return None
    try:
        size = wintypes.DWORD(32768)
        buffer = ctypes.create_unicode_buffer(size.value)
        if not kernel32.QueryFullProcessImageNameW(handle, 0, buffer, ctypes.byref(size)):
            return None
        return buffer.value
    finally:
        kernel32.CloseHandle(handle)


def running_terminal_pids(mt5_path, list_processes=windows_processes):
    """PIDs of running terminal64.exe processes at exactly mt5_path (case-insensitive)."""
    wanted = os.path.normcase(os.path.abspath(mt5_path))
    return {pid for pid, path in list_processes(TERMINAL_EXE)
            if path and os.path.normcase(os.path.abspath(path)) == wanted}


@contextmanager
def attached(mt5_path, list_pids):
    """Attach to the terminal already running at mt5_path; never start one on purpose.

    initialize() starts MT5 when none runs, so the process list is checked first.
    The residual window between that check and initialize() is accepted (Alex, D3 (a)).
    The whole interval, from the first process check to shutdown(), holds _CONNECTION:
    a parallel call in the same process waits instead of losing the connection.
    """
    with _CONNECTION:
        before = list_pids(mt5_path)
        if not before:
            raise ToolError("MT5 terminal is not running")
        if not mt5.initialize(mt5_path):
            raise mt5_failure("could not attach to the MT5 terminal")
        try:
            if list_pids(mt5_path) != before:
                raise ToolError("MT5 changed processes during attach. The Python connection "
                                "was closed. Check whether MT5 is still running.")
            yield
        finally:
            # Closes the Python connection only; the terminal stays open.
            mt5.shutdown()


def terminal_info():
    info = mt5.terminal_info()
    if info is None:
        raise mt5_failure("could not read MT5 terminal information")
    return info


def account_info():
    """Account of the logged-in terminal, or None when not logged in."""
    return mt5.account_info()


def symbol_info(symbol):
    info = mt5.symbol_info(symbol)
    if info is None:
        raise mt5_failure(f"MT5 does not know the symbol {symbol}; "
                          "use search_symbols to find the broker's name")
    return info


def ensure_in_market_watch(symbol, info, sleep=time.sleep):
    """Add the symbol to Market Watch when it is not selected; return True if added.

    Never deselects or hides anything (Alex, D2 (c): add and leave).
    """
    if info.select:
        return False
    if not mt5.symbol_select(symbol, True):
        raise mt5_failure(f"MT5 refused to add {symbol} to Market Watch")
    waited = 0.0
    while waited < FIRST_TICK_WAIT_S:
        tick = mt5.symbol_info_tick(symbol)
        if tick is not None and tick.time:
            break
        sleep(FIRST_TICK_POLL_S)
        waited += FIRST_TICK_POLL_S
    return True


def tick(symbol):
    result = mt5.symbol_info_tick(symbol)
    if result is None or not result.time:
        raise mt5_failure(f"no tick from MT5 for {symbol}")
    return result


def tick_history(symbol, from_s, to_s):
    """Every tick row (bid/ask and last changes) from from_s to to_s, raw epoch seconds.

    A time range has no row count, so the newest rows cannot be cut off (Grok, plan 0.0.15).
    """
    rows = mt5.copy_ticks_range(symbol, from_s, to_s, mt5.COPY_TICKS_ALL)
    if rows is None:
        raise mt5_failure(f"MT5 returned no tick history for {symbol}")
    return rows


def rates(symbol, timeframe_name, count):
    """Newest `count` rows, oldest first; raises on None and on zero rows."""
    rows = mt5.copy_rates_from_pos(symbol, TIMEFRAMES[timeframe_name][0], 0, count)
    if rows is None:
        raise mt5_failure(f"MT5 returned no {timeframe_name} bars for {symbol}")
    if len(rows) == 0:
        raise mt5_failure(f"no {timeframe_name} history in the terminal for {symbol}")
    return rows


def symbols(pattern):
    found = mt5.symbols_get(group=pattern)
    if found is None:
        raise mt5_failure(f"MT5 could not search symbols for {pattern}")
    return found
