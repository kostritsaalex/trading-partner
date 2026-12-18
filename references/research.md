# Research: what to fetch, in order

Read this during step 3 of `SKILL.md`. Quotes and bars come from Alex's MT5 terminal first
(mt5-quotes) and from TradingView second; "Quote and bar source" below says when a rating moves.
Tool names are the market-data suffixes; market-data says how your harness calls them (MCP tool or
mcporter, "Find your route") and which symbol and feed to use.

## Order

| Priority | Check | MT5 (first) | TradingView (after a switch, or no MT5 route) |
|---|---|---|---|
| 1. Required | The exact symbol | `search_symbols` (broker name, for example `EURUSD.sml`) | the feed symbol (`OANDA:EURUSD`); `tv-get-symbol-data` with `columns=["close","bid","ask","update_mode","update_time"]` |
| 1. Required | Price and its age | `get_tick`, fetched last, just before the verdict; see "Quote and bar source" | the latest M1 bars of the same symbol (M5 if M1 is not available), a few bars, `tv-get-ohlcv`; see "Freshness" |
| 1. Required | Bars on the signal TF and the controlling higher TF (intraday H4, swing D1, scalp H1: `references/scalp.md`), plus any other frame you judge useful (M15, H1, H4, D1). About 150 bars each; reuse the same bars for structure, levels and ATR(14) | `get_bars` (M1 to D1, closed bars) | `tv-get-ohlcv` |
| 1. When needed | W1, when a weekly level bounds the trade | not served | `tv-get-ohlcv`, with its own `TV price source:` line |
| 1. Required | Mark: trigger, invalidation, nearest opposing level, prior day and week high and low; the current session (Asia, London, New York) and how near its open or close is, in words, with no price taken from a session name; compare the distance to take 1 with the recent daily range | from the bars above, no extra calls |
| 2. Required | Calendar over the exposure window for every leg (EURUSD: EUR and USD; gold and US indices: USD); add a named outside event only when it drives the trade | ForexFactory weekly export, one fetch for all legs; never `tv-get-economic-calendar`. See "Calendar coverage" | |
| 3. When warranted | Unscheduled news: a large unexplained move, a named catalyst, or a gap | A web source with any web tool you have (for example agent-reach): ForexFactory news (https://www.forexfactory.com/news) or a web search for the instrument and the move. Never `tv-get-news` or `tv-get-news-story`. Name the source in CHECKED; nothing found or no tool: say so in CHECKED | |
| 4. Optional | One context check tied to the thesis: DXY for USD pairs (`TVC:DXY`), a related pair, or VIX (`TVC:VIX`) only for an equity-risk thesis with a plausible FX link | A related pair: the same source as the rating. `TVC:DXY` and `TVC:VIX`: always TradingView (`tv-get-symbol-data`, `tv-get-symbol-data-batch` or `tv-get-ohlcv`), even when the broker lists a dollar or VIX CFD, because a CFD is not the cash index (market-data, section 3); using such a CFD waits for Alex |

For rows 2 to 4 the third column is the tool, whatever the source of the quotes.

TradingView is used for quotes and bars only (Alex, 2026-12-18): `tv-get-symbol-data`,
`tv-get-symbol-data-batch` and `tv-get-ohlcv`. The calendar and news come from other services
(see "Calendar coverage" and priority 3); `tv-get-economic-calendar`, `tv-get-news` and
`tv-get-news-story` are not used.
`tv-get-technicals-rating` is not used: it repeats the price you already have and adds a score
input with no decision behind it.

## Calendar coverage

The calendar is ForexFactory (Alex, 2026-12-18), not `tv-get-economic-calendar`: TradingView is
for quotes and bars only. This overrides market-data's rule that the gateway answers calendar
questions. Alex's reason is a hypothesis to test: the TradingView OAuth in the gateway has been
dropping several times a day, and he suspects the calendar calls. Earlier OAuth failures also hit
quote and bar calls, so the cause is not settled.

No calendar guarantees that it lists every event. Alex decided on 2026-12-17 (TP-US0735, PR1-02)
that an answer over the whole window counts as coverage, and he accepts the residual risk.

1. **Legs.** List the currencies the trade is exposed to (EURUSD: EUR and USD; gold and US
   indices: USD) and the exposure window in UTC. Coverage is per currency and per UTC segment of
   that window.
2. **This week.** Fetch the weekly export https://nfs.faireconomy.media/ff_calendar_thisweek.json
   once with any web tool you have (for example the agent-reach skill) and reuse it for every
   leg. It is a JSON list of events with `title`, `country` (the currency code, for example
   `USD`), `date` (ISO 8601 with its UTC offset, US Eastern) and `impact` (`High`, `Medium`,
   `Low`, and sometimes `Holiday`); measured 2026-12-18: HTTP 200, 131 events dated 2026-12-13
   to 2026-12-18. Read which week it holds from its earliest and latest `date` before you trust
   an empty match: it covers the Sunday-to-Saturday week those dates fall in (US Eastern), and
   nothing outside it.
3. **The site, for any week the export does not hold.** That is a week after the export's, and
   the current week too when the export fails or holds another week. Try the site once per such
   week, https://www.forexfactory.com/calendar with that week selected (for example
   `?week=dec20.2026`). The export for next week (`ff_calendar_nextweek.json`) answered 404 on
   2026-12-18. Accept the page only if you can read all four: the date range you asked for, the
   page's time zone, filters that include the currency and `High` impact, and an impact label
   (or its colour name) on every relevant row. A text reader can show the rows with the impact
   icons as bare `Image` tokens (Sol, 2026-12-18) or return an interstitial; then that currency
   and segment are unchecked (item 5). A `High` event you positively identified still caps.
