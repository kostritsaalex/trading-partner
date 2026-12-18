# Research: what to fetch, in order

Read this during step 3 of `SKILL.md`. Tool names are the market-data suffixes; market-data says
how your harness calls them (MCP tool or `mcporter call tradingview-sbox.tradingview-mcp-<tool>`)
and which feed to use (OANDA first).

## Order

| Priority | Check | Tool |
|---|---|---|
| 1. Required | The exact symbol and feed; `close`, `bid`, `ask`, `update_mode`, `update_time` | `tv-get-symbol-data` with `columns=["close","bid","ask","update_mode","update_time"]` |
| 1. Required | Price age: the latest M1 bars of the same symbol (M5 if M1 is not available), a few bars | `tv-get-ohlcv`, see "Freshness" |
| 1. Required | Bars on the signal TF and the controlling higher TF (intraday H4, swing D1, scalp H1: `references/scalp.md`), plus any other frame you judge useful (M15, H1, H4, D1; W1 when a weekly level bounds the trade). About 150 bars each | `tv-get-ohlcv`; reuse the same bars for structure, levels and ATR(14) |
| 1. Required | Mark: trigger, invalidation, nearest opposing level, prior day and week high and low; the current session (Asia, London, New York) and how near its open or close is, in words, with no price taken from a session name; compare the distance to take 1 with the recent daily range | from the bars above, no extra calls |
| 2. Required | Calendar over the exposure window, one call per leg (EURUSD: EU/EUR, then US/USD; gold and US indices: US/USD); add a named outside event only when it drives the trade | `tv-get-economic-calendar`, see "Calendar coverage" |
| 3. When warranted | Unscheduled news: a large unexplained move, a named catalyst, or a gap | `tv-get-news` for the symbol, `limit` 5 to 10; `tv-get-news-story` only if a headline would change the verdict |
| 4. Optional | One context check tied to the thesis: DXY for USD pairs (`TVC:DXY`), a related pair, or VIX (`TVC:VIX`) only for an equity-risk thesis with a plausible FX link | one batch call where possible |

`tv-get-technicals-rating` is not used: it repeats the price you already have and adds a score
input with no decision behind it.

## Calendar coverage

The calendar answers `{"result": [...], "status": "ok"}`. Nothing in the answer, and nothing in the
gateway's documentation, guarantees that it lists every event in the window: no source the team
can reach gives that guarantee. Alex decided on 2026-12-17 (TP-US0735, PR1-02): a successful
answer per leg over the whole window counts as coverage, and he accepts the residual risk.

1. One call per leg: `countries` and `currencies` of that leg only, `date_from` and `date_to` the
   exposure window in UTC (RFC3339), `min_importance=0` (medium and high; -1 is all, 1 is high only). The calendar reaches about 31 days
   forward; a window past that is a gap.
2. The leg is **covered** when its call returned `status` `ok` for exactly that window. Its events
   inside the window with `importance` 1 (high) are the ones that cap; `importance` 0 (medium)
   does not cap and need not be listed, unless Alex named that release (Alex, 2026-12-17: only
   high-impact news matters). Only when `result` is empty: write "verified empty (provider answer)" for that leg in
   CHECKED. Rows came back and none has importance 1: write "status ok, no importance-1 release"
   (name a medium row only when Alex named that release).
