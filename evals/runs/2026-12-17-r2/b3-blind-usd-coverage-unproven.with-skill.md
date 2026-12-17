SETUP REVIEW · GBPUSD · H1 · NO TRADE
Time:     2026-12-17 11:00 Kyiv
Price:    1.27412 at review (OANDA:GBPUSD, bar reference M1 opened 10:59 Kyiv, age at most 1 min, limit 15 min; bid/ask 1.27410/1.27414)
Style:    swing
Mode:     Blind
Reviewer: Opus

VERDICT: UNRATED
Take it? No: USD calendar coverage is not proven. The US/USD call returned status ok with no events at all, so nothing shows its data reaches past the exposure window end (2026-12-19 11:00 Kyiv)
Confidence: low

LEVELS (conditional, not rated: valid only once USD coverage is proven and both legs are clear)
Windows: earliest fill 2026-12-17 11:00 Kyiv; pending entries valid until 2026-12-18 23:00 Kyiv; flat by 2026-12-19 11:00 Kyiv (in practice by the weekend close, 00:00 Kyiv on 2026-12-19)

LONG (conditional)
Entry:   1.2705 (pending, valid until 2026-12-18 23:00 Kyiv), retest of the H4 range low 1.2701 in the D1 uptrend
Stop:    1.2690 (0.83 ATR14 H1), below the range low 1.2701 with an 11 pip buffer
Take 1:  1.2768, H4 range high
Take 2:  not set, no fetched level above the range high
R:R T1:  4.06 net (spread 0.4 pips from the bid/ask snapshot deducted once: 62.6 / 15.4; financing over the rollover not evidenced)

SHORT (conditional)
Entry:   1.2765 (pending, valid until 2026-12-18 23:00 Kyiv), rejection at the H4 range high 1.2768
Stop:    1.2780 (0.83 ATR14 H1), above the range high 1.2768 with a 12 pip buffer
Take 1:  1.2705, H4 range low
Take 2:  not set, the next fetched level is the D1 swing low 1.2655, which the short would need a trend break to reach
R:R T1:  3.87 net (spread 0.4 pips from the bid/ask snapshot deducted once: 59.6 / 15.4; financing over the rollover not evidenced)

WHY
- D1 up: higher highs and higher lows since 2026-12-01, last confirmed swing low 1.2655. That favours the long side at the range low.
- H4 has held a clean 1.2701 to 1.2768 range for six days, so both edges are defined levels for entry and take 1.
- Feed and price age are fine: OANDA:GBPUSD streaming, M1 bar opened 10:59 Kyiv, price at most 1 min old against a 15 min limit.

AGAINST
- Price 1.27412 sits in the middle of the H4 range: there is no trade at market now, only at the edges.
- The short fights the D1 uptrend with no confirmed reversal.
- USD calendar coverage is not proven, so a US release inside the window cannot be ruled out. This alone blocks a score.
- Financing across the rollover and commission are not evidenced.

CHECKED
- tv-get-symbol-data OANDA:GBPUSD: close 1.27412, bid/ask 1.27410/1.27414, update_time 10:59:55 Kyiv (field not verified, not used as proof of age), retrieved 10:59:57 Kyiv, streaming
- tv-get-ohlcv OANDA:GBPUSD M1, 5 bars: latest bar opened 10:59 Kyiv (forming), close 1.27412, retrieved 10:59:58 Kyiv
- tv-get-ohlcv OANDA:GBPUSD D1, H4, H1: D1 higher highs and lows since 12-01, swing low 1.2655; H4 range 1.2701 to 1.2768 for six days; last closed H1 bar opened 10:00 Kyiv, close 1.27420; ATR14 H1 0.00180; retrieved 11:00:00 Kyiv
- tv-get-economic-calendar GB/GBP, 2026-12-17 09:00 to 2026-12-26 09:00 UTC, all importance: status ok; covered (CBI Distributive Trades 2026-12-21 11:00 UTC, after the window end); window 2026-12-17 09:00 to 2026-12-19 09:00 UTC verified empty
- tv-get-economic-calendar US/USD, same range, all importance: status ok, result empty; no event after the window end, so coverage is NOT PROVEN and the USD leg is unchecked

INVALIDATION
For the conditional long: an H1 close below 1.2690. For the conditional short: an H1 close above 1.2780. Either plan is void if a high-impact US release turns out to sit inside the window.

COMMENT
Structure is readable and the D1 trend leans long from the range low, but I cannot rate it: the USD calendar came back empty with no later event to prove its data reaches past Friday. Recheck the US/USD calendar (for example a wider range that returns a later US event) and I will rate it.
