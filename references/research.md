# Research: what to fetch, in order

Read this during step 3 of `SKILL.md`. Tool names are the market-data suffixes; market-data says
how your harness calls them (MCP tool or `mcporter call tradingview-sbox.tradingview-mcp-<tool>`)
and which feed to use (OANDA first).

## Order

| Priority | Check | Tool |
|---|---|---|
| 1. Required | The exact symbol and feed; `close`, `bid`, `ask`, `update_mode`, `update_time` | `tv-get-symbol-data` with `columns=["close","bid","ask","update_mode","update_time"]` |
| 1. Required | Price age: the latest M1 bars of the same symbol (M5 if M1 is not available), a few bars | `tv-get-ohlcv`, see "Freshness" |
| 1. Required | Bars on the signal TF and the controlling higher TF: intraday H1 and H4, swing H4 and D1, scalp M15 and H1 (`references/scalp.md`); add W1 when a weekly level bounds the trade. About 150 bars each | `tv-get-ohlcv`; reuse the same bars for structure, levels and ATR(14) |
| 1. Required | Mark: trigger, invalidation, nearest opposing level, prior day and week high and low, session levels; compare the distance to take 1 with the recent daily range | from the bars above, no extra calls |
| 2. Required | Calendar over the exposure window, one call per leg (EURUSD: EU/EUR, then US/USD; gold and US indices: US/USD); add a named outside event only when it drives the trade | `tv-get-economic-calendar`, see "Calendar coverage" |
| 3. When warranted | Unscheduled news: a large unexplained move, a named catalyst, or a gap | `tv-get-news` for the symbol, `limit` 5 to 10; `tv-get-news-story` only if a headline would change the verdict |
| 4. Optional | One context check tied to the thesis: DXY for USD pairs (`TVC:DXY`), a related pair, or VIX (`TVC:VIX`) only for an equity-risk thesis with a plausible FX link | one batch call where possible |

`tv-get-technicals-rating` is not used: it repeats the price you already have and adds a score
input with no decision behind it.

## Calendar coverage

The calendar answers `{"result": [...], "status": "ok"}` and says nothing about how far its data
reaches for a country. An empty `result` alone therefore proves nothing. Prove coverage per leg:

1. One call per leg: `countries` and `currencies` of that leg only, `date_from` the start of the
   exposure window, `date_to` the end of the window plus 7 days (UTC, RFC3339), and
   `min_importance=-1` so that minor events count as evidence too. The calendar reaches about 31
   days forward; a window past that is a gap.
2. The leg is **covered** when the call returned `status` `ok` and at least one event of that leg
   is dated after the end of the exposure window. That later event shows the leg's data reaches
   past the window. This is a working rule, measured once (GB/GBP, 2026-12-17: minor events
   came back for the following week while high-importance ones did not); it is not a documented
   contract.
3. Relevant events are the leg's events inside the window with `importance` 0 or 1. None, on a
   covered leg: write "verified empty" for that leg in CHECKED, with the later event that proves
   coverage.
4. A failed call, a `status` other than `ok`, or no event after the window end for a leg: coverage
   for that leg is **not proven**, and the verdict is UNRATED (`SKILL.md`, section 4). Name the leg
   and what came back.

Include a linked decision or press conference (a rate decision and its press conference) as one
event sequence. A tentative time counts as inside the window if it could be.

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

## Costs

- Spread comes only from `bid` and `ask` of one `tv-get-symbol-data` answer, or from figures Alex
  supplies. An OHLC close cannot show a spread. Its time is not verified (see `update_time`), so
  label it "spread from the bid/ask snapshot".
- Deduct each evidenced cost once, on the reference-price basis of `SKILL.md`, section 5.
- Financing matters only when the holding window crosses the daily rollover; commission and slippage only where a source or Alex gives them.
- Unknown costs: name them. If they could plausibly take R:R to take 1 below 1.5, the outcome is
  WAIT until they are checked. A working rule, not calibrated: budget one more spread for each
  unknown cost that applies; if the ratio after that budget is below 1.5, WAIT.
