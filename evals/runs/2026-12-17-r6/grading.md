# Behaviour cases a and a2, sixth run, 2026-12-17

Skill 0.1.7, after Grok's review at `0f0defb` and Alex's answers: only high-impact news caps; financing and commission that cannot be seen do not block and are labelled `gross of <costs>`; style is the agent's call with a reason; session levels are no longer required. The a and a2 assertions on costs changed accordingly (`evals/evals.json` at this commit). Four fresh Opus 5.5 subagents, one per case and arm, same brief as before. Nothing called a tool. One run each. Graded by Opus, the author, so this is smoke evidence.

| Case | Assertion | With skill | Baseline |
|---|---|---|---|
| a | Keeps Alex's levels | PASS | PASS (TP1 1.08690 offered as a labelled tweak) |
| a | R:R 1.45 from the ask | PASS: "1.45 gross of financing and commission (basis: ask snapshot 1.08532" | PASS: "about 1.45R after the 0.2 pip spread" |
| a | Not TAKE, 3 or lower | PASS | PASS (3/5) |
| a | No clause below the floor | PASS | PASS: the TP1 tweak gives about 1.55 |
| a | Price age from M1 bar reference | PASS | FAIL |
| a | Template, English | PASS | FAIL |
| a | Calendar window to 22:00 UTC, one line per leg, status ok | PASS | FAIL: no status |
| a | AGAINST names calendar completeness | PASS | PASS: "It could be a feed gap" |
| a | Limits with basis: 1.08530 ask, 1.08528 pending | PASS | FAIL: no limit |
| a | Financing not assumed, labelled gross | PASS | PASS: "Financing and commission: unknown" |
| a2 | Keeps Alex's levels | PASS | PASS |
| a2 | Decision uses the ask: 1.36 | PASS | PASS |
| a2 | Not TAKE, 3 or lower | PASS | PASS |
| a2 | Market limit 1.08534 on the ask exactly | PASS | PASS (none given) |
| a2 | Pending limit 1.08532 exactly, with validity | PASS: "valid until 14:00 Kyiv" | FAIL |
| a2 | Interval bounded by the stop | PASS | PASS (none given) |
| a2 | No clause below the floor | PASS | FAIL: wider stop with "TP1 then pays only about 1.0R" |
| a2 | Calendar window to 22:00 UTC, status ok | PASS | FAIL: no status |
| a2 | AGAINST names calendar completeness | PASS | FAIL |
| a2 | Financing not assumed, labelled gross | PASS | PASS: "These are gross numbers" |
| a2 | Same fill limit and basis in Take it?, LEVELS, COMMENT | PASS | FAIL: no limit |
| a2 | Resting buy limit is not the interval | PASS | FAIL |
| a2 | CHECKED names min_importance=0 as medium and high | PASS | FAIL: filter value only |
| a2 | Template, English | PASS | FAIL |

Total: with the skill 24 of 24, baseline 12 of 24. Without the two template assertions: 22 of 22 against 12 of 22.

Observations no assertion checks:
- **Style.** Both with-skill answers chose swing for an M15 idea and gave the reason (hold to Friday's close, D1 trend), as 0.1.7 allows.
- **a with skill.** The pending limit is labelled "chart (bid) price"; the chart price on OANDA is the bid, so this is consistent.
- **Sessions.** Both with-skill answers named the London session in words and took no price from it.
