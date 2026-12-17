SETUP REVIEW · EURUSD · M15 · LONG
Time:     2026-12-17 11:00 Kyiv
Price:    1.08530 at review (OANDA:EURUSD, bar reference M1 opened 10:59 Kyiv, age at most 1 min, limit 15 min; bid/ask snapshot 1.08530/1.08532, time not verified)
Style:    swing, because the plan holds overnight to Friday's close (2026-12-19 00:00 Kyiv) and D1 controls the trend
Mode:     Review
Reviewer: Opus

VERDICT: 3/5 · RISKY
Take it? WAIT: from the 1.08532 ask, R:R to take 1 is 1.45 (gross of financing and commission), under the 1.5 floor. TAKE only on a fresh ask above 1.08430 and at or below 1.08530, with the 1.0850 retest still holding on closed M15 bars
Confidence: medium

LEVELS
Entry:   1.08530 (market), Alex's entry on the retest of yesterday's high 1.0850; snapshot ask 1.08532 is the real long fill
Stop:    1.08430 (0.9 ATR14 M15), Alex's stop, 7 pips (0.0007) under the 1.0850 retest level that must hold
Take 1:  1.08680, Alex's level, under the H4 swing high 1.0871
Take 2:  1.08900, Alex's level, above the H4 swing high 1.0871
R:R T1:  1.45 gross of financing and commission (basis: ask snapshot 1.08532, spread already inside it: 0.00148 / 0.00102; financing over the rollover and commission not evidenced)
Fill limit: 1.08530 on the ask, valid asks above 1.08430 and at or below 1.08530, gross of financing and commission. As a pending order on the chart (bid) price, spread 0.00002 deducted: limit 1.08528, valid until 2026-12-18 18:00 Kyiv

WHY
- D1 up: higher swing highs (1.0802 on 12-05, 1.0845 on 12-11) and higher swing lows (1.0731 on 12-08, 1.0790 on 12-12). The long goes with the controlling trend.
- Yesterday's high 1.0850 was retested and held on two closed M15 bars; the last closed M15 bar (opened 10:45 Kyiv) closed at 1.08527, above it.
- Both calendar legs came back status ok and empty over the whole exposure window, so no event cap.
- Price sits at Alex's entry (M1 close 1.08530), so this is no chase. It is about an hour into the London session.

AGAINST
- R:R fails the floor by a hair. At the posted entry with no costs it is exactly 1.50, but the 0.2-pip spread is evidenced: from the ask 1.08532 it is 1.45. That caps the score at 3.
- The snapshot ask 1.08532 sits 0.2 pip above the 1.08530 limit. Financing over the rollover and commission are not in the ratio or the limit. Any such cost would put a fill right at the limit slightly under 1.5 net; for a swing stop that deviation is small and does not change the verdict.
- Take 1 1.08680 is just under the H4 swing high 1.0871; take 2 needs a break of it.
- The stop is 7 pips under the retest level, not behind a confirmed M15 swing low from the fetched data. 0.9 ATR14 M15 is tight for an overnight hold.
- The bid/ask snapshot time is not verified, so the real fill relative to the limit is unknown until a fresh quote.
- Calendar completeness is not guaranteed; an unlisted release is possible.

CHECKED
- tv-get-symbol-data OANDA:EURUSD: close 1.08530, bid/ask snapshot 1.08530/1.08532, update_time 10:59:50 Kyiv (field not verified), retrieved 10:59:58 Kyiv, streaming
- tv-get-ohlcv OANDA:EURUSD M1: latest bar opened 10:59 Kyiv, close 1.08530, retrieved 10:59:59 Kyiv
- tv-get-ohlcv OANDA:EURUSD D1, H4, M15: D1 higher highs and higher lows; H4 last confirmed swing low 1.0824, swing high 1.0871; last closed M15 bar opened 10:45 Kyiv, close 1.08527; ATR14 M15 0.00110; retrieved 11:00:01 Kyiv
- tv-get-economic-calendar EU/EUR, 2026-12-17 09:00 to 2026-12-18 22:00 UTC (the exposure window, to Friday's close), min_importance=0 (medium and high): status ok, verified empty (provider answer)
- tv-get-economic-calendar US/USD, same window, min_importance=0 (medium and high): status ok, verified empty (provider answer)

INVALIDATION
An M15 close below 1.0850 (the retest fails), and the trade is dead at 1.08430.

COMMENT
The idea is sound: with the D1 trend, a held retest, and a clean calendar. The geometry only reaches 1.5 before costs. Wait for a fresh ask at or below 1.08530 (above 1.08430) with 1.0850 still holding, or rest a pending order with the chart trigger at 1.08528 or lower until 18:00 Kyiv tomorrow and check a fresh quote before it fills.
