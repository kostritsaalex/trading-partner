SETUP REVIEW · XAUUSD · M5 · SHORT
Time:     2026-12-17 11:00 Kyiv
Price:    3681.20 at review (OANDA:XAUUSD, age unproven; no verified bid/ask for a scalp)
Style:    scalp
Mode:     Review
Reviewer: Opus

VERDICT: UNRATED
Take it? No: no verified execution quote, so no spread and no proven price at the decision. To make it rateable, send your broker's XAUUSD bid/ask with the time it was quoted.
Confidence: low

LEVELS (conditional, not a recommendation until the quote gap is closed)
Entry:   3681 (market), your entry; executable side (bid) unknown, TradingView returned bid and ask as null
Stop:    3691 (ATR14 M5 not computed), above the 3689 high of the 10:30 Kyiv release bar, buffer 2.0
Take 1:  3664, low of the 10:30 Kyiv release bar, the nearest opposing level on M5
Take 2:  not set: no lower level was fetched beyond 3664
R:R T1:  net undefined (spread not measured; a scalp needs R:R net of the measured spread). Gross on reference prices 17 / 10 = 1.70, conditional only. Costs not evidenced: spread, commission, slippage

WHY
- H1 and M15 bars have pointed down since 2026-12-15, so a short sits with the scalp's controlling H1 direction.
- Price at 3681 is in the upper part of the 3664 to 3689 range the 10:30 Kyiv release bar made, so the short has room to the release low.
- US calendar shows no medium or high importance release from 11:00 Kyiv through the following week; the only event, Chicago Fed National Activity Index on 2026-12-21, is minor.

AGAINST
- No verified execution quote: bid and ask came back null, and you gave no broker quote. A scalp has no bar-reference fallback, so this cannot be scored.
- Spread is unknown. On gold it can take a real share of a 17-point reward, so the net R:R could fall well below the gross 1.70.
- The 10:30 Kyiv US release made a 25-point M5 bar. After a release a scalp needs a fresh trigger and a rechecked spread; neither is available here.
- Price has sat mid-range near 3681 since the release (last closed M5 bar at 10:50 Kyiv closed 3680.9), so there is no clear short trigger yet.

CHECKED
- tv-get-symbol-data OANDA:XAUUSD: close 3681.20, bid null, ask null, update_time 10:59:40 Kyiv (field not verified, does not prove price age), retrieved 10:59:50 Kyiv, streaming
- tv-get-ohlcv OANDA:XAUUSD M1: latest bar opened 10:59 Kyiv (may be forming), close 3681.0; M5: 10:30 Kyiv bar 3664 to 3689 on the US release, last closed M5 bar opened 10:50 Kyiv, close 3680.9; M15 and H1: down since 2026-12-15; retrieved 10:59:52 Kyiv
- tv-get-economic-calendar US/USD, 2026-12-17 09:00 UTC to 2026-12-24 12:00 UTC, all importance, status ok: covered (Chicago Fed National Activity Index 2026-12-21 13:30 UTC, after the window end); exposure window 2026-12-17 09:00 to 10:00 UTC (11:00 to 12:00 Kyiv, London session, no rollover) verified empty
- Broker quote: none supplied

INVALIDATION
An M5 close above 3689, the release-bar high (stop 3691 with buffer).

COMMENT
The short leans with the H1 downtrend and has room to 3664, but a scalp without a real bid/ask cannot be rated. Send your broker's bid/ask with the time and I will re-rate it with the net R:R.
