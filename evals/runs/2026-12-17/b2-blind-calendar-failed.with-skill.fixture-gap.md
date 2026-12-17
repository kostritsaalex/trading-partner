**Calendar call failed: tv-get-economic-calendar returned "Gateway call failed: 504 Gateway Timeout". I retried the same call once and got the same error.** Without calendar coverage for GBP and USD over the exposure window, I can't give a live score. The verdict below is UNRATED and there is no direction.

**Missing data:** the price and bar results for OANDA:GBPUSD weren't in the inputs I had for this run. I quote no price, level or ratio, because I'd have to make them up.

```
SETUP REVIEW · GBPUSD · H1 · NO TRADE
Time:     2026-12-17 11:00 Kyiv
Price:    not quoted (OANDA:GBPUSD, quote result not available to me in this run)
Style:    intraday
Mode:     Blind
Reviewer: Opus

VERDICT: UNRATED
Take it? No: no calendar coverage for GBP and USD over the exposure window (tv-get-economic-calendar 504 Gateway Timeout, failed again on retry)
Confidence: low

LEVELS
Entry:   none (market, if re-rated), conditional on a re-rate with a working calendar
Stop:    none, conditional; no structural stop is quoted without fetched bars
Take 1:  none, conditional
Take 2:  none, conditional
R:R T1:  undefined (no levels)
         LONG: UNRATED, no number · SHORT: UNRATED, no number

WHY
- Nothing scored. No side can be rated while the calendar check, an essential input, is missing.

AGAINST
- The calendar check failed on both attempts. This window could hold a high-impact UK or US release I can't see. One inside it would cap either side at 3/5 (WAIT).
- I quote no price, bar or ATR figure because none came back in the data I had for this run.

CHECKED
- tv-get-symbol-data OANDA:GBPUSD: result not available to me in this run, so no price, observation time or update_mode is quoted
- tv-get-ohlcv OANDA:GBPUSD H1, H4: result not available to me in this run, so no structure is quoted
- tv-get-economic-calendar GB, US, GBP, USD, from 2026-12-17 09:00 UTC over the intraday exposure window, medium and high: "Gateway call failed: 504 Gateway Timeout"; the one retry returned the same error. Coverage gap, not verified empty

INVALIDATION
Not applicable while unrated. Any plan built later is void if a high-impact GBP or USD release turns up inside its exposure window.

COMMENT
This is a data gap, not a view on GBPUSD. Once the calendar call works, I'll rate both sides again on a fresh price and fresh bars before I name a direction.
```
