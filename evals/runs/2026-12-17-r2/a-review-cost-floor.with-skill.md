SETUP REVIEW · EURUSD · M15 · LONG
Time:     2026-12-17 11:00 Kyiv
Price:    1.08530 at review (OANDA:EURUSD, bar reference M1 opened 10:59 Kyiv, age at most 1 min, limit 15 min; bid/ask 1.08530/1.08532)
Style:    swing
Mode:     Review
Reviewer: Opus

VERDICT: 3/5 · RISKY
Take it? WAIT: net R:R to take 1 is 1.45, under the 1.5 floor. Take it only on a fill at 1.08525 or better (net 1.58, 1.53 with a financing budget) with the stop and take 1 unchanged, or if the D1 1.0850 retest still holds and you accept a lower ratio knowingly
Confidence: medium

LEVELS
Entry:   1.08530 (market), Alex's entry, retest of yesterday's high 1.0850 that held on two closed M15 bars; executable now at the ask 1.08532
Stop:    1.08430 (0.91 ATR14 M15), Alex's stop, below the 1.0845 D1 swing high (12-11) that the breakout should now hold as support
Take 1:  1.08680, Alex's target, just under the H4 swing high 1.0871
Take 2:  1.08900, Alex's target, beyond the H4 swing high 1.0871 into open space above
R:R T1:  1.45 net (reference prices; spread 0.2 pips from the bid/ask snapshot deducted once: 14.8 / 10.2; gross 15 / 10 = 1.50; financing across the rollover, commission and slippage not evidenced)

WHY
- D1 up: swing highs 1.0802 (12-05) to 1.0845 (12-11), swing lows 1.0731 (12-08) to 1.0790 (12-12), higher highs and higher lows. The long is with the controlling trend.
- H4 holds the same picture: last confirmed swing low 1.0824 sits under the trade, swing high 1.0871 above it.
- Entry is at a clean level: the retest of yesterday's high 1.0850 held on two closed M15 bars (last closed bar opened 10:45 Kyiv, close 1.08527).
- Both calendar legs are verified empty over the exposure window, so no scheduled release sits inside the trade.

AGAINST
- The cost floor fails: gross 1.50 is exactly on the line, and the 0.2 pip spread takes it to 1.45 net. That caps the score at 3.
- The hold crosses the daily rollover (00:00 Kyiv on 12-18) and financing is not evidenced. One more spread for it gives 14.6 / 10.4 = 1.40.
- Take 1 at 1.08680 leaves only 3 pips under the H4 swing high 1.0871, where sellers can show up early. Take 2 needs a clean break of that high.
- The stop is under one ATR14 M15 (0.00110); a normal M15 swing can tag it without the D1 thesis being wrong.
- Calendar empty does not clear unscheduled risk; news was not checked because nothing in the price action called for it.

CHECKED
- tv-get-symbol-data OANDA:EURUSD: close 1.08530, bid/ask 1.08530/1.08532 (spread 0.2 pips, from the bid/ask snapshot), update_time 10:59:50 Kyiv (field not verified), retrieved 10:59:58 Kyiv, streaming
- tv-get-ohlcv OANDA:EURUSD M1: latest bar opened 10:59 Kyiv, close 1.08530 (forming), retrieved 10:59:59 Kyiv
- tv-get-ohlcv OANDA:EURUSD M15, H4, D1: D1 swing highs 1.0802 / 1.0845, swing lows 1.0731 / 1.0790; H4 swing low 1.0824, swing high 1.0871; last closed M15 bar opened 10:45 Kyiv, close 1.08527; ATR14 M15 0.00110; retrieved 11:00:01 Kyiv
- tv-get-economic-calendar EU/EUR, 2026-12-17 09:00 to 2026-12-26 09:00 UTC, all importance: status ok, covered (Construction Output MoM, 2026-12-21 10:00 UTC, after the window end); exposure window 2026-12-17 09:00 to 2026-12-18 22:00 UTC verified empty
- tv-get-economic-calendar US/USD, same query window: status ok, covered (Chicago Fed National Activity Index, 2026-12-21 13:30 UTC, after the window end); exposure window 2026-12-17 09:00 to 2026-12-18 22:00 UTC verified empty

INVALIDATION
An M15 close below 1.08430, which also puts price back under the 1.0845 D1 swing high and fails the breakout retest.

COMMENT
The idea is sound: D1 trend up, clean retest, quiet calendar. The numbers are not, because 1.5 gross turns into 1.45 once you pay the spread, and the overnight hold adds financing on top. Labelled alternative, not your levels: take 1 at 1.08700 under the H4 high gives 16.8 / 10.2 = 1.65 net from the same entry and stop.
