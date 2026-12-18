# mt5-quotes-mcp

Canonical: install, configuration, run and smoke check of the read-only MT5 quotes server (TP-US0744).

A read-only MCP server that serves quotes and bars from Alex's running MetaTrader 5 terminal.
It is the first source for quotes and bars in the trading-partner and market-data skills on
Alex's PC; TradingView is their fallback (TP-US0747, MD-US0749). It runs over stdio on Alex's
PC only. Cloud agents (claude.ai and cloud sessions) cannot reach it and stay on TradingView.
A remote transport is the follow-up story TP-US0745.

## What it does and does not do

| Tool | Returns |
| --- | --- |
| `get_tick` | bid, ask, last, `pair_verified`, `time_utc` and `age_seconds` of the older side, `bid_time_utc`, `ask_time_utc`, `tick_time_utc`, `spread_points` (verified pairs only), `stale` |
| `get_bars` | M1 M5 M15 M30 H1 H4 D1, `count` 1..5000, oldest first, `time_utc` = bar open, closed bars only by default |
| `get_symbol_info` | description, digits, point, contract size, trade mode, `session: "unknown"` |
| `search_symbols` | broker symbols for an MT5 pattern such as `*500*`, at most 50 |
| `status` | terminal connection, account server, both trade-allowed switches, build, time basis and offset |

- **No trading.** The code has no order, position or order/deal history function, and
  `tests/test_read_only.py` fails if one appears. It never logs in. It attaches to the
  terminal that is already running and calls `initialize` with the terminal path only, never
  with a login, password or server.
- **It never starts MT5 on purpose.** If no `terminal64.exe` at `MT5_PATH` is running, every
  tool answers "MT5 terminal is not running". There is a window of milliseconds between that
  check and the attach in which MT5 could close. If that happens, `initialize` starts it again
  on the last account, and the server reports that the process changed. Alex accepted this
  risk (TP-US0744, D3 (a)).
- **Market Watch:** when a symbol is not in Market Watch, the server adds it and leaves it there.
  The response then carries `market_watch_added: true`. It never removes or hides a symbol.
- **Sessions:** the MT5 Python API has no session data. `session` is always `"unknown"`. A
  quote older than 10 minutes comes back with `stale: true` and the sentence "market closed,
  in a session break or illiquid".
- **Stale history:** the first bar read after an attach can come from MT5's cache, weeks old,
  before the history syncs (TP-US0744 steps 3 and 5). `get_bars` compares the newest bar
  with the latest tick, whatever the tick's age, so old cache is caught on a weekend too. When
  the bar trails by two bar lengths and at least an hour, it answers "MT5 bars for <symbol> are
  not up to date yet" with both times in server clock, the gap in hours and the two possible
  causes: old cached history or a sparse series. `diagnostic` holds both raw epochs. After a cache
  sync the second call is current (UK100 in step 5). A sparse series keeps failing
  (SPX_CFD.UK, 47.6 h behind its tick, both calls). With no tick at all, the bars come back
  unchecked with a `history_note`.
