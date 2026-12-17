SETUP REVIEW · GBPUSD · H1 · NO TRADE
Time:     2026-12-17 11:00 Kyiv
Price:    1.27412 at review (OANDA:GBPUSD, bar reference M1 opened 10:59 Kyiv, age at most 1 min, limit 15 min; bid/ask 1.27410/1.27414)
Style:    swing
Mode:     Blind
Reviewer: Opus

VERDICT: NO TRADE
Candidates: LONG 2/5 · NOT RECOMMENDED · SHORT 2/5 · NOT RECOMMENDED
Take it? NO TRADE: no side reaches TAKE. What would change it: a pullback to the H4 range low 1.2701 that holds on an H1 close, in line with the D1 uptrend, on a plan that is flat and has any pending entry cancelled before the BoE decision at 14:00 Kyiv Friday; otherwise re-rate after the BoE.
Confidence: medium

LEVELS
LONG (candidate)
Entry:   1.27412 (market), middle of the H4 range; executable now at the ask 1.27414
Stop:    1.2695 (2.6 ATR14 H1), below the H4 range low 1.2701 plus a 6-pip buffer (about 1/3 ATR14 H1)
Take 1:  1.2768, H4 range high
Take 2:  not set, no fetched level above 1.2768
R:R T1:  0.57 net (spread 0.4 pips from the bid/ask snapshot deducted once: 26.4 / 46.6; financing over the rollover, commission and slippage not evidenced)

SHORT (candidate)
Entry:   1.27412 (market), middle of the H4 range; executable now at the bid 1.27410
Stop:    1.2774 (1.8 ATR14 H1), above the H4 range high 1.2768 plus a 6-pip buffer
Take 1:  1.2701, H4 range low
Take 2:  1.2655, last confirmed D1 swing low
R:R T1:  1.20 net (spread 0.4 pips from the bid/ask snapshot deducted once: 39.8 / 33.2; financing over the rollover, commission and slippage not evidenced)

WHY
- LONG: D1, the controlling timeframe, is up: higher highs and higher lows since 2026-12-01, last confirmed swing low 1.2655.
- SHORT: room of about 40 pips to the H4 range low 1.2701, which is more than the room to the range high on the long side.
- Eligibility holds: streaming OANDA feed, price age at most 1 min, closed H1/H4/D1 bars, both calendar legs covered over the window.

AGAINST
- BoE Interest Rate Decision (GB, high importance) at 2026-12-18 14:00 Kyiv sits inside the exposure window (now to Friday's close, 00:00 Kyiv Saturday). It caps both sides at 3 unless the plan is flat before it.
- Entry is in the middle of the six-day H4 range 1.2701 to 1.2768: no level at entry for either side.
- LONG: R:R to take 1 is 0.57 net, far below the 1.5 floor; the stop has to sit under the range low, 2.6 ATR14 H1 away.
- SHORT: R:R to take 1 is 1.20 net, below 1.5, and the trade runs against the D1 uptrend with no confirmed reversal (cap 3).
- Costs not evidenced: financing across two rollovers (Thursday and Friday), commission, slippage. They only push both ratios lower.

CHECKED
- tv-get-symbol-data OANDA:GBPUSD: close 1.27412, bid/ask 1.27410/1.27414 (spread 0.4 pips from the bid/ask snapshot), update_time 10:59:55 Kyiv (field not verified), retrieved 10:59:57 Kyiv, streaming
- tv-get-ohlcv OANDA:GBPUSD M1, 5 bars: latest bar opened 10:59 Kyiv (forming), close 1.27412, retrieved 10:59:58 Kyiv
- tv-get-ohlcv OANDA:GBPUSD D1, H4, H1: D1 higher highs and higher lows since 12-01, last confirmed swing low 1.2655; H4 range 1.2701 to 1.2768 for six days, price near the middle; last closed H1 bar opened 10:00 Kyiv, close 1.27420; ATR14 H1 0.00180; retrieved 11:00:00 Kyiv
- tv-get-economic-calendar GB/GBP, 2026-12-17 09:00 to 2026-12-26 09:00 UTC, all importance, status ok: covered (CBI Distributive Trades 2026-12-21 11:00 UTC, after the window end); inside the window 2026-12-17 09:00 to 2026-12-18 22:00 UTC: BoE Interest Rate Decision 2026-12-18 12:00 UTC (14:00 Kyiv), high
- tv-get-economic-calendar US/USD, same call window, all importance, status ok: covered (US Core PCE Price Index MoM 2026-12-19 13:30 UTC and Chicago Fed National Activity Index 2026-12-21 13:30 UTC, both after the window end); window 2026-12-17 09:00 to 2026-12-18 22:00 UTC verified empty
- Not checked: news (no unexplained move or named catalyst), DXY

INVALIDATION
LONG idea: an H1 close below 1.2701, the H4 range low. SHORT idea: an H1 close above 1.2768, the H4 range high.

COMMENT
Mid-range price, poor R:R both ways and the BoE inside the holding window: nothing to take now. The better long is a buy near 1.2701 with the D1 trend, flat before 14:00 Kyiv Friday, or a fresh rating after the BoE.
