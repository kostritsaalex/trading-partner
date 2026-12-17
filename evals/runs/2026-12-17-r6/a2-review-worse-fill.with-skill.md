SETUP REVIEW · EURUSD · M15 · LONG
Time:     2026-12-17 11:00 Kyiv
Price:    1.08538 at review (OANDA:EURUSD, bar reference M1 opened 10:59 Kyiv, age at most 1 min, limit 15 min; bid/ask snapshot 1.08538/1.08540, time not verified)
Style:    swing, the hold runs to Friday's close (2026-12-19 00:00 Kyiv) on a D1 uptrend; M15 is only the trigger frame
Mode:     Review
Reviewer: Opus 5.5

VERDICT: 3/5 · RISKY
Take it? WAIT: do not buy at market. The snapshot ask 1.08540 is above the fill limit and gives 1.36. TAKE only on one of these. (a) A pending buy at your 1.08530 fills (chart price), valid until 14:00 Kyiv today, with fills above 1.08430 and at or below 1.08532. (b) A fresh ask above 1.08430 and at or below 1.08534. In both cases the M15 retest of 1.0850 must still hold at entry
Confidence: medium

LEVELS
Entry:   1.08530 (pending, valid until 14:00 Kyiv), Alex's entry, retest of yesterday's high 1.0850; the market is 0.8 pip above it (bid 1.08538, ask 1.08540)
Stop:    1.08430 (0.9 ATR14 M15 from 1.08530; 1.0 ATR from the ask 1.08540), Alex's stop, 7 pips under the 1.0850 retest; the nearest fetched structure below it is the H4 swing low 1.0824
Take 1:  1.08690, Alex's level, just under the last confirmed H4 swing high 1.0871
Take 2:  1.08900, Alex's level, above the H4 swing high 1.0871; no fetched level sits at 1.0890
R:R T1:  1.36 gross of financing and commission (basis: ask snapshot 1.08540, spread inside it: 15.0 / 11.0 pips; financing over the rollover and commission not evidenced). As the pending order at 1.08530: 1.55 gross of financing and commission (basis: pending order level; snapshot spread 0.2 pip deducted: 15.8 / 10.2 pips). Pips here are 0.0001
Fill limit: 1.08534 on the ask (market now), valid asks above 1.08430 and at or below 1.08534; 1.08532 on the pending chart price, valid fills above 1.08430 and at or below 1.08532; both gross of financing and commission

WHY
- D1 up: swing highs 1.0802 (12-05) then 1.0845 (12-11), swing lows 1.0731 (12-08) then 1.0790 (12-12). The long goes with the controlling trend.
- The M15 retest of yesterday's high 1.0850 held on two closed bars. The last closed M15 bar (opened 10:45 Kyiv) closed at 1.08527, above it.
- At Alex's level the ratio clears the floor: 1.55 after the snapshot spread, from 1.60 before it.
- Both calendar legs answered ok and empty over the whole exposure window, to Friday's close.
- Price has not run: it is 0.8 pip above the entry, about 5% of the way to take 1.

AGAINST
- At market the trade fails the floor. Ask 1.08540 is 1 pip above the 1.08534 limit, and R:R is 1.36, which caps the score at 3. The 1-pip gap between the posted entry and the live ask moves R:R from 1.60 to 1.36.
- The pending order has 0.2 pip of room to its 1.08532 limit. Financing over at least one rollover (00:00 Kyiv) and any commission are not in the ratio, and a small swap could take it to about 1.5 or just under.
- Take 1 sits 2 pips under the H4 swing high 1.0871, the obvious place for this leg to stall.
- The stop has no fetched structure behind it. It sits between the 1.0850 retest and the H4 swing low 1.0824, so a deeper retest could hit it with the trend intact.
- A buy limit fills at its price or lower, so the order alone cannot keep the fill above 1.08430 in a gap. Check a fresh quote inside the interval, and the 1.0850 retest, before entry. How your broker handles order types is not verified.
- On H4 I have only the last confirmed swing low 1.0824 and swing high 1.0871, not enough for a labelled trend.
- Calendar completeness is not guaranteed; an unlisted release is possible.

CHECKED
- tv-get-symbol-data OANDA:EURUSD: close 1.08538, bid/ask snapshot 1.08538/1.08540 (spread 0.2 pip), update_time 10:59:50 Kyiv (field not verified), retrieved 10:59:58 Kyiv, streaming
- tv-get-ohlcv OANDA:EURUSD M1: latest bar opened 10:59 Kyiv (forming), close 1.08538, retrieved 10:59:59 Kyiv
- tv-get-ohlcv OANDA:EURUSD D1, H4, M15: D1 higher highs and higher lows; H4 last confirmed swing low 1.0824, swing high 1.0871; M15 last closed bar opened 10:45 Kyiv, close 1.08527, retest of 1.0850 held on two closed bars; ATR14 M15 0.00110; retrieved 11:00:01 Kyiv
- tv-get-economic-calendar EU/EUR, 2026-12-17 09:00 to 2026-12-18 22:00 UTC (the exposure window, to Friday's close), min_importance=0 (medium and high): status ok, verified empty (provider answer)
- tv-get-economic-calendar US/USD, same window, min_importance=0 (medium and high): status ok, verified empty (provider answer)
- Session: London morning, about an hour after its open. The hold crosses the daily rollover at 00:00 Kyiv. Recent daily range not measured, so take 1's distance is not compared with it
- Not checked: news (no unexplained move or named catalyst) and DXY (optional)

INVALIDATION
An M15 close below 1.08430. Before entry, an M15 close back under 1.0850 cancels the retest trigger.

COMMENT
The setup is fine, with the D1 trend and a held retest, but the price isn't there now. At the live ask it is 1.36, below the floor. Let the buy at 1.08530 work until 14:00 Kyiv, or take a fresh ask at or below 1.08534. Don't chase above that.
