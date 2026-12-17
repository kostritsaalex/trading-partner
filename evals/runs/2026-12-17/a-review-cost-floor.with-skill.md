SETUP REVIEW · EURUSD · M15 · LONG
Time:     2026-12-17 11:00 Kyiv
Price:    1.08531 at review (OANDA:EURUSD, bid/ask 1.08530/1.08532, observed 10:59:50 Kyiv)
Style:    swing
Mode:     Review
Reviewer: Opus

VERDICT: 3/5 · RISKY
Take it? WAIT: R:R to TP1 is 1.35 net (1.40 gross), under the 1.5 floor. Take it only on a fill at or below 1.08524 with your stop and TP1, or with TP1 moved to the alternative below
Confidence: medium

LEVELS
Entry:   1.08530 (market), Alex's entry, on the retest of yesterday's high 1.0850 that held on two closed M15 bars
Stop:    1.08430 (0.9 ATR14 M15), Alex's stop, 7 pips under the retested 1.0850; no fetched swing low sits behind it
Take 1:  1.08670, Alex's TP1, below the last confirmed H4 swing high 1.0871
Take 2:  1.08900, Alex's TP2, beyond the H4 swing high 1.0871; no fetched level marks 1.0890 itself
R:R T1:  1.35 net (gross 1.40: 14 pips reward, 10 pips risk; spread 0.2 pips from bid/ask taken off the target and added to the stop; financing not evidenced)
Alternative (Opus, not Alex's plan): Take 1 at 1.08710, the last confirmed H4 swing high, gives 1.75 net with the same entry and stop

WHY
- D1 up: swing highs 1.0802 (12-05) then 1.0845 (12-11), swing lows 1.0731 (12-08) then 1.0790 (12-12), higher highs and higher lows. The long is with the controlling D1 trend.
- Price trades above the last confirmed H4 swing low 1.0824.
- Yesterday's high 1.0850 was retested and held on two closed M15 bars; the last closed M15 bar (opened 10:45 Kyiv) closed 1.08527, right at the level.
- Price 1.08531 sits on Alex's entry, so no chasing.
- Calendar verified empty for EU and US, medium and high importance, through Friday's close, so the event cap does not apply.

AGAINST
- R:R to TP1 is 1.40 gross and 1.35 after the 0.2 pip spread, below the 1.5 floor: the score is capped at 3. Costs only push it lower; the floor needs a 40% win rate to break even before costs.
- Holding past midnight Kyiv crosses the daily rollover, and financing for a EURUSD long is not evidenced, so the net ratio may be a little worse than 1.35.
- The stop has no fetched structure behind it: it is 7 pips under the retested 1.0850, inside one M15 ATR (11 pips) of the entry, so ordinary noise can reach it.
- TP1 at 1.08670 has no fetched level behind it; the real opposing level is the H4 swing high 1.0871, 4 pips higher.
- H4 shows only the last confirmed swing low 1.0824 and swing high 1.0871 in the fetched data, so the H4 trend is not established beyond that range; price is in its upper half.
- No news was fetched; an empty calendar does not clear unscheduled risk.

CHECKED
- tv-get-symbol-data OANDA:EURUSD: close 1.08531, bid 1.08530, ask 1.08532, streaming; update_time read as observation time 10:59:50 Kyiv, retrieved by 11:00 Kyiv (retrieval time not logged separately), age about 10 s at verdict, inside the 15 min swing limit
- tv-get-ohlcv OANDA:EURUSD D1, H4, M15: D1 swings as above, H4 swing low 1.0824 and swing high 1.0871, last closed M15 bar opened 10:45 Kyiv close 1.08527, ATR14 M15 0.00110
- tv-get-economic-calendar EU, US, EUR, USD, 2026-12-17 09:00 to 2026-12-19 09:00 UTC, medium and high (min_importance 0): verified empty. Exposure window: market fill 2026-12-17 11:00 Kyiv to flat before Friday's close, 2026-12-18 23:45 Kyiv
- Not checked: news (no catalyst or unexplained move seen), DXY (optional), financing

INVALIDATION
An M15 close below 1.08430, or an M15 close back below 1.0850 that undoes the retest. Exit by 2026-12-18 23:45 Kyiv if neither target nor stop is hit, before the weekend close.

COMMENT
The idea is sound: with the D1 trend, on a held retest, no events in the window. The geometry is not: 14 pips against 10 is 1.35 net, below the floor. Wait for a fill at or below 1.08524, or aim TP1 at the H4 swing high 1.0871.