4. **Covered.** A currency and segment are covered when the export, or a site page accepted under
   item 3, holds them. Its `High` (red) events inside the window are the ones that cap; convert their times to
   UTC. `Medium` and `Low` do not cap and need not be listed, unless Alex named that release
   (Alex, 2026-12-17: only high-impact news matters). No `High` row for the currency inside the
   segment: write "no High event (ForexFactory, week <first date> to <last date>)" in CHECKED.
5. **Unchecked.** A currency or segment no source covered (a failed fetch, a week that does not
   hold it): rate normally (Alex, 2026-12-18). The gap adds no cap, while a `High` event you do
   know of inside the exposure window still caps, from either source or from news. Write
   `(calendar not available)` on the VERDICT line (`SKILL.md`, section 7). In CHECKED, give the
   unchecked currency and UTC segment and what each attempt returned; in AGAINST, one line:
   "High-impact releases in <the unchecked segment> are unchecked."

   | Case | What to do |
   |---|---|
   | Window inside this week, export answered | Covered; its `High` events cap |
   | Friday-to-Monday swing, the site page has no readable impact | Monday's segment is unchecked: disclose it; a known Friday `High` event in the window still caps |
   | Export and site both fail | Rate normally with no calendar cap; both attempts in CHECKED; the unchecked line in AGAINST |

6. A calendar can omit an event. Keep one line in AGAINST whenever a covered leg has no `High`
   event: "Calendar completeness is not guaranteed; an unlisted release is possible." An
   unchecked segment gets the line from item 5 instead.

Include a linked decision or press conference (a rate decision and its press conference) as one
event sequence. A tentative time of a high-impact release counts as inside the window if it
could be.

## Freshness

Judge age at verdict time, not at fetch time. The limits are a proposal, not calibrated:

| Style | Price age limit | Evidence on MT5 | Evidence on TradingView |
|---|---|---|---|
| Swing | 15 minutes | The verified tick's `time_utc` | Bar reference, M1 first, M5 second |
| Intraday | 5 minutes | The verified tick's `time_utc` | Bar reference, M1 first, M5 second |
| Scalp | At the decision | The verified tick (`references/scalp.md`) | None: a scalp on TradingView is UNRATED |

The bar reference, `update_time` and "No screener data" below are the TradingView path.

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
  call, or an explicit delayed `update_mode`, keeps the `SKILL.md` section 4 rule.
- When this path fails too (no qualifying M1 bar), the verdict is UNRATED: MT5 was already tried
  first, or the harness has no route to it.
- Fetch (or refresh) the M1 bar last, just before the verdict, so the research time does not age
  it. Compare its open time with the actual verdict time.
- CHECKED: "symbol data: no data. Same-symbol M1 open HH:MM Kyiv, age at most N s at verdict,
  qualifies under the M1 rule. Update mode unavailable."
- Use that bar's close as the market-now chart reference (`SKILL.md` section 5): ratio and fill
  limit `gross of spread` (plus any other unseen costs) unless Alex gave his spread, which is then
  deducted, and a TAKE only on a fresh broker ask or
  bid inside the interval with the trigger holding.
- Do not switch to another symbol for the quote.

## Quote and bar source

Decided by Alex on 2026-12-18 (TP-US0747, with MD-US0749 in market-data). This section is the
one home of the rule in this skill.

