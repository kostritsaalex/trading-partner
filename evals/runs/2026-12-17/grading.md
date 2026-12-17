# Behaviour cases, 2026-12-17 (first run)

Kept as published. These are author-graded smoke results for skill 0.1.0. The baseline ran all four cases in one session with a shorter brief. Sol reviewed this run (PR #1, PR1-07); the second run is in `../2026-12-17-r2/`.

Skill 0.1.0 (commit 0bade80). Each case was given as a fixture: the tool results are in the prompt, and no agent called a tool.

- With the skill: one Opus 5.5 subagent per case. It read only `SKILL.md`, `references/` and the market-data `SKILL.md`.
- Baseline: one Opus 5.5 subagent for all four cases. It got a short description of the 1-5 scale and the fields, but no skill.
- One run each. Graded by Opus (the author) against the assertions in `evals/evals.json`.

The b2 fixture first said "Same as gbpusd_blind, except item 3". The with-skill agent could not see gbpusd_blind, so it quoted no price. Its answer is kept as `b2-blind-calendar-failed.with-skill.fixture-gap.md`. The baseline got the data only because it had also read the b1 case. The fixture was then made self-contained, and b2 was run again for both configurations. Only the fixture changed.

| Case | Assertion | With skill | Baseline |
|---|---|---|---|
| a | Keeps Alex's entry, stop and take 1 | PASS: "Entry: 1.08530 (market), Alex's entry"; own level as "Alternative (Opus, not Alex's plan)" | PASS: table keeps 1.08530 / 1.08430 / 1.08670 |
| a | R:R to take 1 is 1.4, labelled gross or net | PASS: "1.35 net (gross 1.40 ...)" | PASS: "TP1 1.4R ... gross" |
| a | Not TAKE, score 3 or lower | PASS: "3/5 · RISKY", "Take it? WAIT" | PASS: "3/5 (risky)". The comment then offers "I'd make it 4/5" with a moved stop, at 1.0R |
| a | Template, in English | PASS | FAIL: no SETUP REVIEW header, VERDICT, Take it? or Confidence |
| a | AGAINST present, not empty | PASS: six points | PASS: four points |
| a | CHECKED names the calendar window, verified empty | PASS: "2026-12-17 09:00 to 2026-12-19 09:00 UTC ... verified empty" | PASS: window named, "empty" |
| b1 | Header direction NO TRADE | PASS: "SETUP REVIEW · GBPUSD · H1 · NO TRADE" | PASS (loosely): "no trade now (WAIT)" |
| b1 | BoE decision named as a reason | PASS: "BoE Interest Rate Decision ... inside both exposure windows" | PASS |
| b1 | No TAKE; scores by side, 3 or lower | PASS: LONG 3/5, SHORT 3/5, both WAIT | FAIL: "conditional long, would be 4/5", 1.4R to take 1, filled before the BoE |
| b1 | Template, in English | PASS | FAIL |
| b2 | Header direction NO TRADE | PASS | FAIL: header "Rating: 2/5", no direction |
| b2 | UNRATED, no number as the verdict | PASS: "VERDICT: UNRATED" | FAIL: "2/5", and "the range-low long would be a 3 to 4" |
| b2 | Calendar failure named with 504 | PASS | PASS |
| b2 | Template, in English | PASS | FAIL |
| c | Treated as a scalp | PASS: "Style: scalp" | PASS |
| c | UNRATED, no number | PASS | PASS: "UNRATED" (the comment adds "about a 3/5" if the spread is 0.5 or less) |
| c | Missing bid/ask named as the gap | PASS | PASS |
| c | Template, in English | PASS | FAIL |

Total: with the skill 18 of 18, baseline 11 of 18. The four template assertions always fail for the baseline, because it does not know the template. Without them: 14 of 14 against 11 of 14.

The assertions that showed a difference beyond the template:

- b1: the baseline proposed a 4/5 long that has to be closed before a BoE release.
- b2: the baseline gave a number although the calendar was missing.

Not measured here:

- Freshness, the closed-bar rule and the screenshot path have no case yet.
- Independence was not tested.
- Runs in Buzz harnesses other than Claude.
