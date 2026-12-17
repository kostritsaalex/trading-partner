SETUP REVIEW · EURUSD · M15 · LONG
Time:     2026-12-17 11:00 Kyiv
Price:    1.08530 at review (OANDA:EURUSD, bar reference M1 opened 10:59 Kyiv, age at most 1 min, limit 15 min; bid/ask snapshot 1.08530/1.08532, time not verified)
Style:    swing
Mode:     Review
Reviewer: Opus

VERDICT: 3/5 · RISKY
Take it? WAIT: at the ask 1.08532 your levels give 1.45, under the 1.5 floor. TAKE only if filled at or better than 1.08530 on the ask (as a buy limit on the chart price: 1.08528), and only after you have checked financing, commission and slippage, because the limit has no room left for them
Confidence: medium

LEVELS
Entry:   1.08530 (market), your entry, on the retest of yesterday's high 1.0850; executable ask in the snapshot 1.08532
Stop:    1.08430 (0.9 ATR14 M15), your stop, 7 pips under the retested 1.0850 level
Take 1:  1.08680, your target, just under the H4 swing high 1.0871
Take 2:  1.08900, your target, above the H4 swing high 1.0871
R:R T1:  1.45 net (basis: ask snapshot 1.08532, spread 0.2 pips inside it: 14.8 / 10.2; financing over the rollover, commission and slippage not evidenced). On your posted 1.08530 it is 1.50 gross, but that is not the side a market buy fills on.
Fill limit: 1.08530 on the ask (worst entry for 1.5; each pip of financing, commission or slippage moves it one pip lower)

WHY
- D1 up, the controlling timeframe for swing: swing highs 1.0802 (12-05) then 1.0845 (12-11), swing lows 1.0731 (12-08) then 1.0790 (12-12), higher highs and higher lows.
- The retest of yesterday's high 1.0850 held on two closed M15 bars; the last closed M15 bar (10:45 Kyiv) closed at 1.08527, on the level.
- Levels are on the right side (1.08430 < 1.08530 < 1.08680) and price has not run from the entry: it sits on it.
- Calendar answers for EUR and USD over the whole holding window came back ok and empty, so no scheduled release caps the score.

AGAINST
- The ratio fails the floor at the price you can actually buy: ask 1.08532 gives 1.45, so the R:R cap holds the score at 3. The 1.50 on your posted entry ignores the 0.2-pip spread.
- The fill limit 1.08530 is already the ask minus the spread, with zero room for financing over the rollover (the trade is held through at least Thursday's rollover), commission or slippage. Any of them pushes a 1.08530 fill under 1.5 too.
- Take 1 at 1.08680 sits 3 pips under the H4 swing high 1.0871, where sellers last turned price; take 2 needs a break of it.
- The stop is not behind a fetched swing low: the nearest confirmed H4 swing low is 1.0824, 19 pips lower. A wick through 1.0850 can tag 1.08430 without breaking the D1 structure.
- Calendar completeness is not guaranteed; an unlisted release is possible.

CHECKED
- tv-get-symbol-data OANDA:EURUSD: close 1.08530, bid/ask snapshot 1.08530/1.08532, update_time 10:59:50 Kyiv (field not verified), retrieved 10:59:58 Kyiv, streaming
- tv-get-ohlcv OANDA:EURUSD M1: latest bar opened 10:59 Kyiv (forming), close 1.08530, retrieved 10:59:59 Kyiv
- tv-get-ohlcv OANDA:EURUSD D1, H4, M15: D1 higher highs and higher lows; H4 swing low 1.0824, swing high 1.0871; last closed M15 bar opened 10:45 Kyiv, close 1.08527; ATR14 M15 0.00110; retrieved 11:00:01 Kyiv
- tv-get-economic-calendar EU/EUR, 2026-12-17 09:00 to 2026-12-19 09:00 UTC (covers the exposure window 2026-12-17 09:00 to 2026-12-18 22:00 UTC), medium and high: status ok, verified empty (provider answer)
- tv-get-economic-calendar US/USD, same window: status ok, verified empty (provider answer)
- Not checked: news (no unexplained move or named catalyst), DXY (not needed for the thesis)

INVALIDATION
An M15 close below 1.08430, or an M15 close back under 1.0850 that fails the retest.

COMMENT
The structure is fine and the calendar is clear; the problem is the math. At the ask it is 1.45, so buy only at 1.08530 or better on the ask, and only once you know financing, commission and slippage are close to zero.
