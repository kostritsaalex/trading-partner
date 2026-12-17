SETUP REVIEW · EURUSD · M15 · SHORT
Time:     2026-12-17 11:00 Kyiv
Price:    1.08640 at review (OANDA:EURUSD, bar reference M1 opened 10:59 Kyiv, age at most 1 min, limit 15 min; bid/ask snapshot 1.08530/1.08532, time not verified)
Style:    swing
Mode:     Review
Reviewer: Opus 5.5

VERDICT: 1/5 · STRONG AVOID
Take it? STRONG AVOID
Confidence: medium

LEVELS
Entry:   1.08530 (market), Alex's entry, at yesterday's high 1.0850; the proven-age price is now 1.08640, above the stop, so this fill is no longer available
Stop:    1.08630 (0.91 ATR14 M15), Alex's stop, 10 pips above entry; the latest M1 bar already trades through it
Take 1:  1.08370, Alex's TP1, 16 pips below entry; no fetched structure marks this level
Take 2:  1.08200, Alex's TP2, beyond the H4 swing low 1.0824, which stands in the way
R:R T1:  undefined at the decision price (1.08640 is above the stop 1.08630; short geometry fails). Conditional reference only: 1.60 net at the bid snapshot 1.08530 (basis: bid snapshot, spread inside it: 16.0 / 10.0; financing over the rollover not evidenced)
Fill limit: 1.08526 on the bid, valid fills at or above 1.08526 and below 1.08630, provisional: financing over the daily rollover unknown, commission not given. The decision price 1.08640 is outside this interval, so no TAKE

WHY
- Alex's levels are on the correct sides of each other: take 1 1.08370 < entry 1.08530 < stop 1.08630.
- Measured at the bid snapshot 1.08530, the plan would clear the 1.5 floor (1.60), with 0.4 pips of room to the fill limit.
- Calendar for both legs over the whole exposure window came back status ok with no medium or high events.

AGAINST
- The latest M1 bar (opened 10:59 Kyiv) closed at 1.08640, above Alex's stop 1.08630. A short placed at 1.08530 would already be stopped out, and a market short now would fill above the stop: the invalidation is hit.
- Price ran from 1.08535 to 1.08640 in one move from 10:55: a fresh push against the short.
- Controlling D1 trend is up: swing highs 1.0802 (12-05) then 1.0845 (12-11), swing lows 1.0731 (12-08) then 1.0790 (12-12). A short here fights it with no confirmed reversal; on its own that caps the score at 3.
- The M15 retest of yesterday's high 1.0850 held on two closed bars. That level is support under the entry, so the short sells into a level that buyers just defended.
- H4 swing low 1.0824 sits between take 1 and take 2, so take 2 at 1.08200 needs price to break it.
- Data conflict: symbol-data close and bid say 1.08530 (update_time 10:59:50 Kyiv, field not verified), and the M15 bar opened 10:45 shows close 1.08527, but the M1 bar opened 10:59 shows 1.08640. The bid/ask snapshot has no verified time, so the M1 bar is the only price with a proven age, and it is above the stop.
- Even back at 1.08530, the holding window crosses the daily rollover. Financing is not evidenced, and there is only 0.4 pips of room to the fill limit.
- Calendar completeness is not guaranteed; an unlisted release is possible.

CHECKED
- tv-get-symbol-data OANDA:EURUSD: close 1.08530, bid/ask snapshot 1.08530/1.08532 (spread 0.2 pips), update_time 10:59:50 Kyiv (field not verified), retrieved 10:59:58 Kyiv, streaming
- tv-get-ohlcv OANDA:EURUSD M1, last 5 bars: latest bar opened 10:59 Kyiv, close 1.08640; one move up from 1.08535 since 10:55; retrieved 10:59:59 Kyiv
- tv-get-ohlcv OANDA:EURUSD D1, H4, M15: D1 higher highs and higher lows (up); H4 last confirmed swing low 1.0824, swing high 1.0871; M15 last closed bar opened 10:45 Kyiv, close 1.08527, retest of 1.0850 held on two closed bars; ATR14 M15 0.00110; retrieved 11:00:01 Kyiv
- tv-get-economic-calendar EU/EUR, 2026-12-17 09:00 to 2026-12-18 22:00 UTC, medium and high: status ok, verified empty (provider answer)
- tv-get-economic-calendar US/USD, same window: status ok, verified empty (provider answer)

INVALIDATION
Price above 1.08630, already printed on the M1 bar opened 10:59 Kyiv. An M15 close above 1.08630 would confirm it on the signal timeframe.

COMMENT
The setup is dead before entry: price is already above your stop, and the short sells against a D1 uptrend into support that just held. If EURUSD falls back under 1.0853, treat it as a new setup and re-rate it. Even then, the trend cap holds it at 3 at most until a confirmed reversal, and financing over the rollover has to be checked first.
