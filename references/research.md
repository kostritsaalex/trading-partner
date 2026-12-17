# Research: what to fetch, in order

Read this during step 3 of `SKILL.md`. Tool names are the market-data suffixes; market-data says
how your harness calls them (MCP tool or `mcporter call tradingview-sbox.tradingview-mcp-<tool>`)
and which feed to use (OANDA first).

## Order

| Priority | Check | Tool |
|---|---|---|
| 1. Required | The exact symbol and feed; price with `bid`, `ask`, `update_mode`, `update_time` | `tv-get-symbol-data` with `columns=["close","bid","ask","update_mode","update_time"]` |
| 1. Required | Bars on the signal TF and the controlling higher TF: intraday H1 and H4, swing H4 and D1; add W1 when a weekly level bounds the trade. About 150 bars each | `tv-get-ohlcv`; reuse the same bars for structure, levels and ATR(14) |
| 1. Required | Mark: trigger, invalidation, nearest opposing level, prior day and week high and low, session levels; compare the distance to take 1 with the recent daily range | from the bars above, no extra calls |
| 2. Required | Calendar over the exposure window, both legs of the pair (EURUSD: EU and US), medium and high importance; for gold and US indices, US; add a named outside event only when it drives the trade | `tv-get-economic-calendar` with `countries`, `currencies`, `date_from` and `date_to` in UTC, `min_importance=0` |
| 3. When warranted | Unscheduled news: a large unexplained move, a named catalyst, or a gap | `tv-get-news` for the symbol, `limit` 5 to 10; `tv-get-news-story` only if a headline would change the verdict |
| 4. Optional | One context check tied to the thesis: DXY for USD pairs (`TVC:DXY`), a related pair, or VIX (`TVC:VIX`) only for an equity-risk thesis with a plausible FX link | one batch call where possible |

`tv-get-technicals-rating` is not used: it repeats the price you already have and adds a score
input with no decision behind it.

## Calendar coverage

- The calendar reaches about 31 days forward. A window past that is a coverage gap.
- Coverage is established when the request named both legs and the full UTC window and the call
  succeeded. Then an empty result is a verified empty: write "verified empty" in CHECKED.
- A failed call, a partial answer, or a request that missed a leg or part of the window is a gap:
  the verdict is UNRATED (`SKILL.md`, section 4).
- Include a linked decision or press conference (a rate decision and its press conference) as one
  event sequence. A tentative time counts as inside the window if it could be.

## Freshness

Judge age at verdict time, not at fetch time. The limits are a proposal, not calibrated:

| Style | Price age limit | Extra |
|---|---|---|
| Swing | 15 minutes | Recheck entry and R:R if price could have moved across a level |
| Intraday | 5 minutes | Refresh the price when the trigger or a near-market entry could have changed |
| Scalp | No fixed limit in v1 | A fresh, timestamped bid and ask with the spread checked at the decision (`references/scalp.md`) |

Evidence of age, in this order:

1. `update_time` from `tv-get-symbol-data` (Unix seconds UTC), with `update_mode` `streaming`.
   Report it as the observation time, and the retrieval time separately.
2. Swing and intraday only, if 1 is missing: the latest populated M1 bar of the same feed,
   labelled "bar reference". Its open time is the conservative bound on age (verdict time minus
   bar open). Report the interval, the bar open time, the bound, the retrieval time and
   `update_mode`. If that bar is still forming, keep it apart from the closed bars used for
   structure.
3. Neither, or a delayed feed (`update_mode` other than `streaming`): no live score, UNRATED.

## Costs

Spread comes only from `bid` and `ask` of the same snapshot, or from figures Alex supplies. An
OHLC close cannot show a spread. Financing matters only when the holding window crosses the daily
rollover. If plausible costs could move R:R to take 1 across 1.5, the outcome is WAIT until they
are checked.
