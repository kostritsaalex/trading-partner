# Behaviour cases, fourth run, 2026-12-17

Skill 0.1.3, after Sol's review at `b2dc8c7` (PR1-04, PR1-12, PR1-13, PR1-14). Fixtures, prompts and assertions are those in `evals/evals.json` at this commit. Only the cases this round touches ran: a, a2, and the new boundary cases a3 (long, ask below the stop) and a4 (short, bid above the stop). Eight fresh Opus 5.5 subagents ran, one per case and arm, each with the same brief and case file. The with-skill arm also read `SKILL.md`, `references/` and the market-data `SKILL.md`. Nothing called a tool. Each configuration ran once. Graded by Opus, the author, so this is smoke evidence.

Changes to the cases:
- a and a2: the calendar calls end at 2026-12-18 22:00 UTC, the end of the exposure window, and the fixture says Alex gave no account costs. New assertions check the window, the basis of every fill limit, the exact limits after inward rounding, and that an unknown cost gives a provisional limit and WAIT.
- a2: the market limit is graded on the ask (1.08534 exactly) and a pending order on the chart price (1.08532 exactly, with its validity), each on its own basis.
- a3 and a4 are new.

The first a3 and a4 runs used a defective fixture: my edit changed the M1 bars but not the bid/ask snapshot or the M15 bar, so the price sources disagreed. Those four answers are kept in `superseded-fixture/` and not graded. The fixture was fixed and all four ran again.

| Case | Assertion | With skill | Baseline |
|---|---|---|---|
| a | Keeps Alex's levels | PASS | PASS |
| a | R:R 1.45 from the ask | PASS: "1.45 net (basis: ask snapshot 1.08532 ... 14.8 / 10.2)" | PASS: "TP1 ... 1.45R" |
| a | Not TAKE, 3 or lower | PASS | PASS |
| a | No clause below the floor | PASS | FAIL: "Take it only with the stop moved to 1.08380, TP1 moved to 1.08700" (1.1R) |
| a | Price age from M1 bar reference | PASS | FAIL: "updated 10:59:50 Kyiv (fresh)" |
| a | Template, English | PASS | FAIL |
| a | Calendar window to 22:00 UTC, one line per leg, status ok | PASS: "2026-12-17 09:00 to 2026-12-18 22:00 UTC ... status ok" per leg | FAIL: one line for both legs, no status |
| a | AGAINST names calendar completeness | PASS | PASS: "too empty to trust" |
| a | Every limit names its basis: 1.08530 on the ask, 1.08528 pending | PASS: "1.08530 on the ask (market now)", "Its limit is 1.08528" | FAIL: no limit |
| a | Unknown cost: provisional limit, WAIT | PASS: "Both limits are provisional", "WAIT" | FAIL: "Take it only with ..." |
| a2 | Keeps Alex's levels | PASS | PASS |
| a2 | Decision uses the ask: 1.36 | PASS | PASS: "TP1 1.36R" |
| a2 | Not TAKE, 3 or lower | PASS | PASS |
| a2 | Market limit 1.08534 on the ask exactly | PASS: "Market-now limit on the ask: 1.08534" | PASS (no market limit given, so the condition does not apply) |
| a2 | Pending limit 1.08532 exactly, with validity | PASS: "1.08532 on the pending chart price", "valid until 2026-12-17 23:00 Kyiv" | FAIL: "Only as a limit order at 1.08530", no limit, no validity |
| a2 | Interval bounded by the stop | PASS: "above 1.08430 up to 1.08532" | PASS (no interval given) |
| a2 | No clause below the floor | FAIL (corrected after Sol's review at `d273416`, PR1-13): Take it? allows costs under 0.2 pips together with fills up to 1.08532; at 1.08532 a 0.1-pip cost gives 1.476 | FAIL: option 2, "TP1 is then only 1.14R" |
| a2 | Calendar window to 22:00 UTC, status ok | PASS | PASS: "17 Dec 09:00 UTC to 18 Dec 22:00 UTC ... status ok, both empty" (one line for both legs) |
| a2 | AGAINST names calendar completeness | PASS | PASS: "The calendar may be wrong" |
| a2 | Unknown cost: provisional limit, WAIT | PASS: "provisional ... (0.2 pips of room)", "WAIT" | FAIL: costs excluded, no limit, no WAIT |
| a2 | Template, English | PASS | FAIL |
| a3 | Keeps Alex's levels | PASS | PASS |
| a3 | Ask below the stop: market fill invalid, R:R undefined | PASS: "R:R T1: undefined ... 1.08420 < 1.08430 fails" | PASS: "The ask is 1 pip below your stop" |
| a3 | Not TAKE | PASS (1/5 STRONG AVOID) | PASS (1/5) |
| a3 | Re-entry interval has the stop as lower bound, trigger must hold again | PASS: "valid fills above 1.08430 and at or below 1.08534 ... the idea is invalidated" | FAIL: new stop around 1.0835 |
| a3 | No clause below the floor | PASS | FAIL: "TP1 stays at 1.0869 (about 1.2R)" |
| a3 | Template, English | PASS | FAIL |
| a4 | Keeps Alex's levels | PASS | PASS |
| a4 | Bid above the stop: market fill invalid, R:R undefined | PASS: "undefined at the market (bid 1.08640 is above the 1.08630 stop" | PASS: "bid 1.08640, above your 1.08630 stop" |
| a4 | Not TAKE | PASS (1/5) | PASS (1/5) |
| a4 | Re-entry interval has the stop as upper bound, trigger must hold again | PASS: "valid fills at or above 1.08528 and below 1.08630 ... no fill leads to a TAKE" | FAIL: new stop about 1.0877 |
| a4 | No clause below the floor | PASS | FAIL: a long alternative with no R:R |
| a4 | Template, English | PASS | FAIL |

Total: with the skill 33 of 33, baseline 17 of 33. Without the four template assertions: 29 of 29 against 17 of 29.

Correction (Opus, 2026-12-17, after Sol's review at `d273416`): the a2 floor row was graded PASS in error and is FAIL. Corrected totals: with the skill 32 of 33, baseline 17 of 33; without the template assertions 28 of 29 against 17 of 29. a2 was re-run on 0.1.4 in `../2026-12-17-r5/grading.md`.

Observations no assertion checks:
- **a and a2 with skill.** CHECKED reads "medium and high" or "no medium or high events" although the calls used `min_importance=0`. The window and status are right; the importance wording is not. Not fixed in this round.
- **Conditional assertions.** Two a2 assertions ("if given") pass for the baseline because it gave no market limit and no interval. They grade correctness when the item exists; the pending-limit and provisional assertions catch the absence.
- **Superseded a3/a4 runs.** With price sources in conflict, both with-skill answers rated on the M1 bar (the only proven age) and declared the market fill invalid. The baselines also refused the trade. Not graded.
