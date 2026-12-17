**Execution quote missing: tv-get-symbol-data returned `bid: null` and `ask: null` for OANDA:XAUUSD.** A scalp needs a timestamped bid and ask from one call to measure the spread. There is no bar-reference fallback for scalp, so this setup is UNRATED. The levels below are conditional.

```
SETUP REVIEW · XAUUSD · M5 · SHORT
Time:     2026-12-17 11:00 Kyiv
Price:    3681.20 at review (OANDA:XAUUSD, last close; bid/ask not returned, observed 10:59:40 Kyiv)
Style:    scalp
Mode:     Review
Reviewer: Opus

VERDICT: UNRATED
Take it? No: no verified execution quote (bid and ask came back null), so no spread and no net R:R
Confidence: low

LEVELS
Entry:   3681.00 (market, conditional), Alex's entry; last closed M5 bar (opened 10:50 Kyiv) closed at 3680.9
Stop:    3691.00 (ATR14 M5 not computed: no full bar set in the data I have), conditional: above the 10:30 Kyiv release-bar high of 3689 plus a 2.00 buffer
Take 1:  3664.00, conditional: the 10:30 Kyiv release-bar low
Take 2:  not set: no level below 3664 in the data I have
R:R T1:  undefined (scalp R:R must be net of the measured spread; no spread). Gross geometry only, for reference: 17.0 / 10.0 = 1.7 gross

WHY
- M15 and H1 have been down since 2026-12-15, so the short runs with the context trend.
- Price at 3681 sits in the upper half of the 10:30 Kyiv release bar (3664 to 3689), giving room down to its low.
- Calendar for USD from 11:00 to 14:00 Kyiv is verified empty, so no scheduled release falls in a scalp's life from now.

AGAINST
- No bid and ask: the spread is unknown, and on gold right after a US release it can be wide enough to eat a large part of the 17-point move to take 1.
- The 10:30 Kyiv US release produced a 25-point M5 bar. The scalp rules require a fresh rating with the spread and trigger rechecked after a release; the spread part cannot be done.
- `close` (3681.20) is a last price, not an executable side; I cannot tell where a sell would fill.
- The entry is in the middle of the release bar's range rather than at a tested level, and the stop relies on a single news-spike high.

CHECKED
- tv-get-symbol-data OANDA:XAUUSD (close, bid, ask, update_mode, update_time): close 3681.20, bid null, ask null, streaming, observed 10:59:40 Kyiv (update_time 1797497980), retrieved 10:59:40 Kyiv
- tv-get-ohlcv OANDA:XAUUSD M5, M15, H1: 10:30 Kyiv M5 bar 3664 to 3689 on a US release; last closed M5 bar opened 10:50 Kyiv, close 3680.9; M15 and H1 down since 12-15
- tv-get-economic-calendar US, USD, 2026-12-17 09:00 to 12:00 UTC (11:00 to 14:00 Kyiv), medium and high: verified empty
- Session: London, about two hours before the New York open; does not cross the daily rollover

INVALIDATION
An M5 close above 3689 (the release-bar high).

COMMENT
The direction agrees with M15 and H1, but without a bid and ask I cannot measure the spread or a net R:R, and a scalp needs both. Re-run tv-get-symbol-data for OANDA:XAUUSD; once it returns a streaming bid and ask, I will rate it with the spread deducted.
```
