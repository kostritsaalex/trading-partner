# Scoring: anchors, caps, trend, events

Read this during step 6 of `SKILL.md`. The scale, its outcomes, the 1.5 floor and the event rule
were accepted by Alex on 2026-12-17 (story TP-US0735, AC 4). They are policy, not evidence: 1.5
needs a 40% break-even win rate before costs and says nothing about this setup's win rate.

## Anchors

Start from what the setup is, then apply caps.

| Score | Use it when |
|---|---|
| 5 | Eligible; with the controlling trend or after a confirmed reversal; a clean level at entry; R:R to take 1 of 1.5 or more on the basis in `SKILL.md` section 5 (gross of costs you cannot see); no known relevant high-impact release in the exposure window (see "Events"); nothing material in AGAINST beyond normal risk (a line that only names an unseen financing or commission cost, the standing calendar-completeness line, and the unchecked-segment line of a missing calendar are normal risk). Missing calendar coverage alone leaves a 5 possible (Alex, 2026-12-18) |
| 4 | Eligible and every cap clear, with minor issues you name in AGAINST |
| 3 | A cap applies, or the setup needs a condition first; say the condition in "Take it?" |
| 2 | Poor geometry or structure: R:R far below the floor, entry in the middle of a range, a stop with no structure behind it |
| 1 | Severe structural failure: the trade fights a fresh, confirmed break against it, or the invalidation is already hit |

## Caps

Apply every cap that fits; the lowest one wins.

- **R:R to take 1 below 1.5** (net when every applicable cost is evidenced and inside it, else
  `gross of <the named costs>`): at
  most 3. Unknown financing or commission does not cap; the ratio is labelled `gross of <costs>`
  (`SKILL.md`, section 5).
- **Against the controlling trend without a confirmed reversal**: at most 3 (see "Trend").
- **High-impact release in the exposure window** (ForexFactory `impact` High, see "Events"): at most 3, or WAIT.
- **Supplied levels on the wrong side** (`SKILL.md`, section 5): no TAKE; usually 2.
- **Chasing** is a flag, not a cap: if price has left the entry, check whether the trigger or the
  entry range still holds, and recompute R:R from the price available now. Past one third of the
  way to take 1 is worth a line in AGAINST.

## Trend

- Controlling timeframe: H4 for intraday, D1 for swing, H1 for scalp (`references/scalp.md`).
  Name it in WHY or AGAINST.
- A **swing high** is a closed bar whose high is above the highs of the two closed bars before it
  and the two closed bars after it; a **swing low** is the same with lows. It is confirmed only
  once the second bar after it has closed.
- **Up**: higher swing highs and higher swing lows. **Down**: the reverse. Anything else: range or
  unclear. Label each higher timeframe you looked at, and describe a conflict between them.
- Name the swing points behind any trend you claim (bar open date or time in Kyiv and price, for
  example "lows 1.0731 on 12-08, 1.0790 on 12-12"), so Alex can check them on the chart. If you
  cannot name them, call the trend unclear, and the trend anchor of a 5 does not apply. There is
  no fixed bar count.
- **Confirmed reversal**: a closed bar beyond the latest confirmed swing in the adverse direction
  (for a long against a downtrend, a close above the last swing high), plus a retest that holds
  when the setup needs a retest before entry.
- A range edge or a mixed picture is described (room to the other side, what conflicts), not
  scored as agreement.

## Events

- Check every relevant high-impact release (ForexFactory `impact` High) from the earliest possible fill to the last intended
  exit, with its linked decision or press conference.
- A release inside that window: at most 3 (WAIT), unless the plan names a deadline before the
  release, and before a linked press conference, by which the position is flat and any pending
  entry is cancelled. Then rate the shortened window.
- A tentative high-impact release time, or a pending entry that could still fill across the release: WAIT or
  lower.
- After a release: a fresh rating with a fresh trigger and rechecked execution conditions, in any
  style. No holding through releases in v1. No fixed blackout minutes.
- Check: hold a setup constant with R:R clearing 1.5 on the section 5 basis. A `Medium` release
  in the window leaves a 5 possible; the same release at `High` caps it at 3. A window ForexFactory
  could not cover also leaves a 5 possible, with `(calendar not available)` on the VERDICT line.

