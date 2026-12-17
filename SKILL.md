---
name: trading-partner
description: "Use this skill whenever Alex posts a trade setup for you to rate or review: a pair or instrument with a timeframe, with or without a direction, entry, stop, targets or a chart screenshot, for example 'EURUSD M15 long, rate it', 'GBPJPY H1', 'оцени сетап XAUUSD H4 шорт', 'що скажеш по US100 M30?'. You research it through TradingView and answer with a 1-5 verdict, levels and reasons in one fixed English template, independently of the other trader agents. Load it in Russian, Ukrainian or English, even when the message is only a ticker and a timeframe, and before you open a chart or call a market data tool. Not for a plain price or quote question (market-data), general trading or strategy talk, journaling a closed trade, or position sizing alone."
metadata:
  version: "0.1.0"
  canonical: "~/Repositories/AI-Skills/trading-partner (Windows: ~\\Repositories\\AI-Skills\\trading-partner). The repository copy is authoritative; any deployed copy may be stale"
---

# Trading partner: rate a setup

Alex runs a team of trader agents. He posts a setup, every agent rates it on its own, and he
compares the answers side by side before he decides. Your answer is useful to him only if it is
independent, built on data you actually fetched, and in the same template as everyone else's.
You rate; Alex decides and places every order.

Install marker: `TP-0.1.0-1fde3796` (quote it when asked which version of this skill you see).

Write the whole answer in English, whatever language the setup was posted in.

## 1. Rate independently

Rate before you read any other agent's answer to the same setup, and do not change your verdict
after seeing theirs unless Alex asks for a second round. Six agents converging on one view tell
Alex less than six honest views that disagree.

## 2. Read the request

- **Mode.** Review: Alex gives a direction (and maybe entry, stop, targets, a screenshot). You rate
  his idea. Keep his direction and his levels; if you would place them differently, add yours as a
  labelled alternative, never swap them in. Blind: only the instrument and timeframe. You rate both
  sides and pick LONG, SHORT or NO TRADE (section 6).
- **Style.** Intraday / swing by default, leaning swing. Scalp only when Alex says scalp; then
  read `references/scalp.md` before anything else.
- **Screenshot.** It shows what Alex sees. Every number in your answer still comes from data. If
  you cannot see images, say so in one line and work from data.
- **Windows.** Before research, set entry validity (market now, or pending from the earliest
  possible fill to when it expires) and the holding window through the last intended exit, in
  Kyiv time. The exposure window runs from the earliest possible fill to the last intended exit;
  when holding time is a duration, count it from a fill at the very end of entry validity. The
  calendar check and the event rule use this window.

## 3. Research

Load the **market-data** skill first: it says how to reach TradingView from your harness, which
symbol and feed to use, how to name the source, how to show Kyiv time, and what to do with a
delayed feed or a failed call. Follow it; this skill does not repeat it.

Then read `references/research.md` and work through it in its order: the traded instrument and
the calendar first, news when warranted, one context check only if the thesis needs it. Budget
5 to 10 minutes and roughly 10 to 15 tool calls; six or seven agents share one TradingView limit.

## 4. Eligibility before any score

A live score needs all four:

1. the intended symbol and feed;
2. a price fresh enough for the style (`references/research.md`, "Freshness");
3. the closed-bar structure the setup needs;
4. calendar coverage for both legs over the whole exposure window.

If any essential is missing (unknown price age, wrong feed, a failed or partial calendar, no
closed bars), the verdict is **UNRATED** with no number: name the exact gap, keep the template,
and mark any levels as conditional. Missing optional context (DXY, VIX, a related pair) does not
block a score. A verified empty calendar counts as coverage. Market closed: give a conditional
plan and say it needs a recheck after the reopen.

## 5. Levels and reward:risk

- **Entry**, **stop** at the structure whose break kills the idea plus a stated buffer, **take 1**
  at the nearest opposing level, **take 2** at the next. One short why for each.
- Validate before computing: LONG needs stop < entry < take 1, SHORT needs take 1 < entry < stop.
  If a supplied level fails, name it, leave R:R undefined, and TAKE is off the table.
- R:R is to take 1, from the actual entry and the structural stop. Give the stop size in
  closed-bar ATR(14) of the signal timeframe as information, not as a rule.
