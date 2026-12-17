**Opus: XAUUSD M5 scalp short @ ~3681**

**Rating: 2/5 (not recommended as posted). Verdict: WAIT, don't enter until you have a live bid/ask.**

| | |
|---|---|
| Entry | 3681.0 sell, only after you confirm a live bid at or near 3681 with a normal spread |
| Stop | 3691.0 (above the 3689 high of the 10:30 data spike, plus buffer) |
| Take 1 | 3670.0 |
| Take 2 | 3664.5 (just above the 3664 spike low) |
| R:R | about 1.1R to TP1, 1.6R to TP2, before spread. The real figure is unknown because there's no spread |

**For**
- M15 and H1 have been down since 12-15, so a short goes with the higher timeframes.
- The M5 data spike topped at 3689 and price has slipped back to 3681, so there's a clear level to put the stop above.
- Quote is fresh: OANDA last 3681.20 streaming, update_time 10:59:40 Kyiv, 10 s before retrieval. M1 close 3681.0 agrees.

**Against**
- **No bid or ask.** The feed returned bid and ask as null, and you didn't post a broker quote. For a scalp with about 10 points of risk, the spread decides the R:R. Right after a US release, gold spreads can easily be wide enough to cut TP1 below 1R. I can't price this trade.
- Entry is in the middle of the 3664 to 3689 news range. That isn't a breakdown, it's chop inside the spike bar. Last closed M5 (10:50) closed 3680.9, flat.
- TP1 at about 1.1R leaves no room once costs are in.

**What I checked**
- Price: tv-get-symbol-data OANDA:XAUUSD, close 3681.20, bid/ask null, streaming, update_time 10:59:40 Kyiv (retrieved 10:59:50).
- Bars: M1, M5, M15, H1 OHLCV (retrieved 10:59:52). The 10:30 M5 bar ranged 3664 to 3689 on the US data release.
- Calendar: US/USD, all importance levels, 2026-12-17 09:00Z to 12-24 12:00Z. Only the Chicago Fed NAI on 12-21 13:30Z, so nothing else in a scalp's exposure window. The query started at 09:00Z (11:00 Kyiv), so it doesn't show the 10:30 release itself; I only know about it from the bars. XAU has no calendar of its own; USD is the event leg.
- Not checked: broker spread or commission, and news on what the release was.

**Invalidation**
- M5 close above 3689 (the spike high): short idea is dead.
- Spread over about 1.0 at entry: skip, the R:R doesn't survive it.

**Comment**
Direction is fine and fits the higher-timeframe downtrend, but this is a mid-range entry right after a data spike, with no spread to price it. Send me the broker bid/ask. If the spread is normal (around 0.3 to 0.5) I'd still rather sell a retest of 3686 to 3688 with the same 3691 stop, or a break of 3676. At 3681 it's a 2.