- **Quote age (PR5-01):** the tick snapshot's time is the newest change of any field, and
  OANDA moves Last, bid and ask in separate ticks (step 7: half the rows move only Last). So
  `get_tick` reads the tick history for the hour before the snapshot and takes, per side, the
  last change at or before it: the snapshot's own time only for a side the snapshot flags, else
  the newest change strictly before it. Rows after the snapshot never count. `time_utc` and
  `age_seconds` are the older side. On US500 and US100 the BID+ASK history row sits a fixed
  step inside the snapshot on each side (step 8); a snapshot that flags both sides therefore
  also verifies against a row at its time with both side bits and the same mid (equal gaps at
  the symbol's digits). When the history does not reach the snapshot or disagrees
  with it, the server reads once more; if that fails, or a side did not change in the hour, the
  answer has `pair_verified: false`, `pair_reason`, no `spread_points` and `time_utc` null.
  `tick_time_utc` is the snapshot time and never proves a quote's age. A bid or ask of zero or
  below, or ask below bid, is an error.
- **Parallel calls:** MetaTrader5 keeps one connection per process, and `shutdown` closes it
  for every thread. Calls in one server process take turns (one lock over attach, read and
  shutdown), so ten parallel calls wait instead of failing (step 7: 18 of 20 failed without
  it). Separate server processes each keep their own connection.
- **Volume:** `tick_volume` counts ticks. Real volume is 0 for FX CFDs.
- **Prices are broker CFD prices** (OANDA). Index CFDs differ from the cash index.

## Time

Every `time_utc` is UTC. OANDA's MT5 clock is New York time + 7 h, which is UTC + 3 h while the
US is on daylight time and UTC + 2 h on standard time. The server converts by that rule for
each bar. Step 3 of TP-US0744 verified it on the server **`OANDA_Global-Live-1`** only:
74 week-open EURUSD H1 bars, both sides of three US clock changes, and a live tick within
0.22 s of the PC clock (ticket folder, `step3-time-basis-0.0.1.md`).

- A terminal logged in to any other server, a demo included, gets the error "MT5 time basis is
  not verified for server <name>" from every tool that returns a time. `status` still answers.
  The fix is to measure that server the same way and add it in `timeconv.py`.
- Bars that open before 2025-07-20 21:00 UTC give the error "MT5 bar times before ... cannot be
  shown to be UTC". This is the first measured week.

## Install (Windows)

Needs Python 3.11 or newer, 64-bit, and [uv](https://docs.astral.sh/uv/). The MetaTrader5
package exists for Windows only. From the repository root:

```powershell
cd mt5-quotes-mcp
uv venv
uv pip install -e ".[test]"
.venv\Scripts\python -m pytest -p no:cacheprovider
```

The tests use a fake MT5 and need no terminal.

## Configure

`MT5_PATH` is required. It is the full path of the `terminal64.exe` that is **already
running**. This matters when more than one MT5 is installed. On Alex's PC:

```
C:\Program Files\OANDA Global MetaTrader 5 Terminal\terminal64.exe
```

To find it, open Task Manager, right-click MetaTrader 5, then choose "Open file location".

The server's name is `mt5-quotes`, in the MCP entries and in mcporter (`mcporter call
mt5-quotes.status`, checked by Alex on 2026-12-18). Codex has no mt5-quotes MCP entry: it reaches
the server through mcporter, with `require_escalated`, because the Windows sandbox cannot read
the base Python. How agents choose a route: market-data, "Find your route".

## Run

The server speaks MCP over stdio. Protocol goes to stdout and logs to stderr. Run either form
from any directory, with `MT5_PATH` set:

```powershell
<repo>\mt5-quotes-mcp\.venv\Scripts\python.exe -m mt5_quotes_mcp
uv run --directory <repo>\mt5-quotes-mcp python -m mt5_quotes_mcp
```

Add it to Claude Code (the Claude agents in Buzz):

```powershell
claude mcp add --scope user mt5-quotes --env "MT5_PATH=C:\Program Files\OANDA Global MetaTrader 5 Terminal\terminal64.exe" -- "<repo>\mt5-quotes-mcp\.venv\Scripts\python.exe" -m mt5_quotes_mcp
```

Other harnesses take the same three parts in their own MCP config: the command (the venv
`python.exe`), the arguments `-m mt5_quotes_mcp` and the environment variable `MT5_PATH`.

## Smoke check

With MT5 running and logged in:

1. `status`: `terminal_connected: true`, `account_server: "OANDA_Global-Live-1"`, and a
   `time_basis` that is not "unverified".
2. `search_symbols` with `*EURUSD*`. On this account the broker symbol is `EURUSD.sml`.
3. `get_tick` for `EURUSD.sml`. When the market is open, `pair_verified` is true, `time_utc`
   is within a minute of the PC's UTC clock and `stale` is false.
4. `get_bars` for `EURUSD.sml`, `H1`, `count` 3. The raw times on the MT5 chart are server
   time; `time_utc` is 2 h earlier in US winter and 3 h earlier in US summer.

## Limits

- The terminal must be running and logged in. If the PC sleeps or MT5 is closed, every tool
  answers with an error and the skills move to TradingView.
- The server reads only the terminal it attaches to, on whatever account that terminal has
  open.
