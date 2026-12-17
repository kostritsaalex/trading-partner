# Scoring: anchors, caps, trend, events

Read this during step 6 of `SKILL.md`. The scale, its outcomes, the 1.5 floor and the event rule
were accepted by Alex on 2026-12-17 (story TP-US0735, AC 4). They are policy, not evidence: 1.5
needs a 40% break-even win rate before costs and says nothing about this setup's win rate.

## Anchors

Start from what the setup is, then apply caps.

| Score | Use it when |
|---|---|
| 5 | Eligible; with the controlling trend or after a confirmed reversal; a clean level at entry; R:R to take 1 of 1.5 or more after costs; no release in the exposure window; nothing material in AGAINST beyond normal risk |
| 4 | Eligible and every cap clear, with minor issues you name in AGAINST |
| 3 | A cap applies, or the setup needs a condition first; say the condition in "Take it?" |
| 2 | Poor geometry or structure: R:R far below the floor, entry in the middle of a range, a stop with no structure behind it |
| 1 | Severe structural failure: the trade fights a fresh, confirmed break against it, or the invalidation is already hit |

## Caps

Apply every cap that fits; the lowest one wins.

- **R:R to take 1 below 1.5** (net when every applicable cost is evidenced and inside it, else
  `gross of <the named costs>`): at
  most 3. An applicable unknown cost makes the fill limit provisional and caps a setup otherwise
  eligible for TAKE at WAIT until it is checked; an invalidated setup keeps AVOID or STRONG AVOID
  (`SKILL.md`, section 5).
- **Against the controlling trend without a confirmed reversal**: at most 3 (see "Trend").
- **Release in the exposure window** (see "Events"): at most 3, or WAIT.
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
- **Confirmed reversal**: a closed bar beyond the latest confirmed swing in the adverse direction
  (for a long against a downtrend, a close above the last swing high), plus a retest that holds
  when the setup needs a retest before entry.
- A range edge or a mixed picture is described (room to the other side, what conflicts), not
  scored as agreement.

## Events

- Check every relevant high-impact release (calendar `importance` 1) from the earliest possible fill to the last intended
  exit, with its linked decision or press conference.
- A release inside that window: at most 3 (WAIT), unless the plan names a deadline before the
  release, and before a linked press conference, by which the position is flat and any pending
  entry is cancelled. Then rate the shortened window.
- A tentative release time, or a pending entry that could still fill across the release: WAIT or
  lower.
- After a release: a fresh rating with a fresh trigger and rechecked execution conditions, in any
  style. No holding through releases in v1. No fixed blackout minutes.

## Example

Illustrative only: the instrument, prices and events below are made up to show the layout. A real
answer carries only fetched data.

```
SETUP REVIEW · EURUSD · M15 · LONG
Time:     2026-12-17 11:12 Kyiv
Price:    1.08531 at review (OANDA:EURUSD, bar reference M1 opened 11:11 Kyiv, age at most 1 min, limit 15 min; bid/ask snapshot 1.08530/1.08532, time not verified)
Style:    swing
Mode:     Review
Reviewer: Opus

VERDICT: 3/5 · RISKY
Take it? WAIT: US CPI at 15:30 Kyiv tomorrow is inside the holding window, and financing over tonight's rollover is unknown. Re-rate after the release, or re-rate a plan that is flat by 15:00 Kyiv on that shorter window once financing is checked; then TAKE only for a fill above 1.08390 and at or below 1.08538 minus the financing (0.0001 per pip), on the ask
Confidence: medium

LEVELS
Entry:   1.08530 (market), Alex's entry, retest of yesterday's high; snapshot ask 1.08532
Stop:    1.08390 (1.1 ATR14 M15), below the 08:00 swing low that the retest must hold
Take 1:  1.08760, last confirmed H4 swing high
Take 2:  1.08950, prior week high
R:R T1:  1.61 gross of financing (basis: ask snapshot 1.08532, spread inside it: 22.8 / 14.2; financing over the rollover not evidenced)
Fill limit: 1.08538 on the ask, provisional ceiling before financing. Valid asks after financing is checked: above 1.08390 and at or below 1.08538 minus the financing (0.0001 per pip), rounded down to the price tick

WHY
- D1 up: higher swing highs and lows since 2026-12-09; H4 up, last confirmed swing low 1.08240.
- Retest of yesterday's high held on two closed M15 bars.

AGAINST
- US CPI inside the holding window caps the score at 3.
- Take 1 sits under the H4 swing high, where the last two rallies stalled.
- Financing over the rollover is not evidenced. At the snapshot ask 1.08532 it has 0.6 pips of room; every pip of it lowers the ask limit 1.08538 by a pip.
- Calendar completeness is not guaranteed; an unlisted release is possible.

CHECKED
- tv-get-symbol-data OANDA:EURUSD: close 1.08531, bid/ask snapshot 1.08530/1.08532, update_time 11:11:58 Kyiv (field not verified), retrieved 11:12:03 Kyiv, streaming
- tv-get-ohlcv OANDA:EURUSD M1: latest bar opened 11:11 Kyiv, close 1.08531; M15, H4, D1: 150 bars each, last closed M15 bar opened 10:45 Kyiv
- tv-get-economic-calendar EU/EUR, 2026-12-17 09:12 to 2026-12-18 22:00 UTC (the exposure window, to Friday's close), min_importance=0 (medium and high): status ok, verified empty (provider answer)
- tv-get-economic-calendar US/USD, same window: status ok; US CPI 2026-12-18 13:30 UTC, high

INVALIDATION
An M15 close below 1.08390.

COMMENT
Good structure, but the release and an unchecked financing cost decide it. Wait: re-rate after CPI, or check financing, re-rate a plan flat by 15:00 Kyiv, and buy only on a fresh ask above 1.08390 and at or below 1.08538 minus the financing.
```