1. **Order.** On Alex's PC the traded symbol's quote and bars (M1 to D1) come from mt5-quotes
   first, TradingView second. When both fail, the verdict is UNRATED, with both failures named in
   CHECKED, MT5 first.
2. **Route.** How your harness calls mt5-quotes (MCP tools, mcporter, Codex) is in market-data,
   "Find your route"; which questions go to which source is in its "Choose the source (MT5
   first)". This file does not repeat them.
3. **No route.** Your harness has no mt5-quotes tools and no mcporter route to them, or mcporter
   answers that it has no server `mt5-quotes` (market-data case a): use TradingView and say
   nothing about MT5 anywhere in the answer. claude.ai and other cloud sessions are this case.
4. **Switch to TradingView** only on these, checked in this order:
   - **s1** an mt5-quotes call for the traded symbol returns an `error` field (a failed
     related-pair context call is missing context, not a switch). Two errors get one repeat first: bars
     "not up to date yet" (call again after a few seconds), and "MT5 bar times before ... cannot
     be shown to be UTC" (the count reached before 2025-07-20 21:00 UTC: call again with a count
     whose bars all open inside that window). Only a second error is s1;
   - **s2** `get_tick` returns `pair_verified: false`, or lacks `bid_time_utc` or `ask_time_utc`
     (a server older than 0.1.1);
   - **s3** the tick's `time_utc` (the older of the two side times; its minutes are
     `age_seconds`) is older than the style's age limit at verdict time ("Freshness"). This is
     the tick's time, never a bar's `time_utc`, which is the bar's open.

   The server's `stale` flag (set after 10 minutes) is not a switch: an 11-minute tick still
   passes the swing limit. Name the flag in CHECKED when it is set. `tick_time_utc` is the latest
   change of any field and never proves age.
5. **A switch moves the whole rating.** Quote, bars, ATR, levels and the fill side all come from
   TradingView, so they sit on one feed: `OANDA:EURUSD` and `EURUSD.sml` are not verified equal
   (market-data, section 3). The tick is fetched last, so when it fails s2 or s3 the bars already
   read from MT5 are fetched again from TradingView, whose own freshness path then applies. Only
   W1 bars and `TVC:DXY` or `TVC:VIX` come from TradingView in an MT5 rating, each on its own
   `TV price source:` line in CHECKED, and in LEVELS where a level comes from them.
6. **What a verified tick proves.** A verified pair (`pair_verified: true`, both side times)
   inside the age limit stands for eligibility items 1 and 2 (`SKILL.md`, section 4). MT5 has no
   `update_mode`; the verified pair replaces the streaming check. Its ask (long) or bid (short)
   is the market-now fill (`SKILL.md`, section 5, which also says whose price it is).
7. **Bars.** `get_bars` serves M1, M5, M15, M30, H1, H4 and D1, closed bars by default;
   `time_utc` is the bar open. Ask for the count the rating needs (about 150).
8. **Symbols.** Broker names, found with `search_symbols` (market-data, section 3). Index CFD
   prices differ from the cash index; say so when you compare with an index level.
9. **Where a switch is said.** In a rating, market-data's bold opening lines (a failed MT5 call,
   the stale and unverified warnings, the outage offer) are not used. The template comes first:
   a switch is said at the end of the Price line and in the first CHECKED line (`SKILL.md`,
   section 7). Case a (item 3) says nothing.
10. **TradingView-only data while TradingView fails.** A W1 level or `TVC:DXY`/`TVC:VIX` that
    only TradingView serves: name the failure in CHECKED and go on without it; missing context
    never blocks a score. A W1 level the thesis rests on is missing structure (eligibility item
    3): UNRATED, with the gap named. Never build weeks from D1 bars in a rating.

## Costs

- Spread comes only from `bid` and `ask` of one MT5 `get_tick` answer (ask minus bid, in price;
  `spread_points` is never deducted as a price), of one `tv-get-symbol-data` answer, or from
  figures Alex supplies. An OHLC close cannot show a spread. A TradingView snapshot's time is not verified (see `update_time`), so
  label it "spread from the bid/ask snapshot".
- Deduct each evidenced cost once, on the basis in `SKILL.md`, section 5: the bid/ask side for a
  market-now entry (the spread is already in it), the order level for a pending one.
- Deduct financing when the holding window crosses the daily rollover and Alex has given the figure; commission and slippage only where a source or Alex gives them.
- Costs you cannot see (financing, commission): they do not block a rating; label the ratio
  `gross of <the named costs>` (`SKILL.md`, section 5). Where Alex has given his account's commission or
  swap, use it as evidenced.
