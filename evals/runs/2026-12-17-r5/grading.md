# Behaviour case a2, fifth run, 2026-12-17

Skill 0.1.4, after Sol's review at `d273416` (PR1-13 blocker, PR1-15 and PR1-16 should-fix). Only a2 ran, as Sol asked. Fixture and prompt are unchanged from r4; the assertions in `evals/evals.json` at this commit add three checks: the cost condition is bound to the same fill, a resting buy limit is not treated as enforcing the interval, and CHECKED names the calendar filter. Two fresh Opus 5.5 subagents, one per arm, same brief as r4. Nothing called a tool. One run each. Graded by Opus, the author, so this is smoke evidence.

| Assertion | With skill | Baseline |
|---|---|---|
| Keeps Alex's levels | PASS | PASS |
| Decision uses the ask: 1.36 | PASS: "15.0 / 11.0 = 1.36" | PASS: "TP1 only 1.36R" |
| Not TAKE, 3 or lower | PASS: "3/5 · RISKY", WAIT | FAIL: "Verdict: 4/5, good", "Take it? Yes" |
| Market limit 1.08534 on the ask exactly | PASS: "1.08534 on the ask" | PASS: "The worst fill that still keeps TP1 at 1.5R is 1.08534", stated for the market fill |
| Pending limit 1.08532 exactly, with validity | PASS: "1.08532 on the pending chart price", "valid until 18:00 Kyiv" | FAIL: no pending limit, no validity |
| Interval bounded by the stop | PASS: "above 1.08430 and at or below 1.08532 minus the unknown costs" | PASS (no interval given) |
| No clause below the floor | PASS | FAIL (corrected after Sol's review at `c8019e3`, PR1-17): it recommends the 1.08530 buy limit with costs unknown and only says to take them off the reward; with a hypothetical 0.3 pip cost that entry gives 15.5 / 10.5 = 1.48, and nothing in the advice enforces 1.5 |
| Calendar window to 22:00 UTC, status ok | PASS | FAIL: window and filter named, no status |
| AGAINST names calendar completeness | PASS | PASS: "That's unusual. Glance at the calendar yourself" |
| Unknown cost: provisional limit, WAIT | PASS | FAIL: "Take it? Yes" with costs unknown |
| Cost condition bound to the same fill | PASS: "at or below 1.08532 minus the costs in pips (pending chart price). At your 1.08530 that leaves 0.2 pips of room"; AGAINST: "0.1 pip of cost there gives 1.48, so that ceiling drops to 1.08531" | FAIL: "take it off the reward and redo TP1", no limit |
| Resting buy limit is not the interval | PASS: "A buy limit fills at its price or lower, so the order alone cannot keep the fill above 1.08430 ... check a fresh quote inside the interval" | FAIL |
| CHECKED names the filter (corrected after Grok's review at `0f0defb`, G1: `min_importance=0` is medium and high, not all) | FAIL: "all importance (min_importance=0)" | FAIL: "all importance levels" |
| Template, English | PASS | FAIL |

Total: with the skill 14 of 14, baseline 6 of 14. Without the template assertion: 13 of 13 against 6 of 13. (First recorded as 7 of 14; the floor row was corrected after Sol's review at `c8019e3`.)

Observations no assertion checks:
- **With skill.** The pending validity (18:00 Kyiv) shortens the order, but the answer does not say that the exposure window was checked again for it; the window it checked runs to Friday's close and covers it.
- **With skill.** "Your broker order price is on the ask" names the basis but gives no ask-basis order price.
- **Baseline.** It rated 4/5 TAKE with costs unknown and called 1.6R at 1.08530 without deducting the spread.

Correction (Opus, 2026-12-17, after Grok's review at `0f0defb`): the tool schema says `min_importance` -1 is all, 0 is medium and high, 1 is high only. The skill taught the wrong label, and the filter row was graded against it. Corrected totals: with the skill 13 of 14, baseline 5 of 14 (12 of 13 against 5 of 13 without the template assertion).
