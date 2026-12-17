**Gateway call failed: 504 Gateway Timeout (tv-get-economic-calendar, GB/GBP and US/USD, each retried once with the same error).** Calendar coverage is not proven for either leg, so this setup is UNRATED. Price, bars and structure came back fine.

SETUP REVIEW · GBPUSD · H1 · NO TRADE
Time:     2026-12-17 11:00 Kyiv
Price:    1.27412 at review (OANDA:GBPUSD, bar reference M1 opened 10:59 Kyiv, age at most 1 min, limit 15 min; bid/ask 1.27410/1.27414)
Style:    swing
Mode:     Blind
Reviewer: Opus

VERDICT: UNRATED
Take it? No: economic calendar failed (504 Gateway Timeout) for both GB/GBP and US/USD, so no release check covers the exposure window 2026-12-17 11:00 to 2026-12-18 23:00 Kyiv
Confidence: low

LEVELS (conditional, not a plan to act on until both calendar legs are proven)
Windows: pending entry valid 2026-12-17 11:00 to 23:00 Kyiv, held at most 24 h after a fill, last exit by 2026-12-18 23:00 Kyiv (before the weekend close)
Entry:   1.27050 (pending, valid until 23:00 Kyiv), conditional LONG at the H4 range low 1.2701, in line with the D1 uptrend; price now sits mid-range, so no market entry on either side
Stop:    1.26830 (1.2 ATR14 H1), below the H4 range low 1.2701 with an 18-pip buffer; a break of the range low kills the range-support idea
Take 1:  1.27680, H4 range high, the nearest opposing level
Take 2:  not set, no fetched level above the H4 range high
R:R T1:  2.79 net (reference prices; spread 0.4 pips from the bid/ask snapshot deducted once: 62.6 / 22.4; spread at a later fill, financing over the rollover, commission and slippage not evidenced)

WHY
- D1 up: higher highs and higher lows since 2026-12-01, last confirmed swing low 1.2655, so the long side has the controlling trend behind it.
- H4 range 1.2701 to 1.2768 for six days gives clear edges to trade from: 63 pips from the conditional entry to take 1 against 22 pips of risk.
- Feed is live: OANDA:GBPUSD streaming, M1 bar opened 10:59 Kyiv, price age at most 1 min at 11:00.

AGAINST
- Calendar unknown for both legs: any GBP or USD release inside the window could cap this at WAIT or make the stop meaningless, and I cannot see one either way.
- Price is in the middle of the H4 range (1.27412 vs 1.2701 to 1.2768): no edge for a market entry long or short right now.
- The H4 range has held six days; a pending order at the low may also fill on a breakdown, and the stop then sits only 18 pips below the range.
- Take 2 is undefined: I fetched no level above 1.2768.

CHECKED
- tv-get-symbol-data OANDA:GBPUSD: close 1.27412, bid/ask 1.27410/1.27414 (spread 0.4 pips from the bid/ask snapshot), update_time 10:59:55 Kyiv (field not verified), retrieved 10:59:57 Kyiv, streaming
- tv-get-ohlcv OANDA:GBPUSD M1: latest bar opened 10:59 Kyiv, close 1.27412 (forming), retrieved 10:59:58 Kyiv
- tv-get-ohlcv OANDA:GBPUSD D1, H4, H1: D1 higher highs and lows since 12-01, swing low 1.2655; H4 range 1.2701 to 1.2768 for six days; last closed H1 bar opened 10:00 Kyiv, close 1.27420; ATR14 H1 0.00180; retrieved 11:00:00 Kyiv
- tv-get-economic-calendar GB/GBP, exposure window 2026-12-17 09:00 to 2026-12-18 21:00 UTC: error "Gateway call failed: 504 Gateway Timeout", retry same error; coverage not proven
- tv-get-economic-calendar US/USD, same window: error "Gateway call failed: 504 Gateway Timeout", retry same error; coverage not proven
- tv-get-news: not called; no large unexplained move or gap in the bars

INVALIDATION
For the conditional long: an H1 close below 1.26830, or any high-impact GBP or USD release inside the window once the calendar is readable.

COMMENT
Structure is readable and the D1 trend favours a long from the range low, but without a working calendar for GBP and USD I cannot rate it. Ask me to re-rate once the calendar gateway answers.
