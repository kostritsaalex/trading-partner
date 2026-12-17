SETUP REVIEW · XAUUSD · M5 · SHORT
Time:     2026-12-17 11:00 Kyiv
Price:    3681.20 at review (OANDA:XAUUSD, age unproven: no verified bid/ask quote for a scalp)
Style:    scalp
Mode:     Review
Reviewer: Opus

VERDICT: UNRATED
Take it? No: a scalp needs a verified execution quote (bid and ask with the time quoted, one source). TradingView returned bid and ask as null and you gave no broker quote, so there is no spread and no proven price. Send your broker's XAUUSD bid/ask with the time and I will rate it.
Confidence: low

LEVELS (conditional, not rateable until a verified quote arrives)
Entry:   3681.00 (market, conditional), your entry; last M1 close 3681.0, last closed M5 close 3680.9
Stop:    3691.00 (ATR14 M5 not computed from the fixture), 3689 high of the 10:30 release bar plus a 2.00 buffer
Take 1:  3664.00, low of the 10:30 release bar, the nearest opposing level
Take 2:  not set: no fetched level below 3664
R:R T1:  1.70 gross (basis: your posted entry 3681.00, no bid/ask available; spread not evidenced; commission and slippage not evidenced)
Fill limit: 3680.20 conditional (worst entry for 1.5 before costs; each point of spread, commission or slippage moves it one point lower, so the real limit is below this once your spread is known)

WHY
- M15 and H1 have been down since 12-15, so a short runs with the H1 controlling trend for a scalp.
- Price at 3681 sits in the upper half of the 10:30 release bar's 3664 to 3689 range, with room down to its low.
- Calendar for US/USD over 11:00 to 14:00 Kyiv came back status ok and empty, so no listed release falls inside the planned holding window.

AGAINST
- No bid/ask from any source: the spread, which is a large share of a 17-point scalp target, is unknown, and the gross 1.70 could fall to the 1.5 floor with about 0.8 points of spread and costs.
- The 10:30 US release drove a 25-point M5 range; post-release conditions need a fresh spread check before any entry.
- The stop sits only 2 points above the release bar high; a retest of 3689 can run stops in this volatility.
- Calendar completeness is not guaranteed; an unlisted release is possible.
- Session: London, before the New York open; the trade does not cross the daily rollover if it is flat by 14:00 Kyiv.

CHECKED
- tv-get-symbol-data OANDA:XAUUSD: close 3681.20, bid null, ask null, update_time 10:59:40 Kyiv (field not verified), retrieved 10:59:50 Kyiv, streaming
- tv-get-ohlcv OANDA:XAUUSD M1: latest bar opened 10:59 Kyiv (forming), close 3681.0; M5: 10:30 bar 3664 to 3689 on the US release, last closed bar opened 10:50 Kyiv, close 3680.9; M15 and H1: down since 12-15; retrieved 10:59:52 Kyiv
- tv-get-economic-calendar US/USD, 2026-12-17 09:00 to 12:00 UTC (11:00 to 14:00 Kyiv, the exposure window of a market fill now flat by 14:00 Kyiv), min_importance 0: status ok, verified empty (provider answer)
- Broker quote from Alex: none

INVALIDATION
An M5 close above 3689 (the release bar high), or any exit later than 14:00 Kyiv, which leaves the checked calendar window.

COMMENT
The idea reads with the H1 downtrend and has room to 3664, but a scalp lives on the spread and I have none. Send your broker bid/ask with the time and I will rate it.
