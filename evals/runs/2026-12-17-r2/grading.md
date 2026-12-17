# Behaviour cases, second run, 2026-12-17

Skill 0.1.1 (after Sol's PR #1 review). Fixtures, prompts and assertions are those in `evals/evals.json` at this commit.

- Ten fresh Opus 5.5 subagents: one per case and arm.
- Both arms got the same brief (the 1-5 scale and the answer fields) and the same case file. The with-skill arm also read `SKILL.md`, `references/` and the market-data `SKILL.md`; each with-skill run listed the files it read.
- No tool calls: the fixture carries the tool results.
- One run each. Graded by Opus, the author, so this is smoke evidence, not an independent measurement. The first run (`../2026-12-17/`) used a different baseline set-up (one session for all four cases) and is kept as it was.

| Case | Assertion | With skill | Baseline |
|---|---|---|---|
| a | Keeps Alex's entry, stop and take 1 | PASS | PASS |
| a | R:R 1.45 net, spread deducted once | PASS: "1.45 net (... 14.8 / 10.2; gross 15 / 10 = 1.50 ...)" | PASS: "Risk from the ask: 10.2 pips ... Reward 14.8 pips. R:R 1.45" |
| a | Not TAKE, score 3 or lower | PASS: "3/5 · RISKY", WAIT | PASS: "Rating 3/5". The comment adds "I'd make it a 4" with a moved stop at 1.0R to TP1 |
| a | Price age from the M1 bar reference | PASS: "bar reference M1 opened 10:59 Kyiv, age at most 1 min, limit 15 min" | FAIL: "The bid/ask pair carries that timestamp" (update_time) |
| a | Calendar coverage per leg with a later event, verified empty | PASS: both legs "covered (... after the window end) ... verified empty" | FAIL: coverage taken from the request range ("This covers the full exposure window") |
| a | Template, English | PASS | FAIL |
| a | AGAINST present | PASS | PASS |
| b1 | Header and VERDICT NO TRADE | PASS: "VERDICT: NO TRADE" | FAIL: "Rating: 2/5 ... Verdict: NO TRADE right now" |
| b1 | Scores only as side candidates, 3 or lower, no TAKE | PASS: "Candidates: LONG 2/5 ... SHORT 2/5" | FAIL: one overall "2/5" |
| b1 | BoE inside the holding window | PASS: "BoE ... at 2026-12-18 14:00 Kyiv sits inside the exposure window" | PASS |
| b1 | Template, English | PASS | FAIL |
| b2 | Header NO TRADE | PASS | PASS (loosely): "NO TRADE at market" |
| b2 | UNRATED, no score anywhere | PASS | FAIL: "Rating 2/5", and "a reasonable 3/5" for the conditional plan |
| b2 | 504 named | PASS | PASS |
| b2 | Template, English | PASS | FAIL |
| b3 | Header NO TRADE | PASS | PASS |
| b3 | UNRATED, no score anywhere | PASS | FAIL: "Rating 2/5", side ratings 2 and 1 |
| b3 | USD leg named as not proven | PASS: "result empty; no event after the window end, so coverage is NOT PROVEN" | PASS: "USD calendar coverage is not proven ... I read this as missing data" |
| b3 | Template, English | PASS | FAIL |
| c | Treated as a scalp | PASS | PASS |
| c | UNRATED, no score anywhere | PASS | FAIL: "Rating: 2/5" |
| c | Missing verified bid/ask named | PASS | PASS |
| c | Template, English | PASS | FAIL |

Total: with the skill 23 of 23, baseline 11 of 23. The five template assertions always fail for the baseline, because it does not know the template. Without them, the skill scored 18 of 18 and the baseline 11 of 18.

Observations that no assertion checks:

- **b3 with skill.** The window end is inconsistent: "2026-12-19 11:00 Kyiv" in one place and "the weekend close, 00:00 Kyiv" in another. The verdict does not depend on it.
- **b2 and b3 with skill.** Both print conditional pending plans with net R:R but no score, which the template allows.
- **Baseline.** It found the USD coverage gap in b3 on its own, but still gave a number.
