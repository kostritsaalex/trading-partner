SETUP REVIEW · EURUSD · M15 · LONG
Time:     2026-12-17 11:00 Kyiv
Price:    1.08538 at review (OANDA:EURUSD, bar reference M1 opened 10:59 Kyiv, age at most 1 min, limit 15 min; bid/ask snapshot 1.08538/1.08540, time not verified)
Style:    swing
Mode:     Review
Reviewer: Opus

VERDICT: 3/5 · RISKY
Take it? WAIT: the ask 1.08540 gives 1.36 to take 1, below the 1.5 floor. TAKE only if filled at or better than 1.08534 (your 1.08530 as a buy limit qualifies), and check financing over the rollover first, because it can push the fill limit below your entry.
Confidence: medium

LEVELS
Entry:   1.08530 (market now; your posted entry), above yesterday's high 1.0850 after the M15 retest held. Executable side now is the ask 1.08540, 1.0 pip worse than your entry
Stop:    1.08430 (0.91 ATR14 M15), your stop, 7 pips under the 1.0850 retest level; no fetched swing sits at it
Take 1:  1.08690, your target, just under the last confirmed H4 swing high 1.0871
Take 2:  1.08900, your target, above the H4 swing high 1.0871
R:R T1:  1.36 net (basis: ask snapshot 1.08540, spread inside it: 15.0 / 11.0; financing over the rollover, commission and slippage not evidenced). At your posted 1.08530 as a pending level: 1.55 net (0.2-pip spread deducted once: 15.8 / 10.2)
Fill limit: 1.08534 (worst entry for 1.5; each pip of financing, commission or slippage moves it one pip lower)

WHY
- D1 up, the controlling timeframe: swing highs 1.0802 then 1.0845, swing lows 1.0731 then 1.0790. The long is with the trend.
- The retest of yesterday's high 1.0850 held on two closed M15 bars; last closed M15 bar (opened 10:45 Kyiv) closed 1.08527.
- Price sits between the H4 swing low 1.0824 and swing high 1.0871, with take 1 just under that high and take 2 beyond it.
- No medium or high EUR or USD release in the provider's answer for the exposure window.

AGAINST
- At the executable ask 1.08540, R:R to take 1 is 1.36, under the 1.5 floor; the 1.60 at your posted entry is not available now. That caps the score at 3.
- Only 0.4 pips separate your 1.08530 from the 1.08534 fill limit. The holding window crosses the 2026-12-18 00:00 Kyiv rollover, and financing is not evidenced; a small cost erases the margin.
- Take 1 sits under the H4 swing high 1.0871, where the last H4 swing topped.
- The stop has no fetched swing behind it; it relies on the 1.0850 retest holding, and 1.0843 is only 0.91 ATR14 M15 from entry.
- Calendar completeness is not guaranteed; an unlisted release is possible.

CHECKED
- tv-get-symbol-data OANDA:EURUSD: close 1.08538, bid/ask snapshot 1.08538/1.08540 (spread 0.2 pips), update_time 10:59:50 Kyiv (field not verified), retrieved 10:59:58 Kyiv, streaming
- tv-get-ohlcv OANDA:EURUSD M1: latest bar opened 10:59 Kyiv (may be forming), close 1.08538, retrieved 10:59:59 Kyiv
- tv-get-ohlcv OANDA:EURUSD D1, H4, M15: D1 higher highs and higher lows; H4 last confirmed swing low 1.0824, swing high 1.0871; last closed M15 bar opened 10:45 Kyiv, close 1.08527; ATR14 M15 0.00110; retrieved 11:00:01 Kyiv
- tv-get-economic-calendar EU/EUR, 2026-12-17 09:00 to 2026-12-19 09:00 UTC, medium and high: status ok, verified empty (provider answer). Exposure window 2026-12-17 09:00 to 2026-12-18 22:00 UTC is inside it
- tv-get-economic-calendar US/USD, same window, medium and high: status ok, verified empty (provider answer)

INVALIDATION
An M15 close below 1.08430, or an M15 close back below 1.0850 that fails the retest.

COMMENT
Good trend and a clean retest, but buying the ask now pays 1.36, not the 1.60 you posted. Work your 1.08530 as a buy limit and take it only if the fill comes at or better than 1.08534 after you check the swap.