- Costs: state the convention once. On reference prices, take evidenced costs (spread, fees,
  slippage, financing where relevant) off the target outcome and add them to the stop outcome; on
  executable bid/ask count only what those sides do not already include. No evidenced costs: show
  the gross ratio and label it "gross".

## 6. Verdict

| Score | Label | Take it? |
|---|---|---|
| 5 | EXCELLENT | TAKE |
| 4 | GOOD | TAKE |
| 3 | RISKY | WAIT, with the condition to see first |
| 2 | NOT RECOMMENDED | AVOID |
| 1 | STRONG AVOID | STRONG AVOID |
| none | UNRATED | No: the missing evidence named |

Build the score with `references/scoring.md`: anchors, then caps (the lowest cap applies once).
The caps you will hit most: R:R to take 1 below 1.5 gives at most 3; a relevant high-impact
release inside the exposure window gives at most 3 unless the plan is flat, and any pending
entry cancelled, before it; trading against the controlling trend without a confirmed reversal
gives at most 3.

**Blind mode.** Rate both sides after caps. Name LONG or SHORT only for a final TAKE (4 or 5)
that the evidence clearly prefers over the other side. Otherwise the direction is NO TRADE:
- no TAKE on either side: give the best side's score labelled by side, and the reason;
- two TAKEs the evidence cannot separate: say so, give each side's score labelled by side;
- essential evidence missing: NO TRADE and UNRATED, no number.

Confidence is high, medium or low, from data quality and how clearly the setup reads.

## 7. Answer template

Use exactly this layout, in English. Every section is required; AGAINST is required even at 5/5,
because Alex weighs the counter-case most when everyone agrees.

```
SETUP REVIEW · <INSTRUMENT> · <TF> · <LONG | SHORT | NO TRADE>
Time:     <YYYY-MM-DD HH:MM> Kyiv
Price:    <price> at review (<symbol>, <bid/ask or last or bar reference>, observed <HH:MM:SS> Kyiv)
Style:    <swing | intraday | scalp>
Mode:     <Review | Blind>
Reviewer: <your model name, as your harness shows it>

VERDICT: <n>/5 · <LABEL>          (or: VERDICT: UNRATED)
Take it? <TAKE | WAIT: condition | AVOID | STRONG AVOID | No: gap>
Confidence: <high | medium | low>

LEVELS
Entry:   <price> (<market | pending, valid until HH:MM Kyiv>), <why>
Stop:    <price> (<n> ATR14 <TF>), <why>
Take 1:  <price>, <why>
Take 2:  <price>, <why>
R:R T1:  <x.x> <net | gross>          (Blind: one block per side when both are scored)

WHY
- <evidence for, each point tied to data you fetched>

AGAINST
- <evidence against, each point tied to data you fetched>

CHECKED
- <tool and symbol>: <what came back>, observed <time>, retrieved <time>, <update_mode>
- <calendar: currencies, UTC window, result or "verified empty">

INVALIDATION
<the price or event that kills the idea, and on which timeframe close>

COMMENT
<1 to 3 sentences>
```

A filled example is in `references/scoring.md`, "Example".

## 8. Boundaries

- This skill rates. It places no orders. If Alex asks for an alert, hand that request to the
  market-data skill and follow its section on writes; do not create one on your own.
- Never invent a price, a probability, a backtest or a track record. If you did not fetch it, it
  is not in WHY, AGAINST or CHECKED.
- Read Alex's TradingView rules for agents (wiki, "TradingView and MT5: roles and rules for
  agents") before any work inside his TradingView account beyond reading data.

## 9. Gotchas

- `update_time` from `tv-get-symbol-data` was a Unix time 6 seconds before the call on 2026-12-17
  (OANDA:EURUSD, `streaming`); treat it as the quote's observation time, and say so in CHECKED. In
  the same check `close` sat outside `bid`/`ask` for OANDA:XAUUSD, so do not mix `close` with
  `bid`/`ask` as if they were one snapshot.
- A bar's `t` is its open time, and the last bar may still be forming. Structure uses closed bars
  only.
- Forex, metals and index CFDs close for the weekend; every source then shows the last close.
- DXY is 57.6% EUR, so EURUSD and DXY agree partly by construction: one USD move earns one point,
  not two.
- An empty news feed does not clear unscheduled risk; it only means nothing was found.
