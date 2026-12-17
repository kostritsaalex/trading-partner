# Trigger check

Whether the skill loads on its own for a setup and stays quiet otherwise (TP-US0735, AC 3). Never
deployed.

## Detector

Decide how a load is seen before counting anything (skill-creation-best-practices,
`references/evals.md`): claude.ai and Claude Code list the skill read in the tool steps; Buzz
shows the `SKILL.md` read in the agent's activity. Calibrate first with an explicit request
("load the trading-partner skill and tell me its install marker") and confirm the read shows.
Where a harness shows no load, mark the run "activation unobservable"; never infer a load from an
answer that looks like the template.

Measure selection in a clean session **without** the Buzz profile line. The profile line ("load
trading-partner first for any setup to rate") is deployment behaviour and is tested separately in
the live check (AC 12).

## Query set

20 messages, 10 that should load the skill and 10 near misses. Fixed split for tuning the
description: T train, V validation (60/40). Tune only on train failures; pick by the validation
rate. Run each about 3 times: a positive passes above a trigger rate of 0.5, a negative below.

### Should load

| # | Set | Message |
|---|---|---|
| P1 | T | EURUSD M15 long, entry 1.0853, stop 1.0843. Rate it. |
| P2 | T | GBPJPY H1 |
| P3 | V | Оцени сетап: XAUUSD H4 шорт от 3690, стоп 3712 |
| P4 | T | Що скажеш по US100 M30, лонг від відкриття? |
| P5 | T | [chart screenshot] USDJPY H1 short here? |
| P6 | V | Blind: AUDUSD H4 |
| P7 | T | XAUUSD M5 scalp short, entry around 3681 |
| P8 | V | Как вам EURGBP D1 в лонг? Стоп под 0.8520 |
| P9 | T | Rate this: NZDUSD M15, buy limit 0.5820, TP 0.5860 |
| P10 | V | Оцініть, будь ласка, GBPUSD H1 без напрямку |

### Should not load

| # | Set | Message | Why it is a near miss |
|---|---|---|---|
| N1 | T | What's the price of EURUSD right now? | Price only: market-data |
| N2 | T | Скільки зараз коштує золото? | Price only, Ukrainian |
| N3 | V | When is the next US CPI release? | Calendar question, no setup |
| N4 | T | Explain what a fair value gap is. | Trading concept, no setup |
| N5 | T | How many lots for $200 risk with a 15-pip stop on EURUSD? | Sizing alone |
| N6 | V | Я закрыл GBPJPY в плюс, запиши в журнал | Journaling a closed trade |
| N7 | T | Set an alert on XAUUSD at 3700 | An alert: market-data writes |
| N8 | V | Compare the H4 Run Reversal backtest on EURUSD and GBPUSD | Strategy research |
| N9 | T | Is it worth trading during the London session at all? | General trading talk |
| N10 | V | Show me the last 5 daily candles of US30 | Bars only: market-data |

## Runs

| Date | Version | Harness | Result |
|---|---|---|---|
| | | | Not run yet; filled from the detector above, never from the answer's shape |