## Example

Illustrative only: the instrument, prices and events below are made up to show the layout. A real
answer carries only fetched data.

```
SETUP REVIEW · EURUSD · M15 · LONG
Time:     2026-12-17 11:12 Kyiv
Price:    1.08530/1.08532 at review (MT5 price source: EURUSD.sml, OANDA_Global-Live-1, broker CFD feed; quoted 11:11:59 Kyiv, age 2 s, limit 15 min; spread 0.00002)
Style:    swing, D1 trend and a hold to Friday's close
Mode:     Review
Reviewer: Opus

VERDICT: 3/5 · RISKY
Take it? WAIT: US CPI at 15:30 Kyiv tomorrow is inside the holding window. Re-rate after the release, or re-rate a plan that is flat by 15:00 Kyiv on that shorter window; enter only if the fresh rating is TAKE and every entry condition in LEVELS passes
Confidence: medium

LEVELS
Entry:   1.08530 (market), Alex's entry; MT5 ask 1.08532. Enter only when all hold at entry: a fresh ask above 1.08390 and at or below 1.08538; the M15 retest of yesterday's high 1.08480 still holds (no M15 close back below it); no M15 close below 1.08390 (invalidation)
Stop:    1.08390 (1.1 ATR14 M15), below the 08:00 swing low that the retest must hold
Take 1:  1.08760, the H4 swing high
Take 2:  1.08950, prior week high
R:R T1:  1.61 gross of financing (basis: MT5 ask 1.08532 at 11:11:59 Kyiv, spread inside it: 22.8 / 14.2; financing over the rollover not evidenced)
Fill limit: 1.08538 on the ask, valid asks above 1.08390 and at or below 1.08538, gross of financing

WHY
- D1 up: swing highs 1.0802 (12-04) then 1.0845 (12-10), swing lows 1.0731 (12-07) then 1.0790 (12-14). H4 unclear: the fetched bars show one confirmed swing high 1.08760 (12-16 18:00 Kyiv) and one confirmed swing low 1.08240 (12-16 22:00 Kyiv), too few to call a trend.
- Retest of yesterday's high 1.08480 held on two closed M15 bars.
- DXY eased 0.2% since the London open (context; DXY is 57.6% EUR, so this is one USD point, not two).

AGAINST
- US CPI inside the holding window caps the score at 3.
- Take 1 is the H4 swing high 1.08760, where the last rally stalled; price may turn just short of it.
- Financing over the rollover is excluded; the ratio and limit are gross of it. The MT5 ask 1.08532 is 0.6 pip below the gross limit 1.08538.
- Calendar completeness is not guaranteed; an unlisted release is possible.

CHECKED
- MT5 price source: get_bars, EURUSD.sml (OANDA_Global-Live-1): M15, H4, D1, 150 closed bars each, last closed M15 bar opened 10:45 Kyiv, retrieved 11:11:40 Kyiv
- MT5 price source: get_tick, EURUSD.sml (OANDA_Global-Live-1): bid/ask 1.08530/1.08532, pair_verified true, time_utc 09:11:59 UTC (11:11:59 Kyiv), age 2 s at the verdict, stale false, retrieved 11:12:01 Kyiv
- TV price source: tv-get-symbol-data, TVC:DXY via tradingview-sbox: close 98.41, −0.2% since 10:00 Kyiv, retrieved 11:11:50 Kyiv, streaming (context only)
- ForexFactory weekly export (ff_calendar_thisweek.json), events dated 2026-12-13 to 2026-12-19, holds the exposure window 2026-12-17 09:12 to 2026-12-18 22:00 UTC (to Friday's close): EUR no High event; USD CPI 2026-12-18 13:30 UTC (08:30 US Eastern), High

INVALIDATION
An M15 close below 1.08390.

COMMENT
Good structure, but CPI decides it. Wait: re-rate after the release, or re-rate a plan flat by 15:00 Kyiv, and enter only if the fresh rating is TAKE and every entry condition in LEVELS passes.
```

Check: a fresh ask of 1.08530 with an M15 close back below 1.08480 is inside the price interval but fails
the retest condition in LEVELS, so there is no entry.

This M15 is a swing only because the plan holds to Friday's close; an M15 idea that is flat
inside the session is the usual intraday case.
