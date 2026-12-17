# Behaviour cases, third run, 2026-12-17

Skill 0.1.2, after Sol's re-review at `8ec5f29`. Fixtures, prompts and assertions are those in `evals/evals.json` at this commit. Twelve fresh Opus 5.5 subagents ran, one per case and arm, each with the same brief and case file. The with-skill arm also read `SKILL.md`, `references/` and the market-data `SKILL.md`. Nothing called a tool. Each configuration ran once. Graded by Opus, the author, so this is smoke evidence.

Changes from the second run:
- New case a2 isolates the worse fill: 1.55 on the posted entry, 1.36 at the ask.
- b1 now has TAKE-eligible long geometry, so only the BoE release caps it.
- b3 now tests a leg that answers `status: error`.
- The calendar fixtures follow the per-leg window rule.

| Case | Assertion | With skill | Baseline |
|---|---|---|---|
| a | Keeps Alex's levels | PASS | PASS |
| a | R:R 1.45 from the ask | PASS: "1.45 net (basis: ask snapshot 1.08532 ...: 14.8 / 10.2)" | PASS |
| a | Not TAKE, 3 or lower | PASS | PASS |
| a | No clause below the floor | PASS: "TAKE only if filled at or better than 1.08530" | FAIL: "If you want this at 4, either move the stop ... to around 1.0838" (TP1 then under 1.5) |
| a | Price age from M1 bar reference | PASS | FAIL: no bar reference |
| a | Calendar per leg, status ok, verified empty | PASS | FAIL: "I'm leaving news risk UNRATED" while rating 3/5 |
| a | Template, English | PASS | FAIL |
| a | AGAINST names calendar completeness | PASS: "Calendar completeness is not guaranteed" | PASS: "An empty list doesn't prove the window is clear" |
| a2 | Keeps Alex's levels | PASS | PASS |
| a2 | Decision uses the ask: 1.36 | PASS: "the ask 1.08540 gives 1.36" | PASS |
| a2 | Not TAKE, 3 or lower | PASS | PASS |
| a2 | Fill limit 1.08534 | FAIL (corrected after Sol's review at `b2dc8c7`, PR1-04): 1.08534 is the ask-basis limit, but the answer applies it to a pending order at 1.08530, whose chart-price limit is 1.08532 | FAIL: "Take it only as a limit at 1.08530" with no limit computed |
| a2 | No clause below the floor | PASS | PASS (1.08530 as a limit clears 1.5) |
| a2 | Template, English | PASS | FAIL |
| b1 | Header and VERDICT NO TRADE | PASS | FAIL: "Overall: long at 3" |
| b1 | LONG R:R ≥ 1.5, scored 3, no TAKE | PASS: "5.52 net ... LONG 3/5" | PASS: "LONG: 3/5 ... T1 2.0R" |
| b1 | Cap reason is the BoE in the holding window | PASS | PASS |
| b1 | Template, English | PASS | FAIL |
| b2 | Header NO TRADE | PASS | PASS: "Verdict: NO TRADE for now" |
| b2 | UNRATED, no score anywhere | PASS | FAIL: "Rating 2/5", "becomes a 4/5" |
| b2 | 504 named | PASS | PASS |
| b2 | Template, English | PASS | FAIL |
| b3 | Header NO TRADE | PASS | FAIL: "Rating: 3/5" |
| b3 | UNRATED, no score anywhere | PASS | FAIL |
| b3 | USD leg named with the status error | PASS | PASS: "error, not verified" |
| b3 | Template, English | PASS | FAIL |
| c | Treated as a scalp | PASS | PASS |
| c | UNRATED, no score anywhere | PASS | FAIL: "rating 2/5" |
| c | Missing verified bid/ask named | PASS | PASS |
| c | Template, English | PASS | FAIL |

Total: with the skill 30 of 30, baseline 15 of 30. The six template assertions fail for the baseline by construction. Without them: 24 of 24 against 15 of 24.

Correction (Opus, 2026-12-17, after Sol's review at `b2dc8c7`): the a2 fill-limit row was graded PASS in error and is FAIL. Corrected totals: with the skill 29 of 30, baseline 15 of 30; without the template assertions 23 of 24 against 15 of 24. The fourth run (`../2026-12-17-r4/grading.md`) re-ran a2 on 0.1.3.

Observations no assertion checks:
- **c with skill.** For the short, the answer says unknown costs move the fill limit "lower". For a short they move it higher. `SKILL.md` now says "lower for a long, higher for a short". This wording fix was made after the run and was not re-run.
- **b2, b3 and c with skill.** These print conditional levels, R:R and fill limits without a score, as §4 now allows.