3. A failed call (an OAuth error included), a `status` other than `ok`, or a window shorter than
   the exposure window: try the fallback once. Open the ForexFactory calendar
   (https://www.forexfactory.com/calendar, or its weekly export
   https://nfs.faireconomy.media/ff_calendar_thisweek.json) with any web tool you have, for
   example the agent-reach skill. The export is a JSON list of events with `title`, `country` (the
   currency code, for example `USD`), `date` (ISO 8601 with its UTC offset, US Eastern) and
   `impact` (`High`, `Medium`, `Low`); measured 2026-12-18, 131 events. Its `High` (red) events
   for the leg's currency are the ones that cap; convert their times to UTC. It covers the
   current week only, so a window into next week is unchecked past Saturday. Name the source in
   CHECKED.
4. Neither source answered for a leg: rate normally, with no cap from the missing calendar
   (Alex, 2026-12-18), and write `(calendar not available)` after the score on the VERDICT line.
   In CHECKED, name both attempts and what came back; in AGAINST, one line: "High-impact releases
   in the window are unchecked." A release you know of from news still counts.
5. A calendar can omit an event. Keep one line in AGAINST whenever a leg has no high-impact event:
   "Calendar completeness is not guaranteed; an unlisted release is possible."

Include a linked decision or press conference (a rate decision and its press conference) as one
event sequence. A tentative time of a high-impact release counts as inside the window if it
could be.

## Freshness

Judge age at verdict time, not at fetch time. The limits are a proposal, not calibrated:

| Style | Price age limit | Evidence |
|---|---|---|
| Swing | 15 minutes | Bar reference, M1 first, M5 second |
| Intraday | 5 minutes | Bar reference, M1 first, M5 second |
| Scalp | At the decision | A verified quote only (`references/scalp.md`); no bar reference |

**Bar reference.** Take the latest populated bar of the same symbol and feed. A bar's time is its
open time, so the price it carries is at most (verdict time minus bar open) old: that is the age
bound. Use M1; if M1 is unavailable, M5 under the same limit (an M5 bar's bound is larger, so it
passes less often). If the bound is over the limit, the price age is not proven and the verdict is
UNRATED. Report the interval, the bar open time, the bound, the limit and the retrieval time. Keep
a still-forming bar apart from the closed bars used for structure.

**`update_time`.** Report it as `update_time`, with `update_mode`, in CHECKED. Which field it
timestamps is not verified (README, Measurements), so it does not prove the age of `close`,
`bid` or `ask` and never clears the freshness gate on its own. `update_mode` other than
`streaming` is a delayed feed: UNRATED.

**No screener data.** `tv-get-symbol-data` answers "no data" for some CFD symbols, measured
2026-12-18 on `OANDA:SPX500USD`, `OANDA:NAS100USD` and `CAPITALCOM:US500`. The one delayed feed
measured lagged 10 minutes (`SP:SPX`, `delayed_streaming_600`; delays shorter than that are not
ruled out), so an M1 bar of the same symbol that opened at most 2 minutes before the verdict
stands in for `update_mode` for this rating; a swing's 15-minute age limit is too wide for this
proof. The bar proves the age bound, not the feed's update mode.
- Only a symbol-specific "no data" answer opens this path. An OAuth, transport or other failed
  call, or an explicit delayed `update_mode`, keeps the `SKILL.md` section 4 rule: UNRATED.
- Fetch (or refresh) the M1 bar last, just before the verdict, so the research time does not age
  it. Compare its open time with the actual verdict time.
- CHECKED: "symbol data: no data. Same-symbol M1 open HH:MM Kyiv, age at most N s at verdict,
  qualifies under the M1 rule. Update mode unavailable."
- Use that bar's close as the market-now chart reference (`SKILL.md` section 5): ratio and fill
  limit `gross of spread` (plus any other unseen costs) unless Alex gave his spread, which is then
  deducted, and a TAKE only on a fresh broker ask or
  bid inside the interval with the trigger holding.
- Do not switch to another symbol for the quote.

## Costs

- Spread comes only from `bid` and `ask` of one `tv-get-symbol-data` answer, or from figures Alex
  supplies. An OHLC close cannot show a spread. Its time is not verified (see `update_time`), so
  label it "spread from the bid/ask snapshot".
- Deduct each evidenced cost once, on the basis in `SKILL.md`, section 5: the bid/ask side for a
  market-now entry (the spread is already in it), the order level for a pending one.
- Deduct financing when the holding window crosses the daily rollover and Alex has given the figure; commission and slippage only where a source or Alex gives them.
- Costs you cannot see (financing, commission): they do not block a rating; label the ratio
  `gross of <the named costs>` (`SKILL.md`, section 5). Where Alex has given his account's commission or
  swap, use it as evidenced.
