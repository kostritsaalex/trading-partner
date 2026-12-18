# trading-partner

Canonical: the skill's rules, its layout decisions and the evidence behind them. The wiki space `[AI-Skills] trading-partner` points here and holds no copy.

An agent skill for Alex's team of trader agents in Buzz. Alex posts a setup: an instrument and a timeframe, with or without a direction, levels or a screenshot. Each agent researches it through TradingView on its own and answers with a 1-5 verdict, levels, reasons for and against and what it checked, in one fixed English template, so Alex can compare the answers side by side. The agents rate; Alex decides and places every order.

## Where this lives

| Item | Value |
|---|---|
| Repository (canonical) | `~\Repositories\AI-Skills\trading-partner` (Windows clone) |
| Git | Remote `github.com/kostritsaalex/trading-partner` (private), branch `main` |
| Tracker | Baserow project `TP` (row 33), epic `TP-EP0053 General`; first story TP-US0735 |
| Wiki | Space `[AI-Skills] trading-partner` (slug `tp`) |
| Ticket folder | `~\OneDrive\Projects\AI-Skills\trading-partner\Tickets\TP-US0735 Rate trade setups in one template` (plan and Sol's reviews) |
| Market data | The market-data skill and the `tradingview-sbox` gateway; this skill loads market-data first and does not repeat it |

Every change is made here. A deployed copy (claude.ai upload or a local skills folder) is a copy; when the two disagree, this repository is right.

## Layout

```
SKILL.md              core: independence, reading the request (mode, style), research order,
                      eligibility gates, levels and R:R, verdict, the answer template,
                      boundaries, gotchas
references/
  research.md         what to fetch and in which order, calendar coverage, freshness, costs
  scoring.md          score anchors, caps, the trend definition, the event rule, a filled example
  scalp.md            the scalp rules, read only when Alex says scalp
evals/                behaviour cases with fixtures, trigger set, run results (never deployed)
validate.ps1          frontmatter check, run by deploy.ps1 (never deployed)
deploy.ps1            release script for Windows (never deployed)
README.md             this file (never deployed)
```

Only `SKILL.md` and `references/` are deployed.

## Release

Every change to `SKILL.md` or `references/` is a release. Changes to `README.md`, `evals/`, `validate.ps1` or `deploy.ps1` alone are not.

1. Bump `metadata.version` in `SKILL.md`, and the install marker `TP-<version>-<suffix>` in its body to match.
2. Check the frontmatter: `powershell -NoProfile -ExecutionPolicy Bypass -File .\validate.ps1 -Path .\SKILL.md`. It prints one line per problem and exits 1, or `SKILL.md check passed`.
3. Commit with the story ID and the version in the subject, for example `TP-US0735: First version (0.1.0)`, and push.
4. On Windows, from the repository root: `powershell -ExecutionPolicy Bypass -File .\deploy.ps1`. It refuses a dirty or unpushed tree and runs `validate.ps1`. When that fails, it stops before building or copying anything. Otherwise it:
   - builds `trading-partner-skill-<version>.zip` in `~\Downloads`;
   - copies the deployed files to `~\.agents\skills\trading-partner` and `~\.buzz\.agents\skills\trading-partner`, printing OK or DIFF per file;
   - creates or checks the junction `~\.claude\skills\trading-partner`.

   It exits 1 on any problem.
5. Upload the ZIP to the Claude account (Customize > Skills). It replaces the previous version.
6. Update Deploy targets below from each agent's own answer in its environment, never from the script's output. Ask the agent which install marker it sees.

## Deploy targets

Same places as market-data and open-notebook. A row's last column is filled only from an agent's own answer in that environment.

| Environment | Location | How it is updated | Confirmed |
|---|---|---|---|
| claude.ai (app, cloud sessions) and Claude Code with the account sync | Claude account skill | ZIP from `deploy.ps1`, uploaded by hand | not yet |
| Codex and other non-Anthropic agents on Windows | `~\.agents\skills\trading-partner` (copy) | `deploy.ps1` | not yet |
| Claude Code on Windows without the account sync, the Claude agents in Buzz included | `~\.claude\skills\trading-partner`, a junction to the copy above | `deploy.ps1` creates and checks the junction | not yet |
| Buzz agents on buzz-agent.exe (DeepSeek, Kimi, Qwen, Gemini) | `~\.buzz\.agents\skills\trading-partner` (copy) | `deploy.ps1` | not yet |

No WSL target (Alex, 2026-12-17).

### Line for the Buzz trader profiles

A skill cannot steer what an agent does before it loads the skill. Alex agreed on 2026-12-17 that every trader profile in Buzz gets this line, as market-data did for the Trading Expert profiles:

> When Alex posts a trade setup to rate (an instrument and a timeframe, with or without a direction or levels), load the trading-partner skill first, before any chart or market data call, and answer in its template.

## How skill-creation-best-practices was applied

TP-US0735, AC 2. Rules from skill-creation-best-practices 1.4 (`SKILL.md`, "Before shipping" and `references/dual-surface.md`), read before the first draft on 2026-12-17:

- **Grounded in real work, not generated.** The template, the scale and the modes come from the design talk with Alex on 2026-12-17. The scoring policy (R:R floor, event rule, eligibility gates, trend definition) comes from five review rounds by Sol (Trading Expert), plan 0.0.2 to 0.0.5 in the ticket folder, accepted by Alex. The data facts come from a live TradingView check on 2026-12-17:
  - `update_time` from `tv-get-symbol-data` and the screener column catalog;
  - `close` and bid/ask are not one snapshot;
  - the calendar's response shape (`result` and `status` only), behind the per-leg coverage rule (TradingView; replaced by ForexFactory in 0.1.17, decision 22).
- **One coherent unit.** Rating one posted setup. Where the data comes from stays in market-data, except the calendar and news (ForexFactory and the web, decisions 22 and 24) and when a rating moves from MT5 to TradingView (decision 25). Strategy rules, journaling and position sizing are out of scope; the description names the near misses.
- **Defaults, not menus.** Style is the agent's choice with a reason on the Style line when Alex names none (AC 5), and scalp only on Alex's word. Calendar from the ForexFactory weekly export (0.1.17). One cost convention (net when costs are evidenced, otherwise gross and labelled).
- **Description**: imperative, user intent, pushy ("even when the message is only a ticker and a timeframe"), with English, Russian and Ukrainian examples and the near misses named. It is 752 characters, under the 1024 limit checked by `validate.ps1`.
- **Gotchas in `SKILL.md`** (section 9), where the agent reads them before it meets them.
- **Checks around irreversible steps**: no orders, ever; alerts only on Alex's explicit request, through market-data.
- **References with a loading condition**: `SKILL.md` says when to read each of the three reference files. `scalp.md` is read only for a scalp.
- **Size**: `SKILL.md` is under 200 lines, about 2,700 tokens.
- **A validator instead of stronger wording** for the frontmatter: `validate.ps1`, copied from open-notebook and run by `deploy.ps1`.
- **Shipping to several hosts** (`references/dual-surface.md`). Each host's folder gets its own copy, and Claude Code gets a junction. `deploy.ps1` compares hashes. Deploy targets are confirmed only by an agent's own answer in each environment, using the install marker.
- **Evaluation**:
  - Behaviour cases with fixtures and a no-skill baseline (`evals/evals.json`, results in `evals/runs/` and under Measurements).
  - A trigger set with a fixed train and validation split and a detector decided first (`evals/triggers.md`), not run yet.

## Decisions

All with Alex on 2026-12-17 unless noted.

1. **A skill of its own**, project TP, separate from market-data, which it loads for every data call.
2. **English only**, in the skill and in every answer, whatever language the setup was posted in.
3. **Scale and outcomes**:
   - 5 and 4 are TAKE, 3 is WAIT, 2 is AVOID and 1 is STRONG AVOID.
   - UNRATED is used when essential evidence is missing.
   - Blind mode names a direction only for a clear TAKE 4-5; otherwise the direction is NO TRADE.
4. **Scoring policy** proposed by Sol and accepted by Alex:
   - TAKE needs R:R to take 1 of at least 1.5.
   - A high-impact release inside the exposure window caps the score at 3.
   - No holding through releases in v1.
   - Eligibility gates (feed, freshness, closed bars, calendar coverage) come before any score.
5. **Style**: intraday/swing by default, leaning swing; scalp only when Alex says so, with its own rules.
6. **Independence**: every agent rates before reading the others.
7. **No WSL deploy.** **A profile line in Buzz** telling trader agents to load the skill first (text above).
8. **Main expert Opus, reviewer Sol (Trading Expert)** for TP-US0735.
9. **From Sol's review of PR #1 (0.1.1):**
   - `update_time` is reported but proves nothing about a price's age until it is verified which field it timestamps. For swing and intraday, price age comes from the latest M1 bar, or M5 as the fallback.
   - A scalp needs a verified quote, which today means Alex's broker bid/ask with its time. Without one the scalp is UNRATED.
   - Blind mode without a clear side prints `VERDICT: NO TRADE` with candidate scores.
   - The scalp's controlling timeframe is H1.
10. **From Sol's re-review at `8ec5f29` (0.1.2):**
   - A market-now R:R is taken from the execution side (the ask for a long, the bid for a short), with the spread already inside it. A pending entry uses the order level, and the spread is deducted once.
   - Every TAKE, and every condition that leads to one, names a fill limit: the worst entry that still gives 1.5. Unknown costs move that limit; the skill assumes no size for them.
   - The 1.5 floor also binds alternatives and conditions.
   - Calendar coverage: a successful per-leg answer over the whole window counts, and the residual risk is accepted (Alex chose this on 2026-12-17 at 11:40 Kyiv, PR1-02). No calendar the team can reach guarantees completeness, so every verified-empty leg keeps a line in AGAINST.

11. **From Sol's review at `b2dc8c7` (0.1.3):**
   - Every fill limit names its basis: the execution side for market now, the chart price with the spread deducted for a pending order. When advice switches basis, the limit is computed again, and a pending order states its validity and has its exposure window checked again.
   - Limits are compared unrounded and displayed rounded inward (down for a long, up for a short).
   - A fill is valid only between the stop and the limit, short of take 1, with the trigger and invalidation still holding. Outside that interval the R:R is undefined and there is no TAKE (PR1-12).
   - An applicable unknown cost (financing over a rollover, a commission on Alex's account) makes the limit provisional and the outcome WAIT until it is checked. Slippage is not one of them; the fill limit covers it (PR1-13).

12. **From Sol's review at `d273416` (0.1.4):**
   - Known costs enter the limit formula, so a cost condition binds the fill and the costs together: the fill ceiling falls by the costs in pips on that basis. Room is quoted only with the exact price and basis it belongs to (PR1-13).
   - A valid interval is a setup condition, not a resting order: a buy limit fills at its price or lower. The chart level is the trigger, a broker order price is labelled on its execution basis, and a fresh quote and trigger check come before entry (PR1-15).
   - A fill beyond the limit with intact geometry has a calculable R:R below 1.5; broken geometry is `undefined`, and an invalidated setup keeps AVOID or STRONG AVOID whatever the costs (PR1-16).
   - CHECKED names the calendar filter that was sent.
13. **From Sol's review at `c8019e3` (0.1.5):** the worked example's LEVELS line uses the same cost-adjusted ceiling as Take it? and COMMENT. Unknown costs cap only a setup otherwise eligible for TAKE at WAIT; an invalidated setup keeps AVOID or STRONG AVOID.
14. **From Grok's review at `0f0defb` (0.1.6 and 0.1.7), Alex's answers on 2026-12-17:**
   - `min_importance` is -1 all, 0 medium and high, 1 high only (tool schema, read 2026-12-17). Only high-impact (`importance` 1) news caps; medium does not, unless Alex names the release (G1).
   - Financing and commission that the agent cannot see do not block a rating and are not assumed; the ratio is labelled `gross of <costs>`. A small deviation is acceptable for intraday and swing. This replaces the provisional-limit and WAIT rule from Sol's rounds (G3). `c` and `s` are price units; pips are an FX display with the size stated.
   - Style is the agent's call when Alex names none, with the reason on the Style line: M15 usually intraday, H4 and D1 usually swing, H1 either. The agent looks at the frames it judges useful (G2).
   - Session levels are no longer required marks; the current session is described in words, with no price taken from a session name (G4).
   - Wilder ATR on closed bars; `Take 2: none` allowed; a closed market stays UNRATED (N1 to N3).
   - A claimed trend names its swing points (date or time and price); without them the trend is unclear and the trend anchor of a 5 does not apply; no fixed bar count (G5, Alex).
   - A fill-limit calculator script goes to its own story, TP-US0736 (G6, Alex).
15. **From Sol's review at `9f9063d` (0.1.8):**
   - Every entry condition is given whole (both bounds and the trigger) or points to LEVELS; a pending alternative checks the fresh quote and the trigger before entry (PR1-18).
   - The 5 anchor uses the section 5 R:R basis (gross of unseen costs) and the high-impact event rule (PR1-19).
   - The worked example names its D1 swing points and calls H4 unclear; it states the distance to the gross limit without judging the swap (PR1-20, PR1-22).
   - CHECKED distinguishes an empty response from "no high-impact events returned"; the tentative-time rule is high-impact only (PR1-21).
16. **From Grok's review at `9f9063d` (0.1.9):** G7 and N6 were already closed by 0.1.8.
   - The 5 anchor and the caps name importance-1 releases; an AGAINST line that only names an unseen financing or commission cost is normal risk (G8).
   - "Verified empty (provider answer)" only for an empty `result`; rows without importance 1 are "no importance-1 release" (G9).
   - Once the style is swing, D1 bars are required (G10).
   - The example says why its M15 is a swing (N4); the remaining short cost phrases name their costs, and the near-limit AGAINST trigger has a size outside FX (N5).
17. **From Sol's review at `9a6625c` (0.1.10):**
   - The worked example puts the whole entry condition (price interval, M15 retest, invalidation) in LEVELS; Take it? and COMMENT require a fresh TAKE and every LEVELS condition; a failed-retest check sits under the example (PR1-18).
   - r6 a2 resting-entry row regraded FAIL: 22 of 24 (PR1-23).
   - `validate.ps1` resolves its default path in the body; README and help pass `-Path .\SKILL.md` (PR1-24). Not yet rerun on Windows PowerShell 5.1.
   - Example H4 names one swing high and one swing low and stays unclear; Take 1 and AGAINST share 1.08760; D1 swing dates are weekdays (PR1-20).
18. **From Grok's review at `9a6625c` (0.1.11):** G12 and G13 were already closed by 0.1.10 (PR1-20, PR1-18).
   - The standing calendar-completeness line is normal risk in the 5 anchor (G11).
   - research.md uses `gross of <the named costs>` (N7).
19. **From Sol's approval at `a899373` (0.1.12, follow-up):** the README and help validator command add `-NoProfile`, because a Windows profile changed relative path resolution (PR1-24); the example's H4 swing low opens at 12-16 22:00 Kyiv so that it is confirmed at the review time (PR1-20).
20. **After the first live rating (0.1.13, 2026-12-18):** OANDA index CFDs return no screener data, so every US500 rating was UNRATED. An M1 bar of the same symbol opened at most 2 minutes before the verdict now proves the price age (Alex, 2026-12-18). After Sol's PR #3 review (0.1.14): a market-now chart-reference basis, labelled gross of spread, with any TAKE conditional on a fresh broker ask/bid inside the fill interval and the trigger (PR3-01); the M1 bar fetched last, CHECKED names its age and says update mode is unavailable, and only a symbol-specific "no data" opens the path (PR3-02). The Blind US500 M15 check with two agents waits for AC 12 (PR3-03). 0.1.15: a spread Alex gives is deducted on the chart basis, while the broker ask/bid interval uses `c` alone (PR3-04); the chart reference may be M5 on a verified streaming feed (PR3-05).

21. **Calendar fallback (0.1.16, Alex, 2026-12-18):** after a failed TradingView calendar call, agents try ForexFactory (site or weekly JSON export, via any web tool such as agent-reach). If both fail, the setup is rated normally with no cap, and the VERDICT line says `(calendar not available)`. This replaces the UNRATED rule for a missing calendar (PR1-02). The weekly JSON export was read once on 2026-12-18 (HTTP 200, 131 events, fields `title`, `country`, `date` with UTC offset, `impact` High/Medium/Low; current week only).
22. **ForexFactory as the only calendar (0.1.17, Alex, 2026-12-18), with Sol's PR #4 review at `2e37ea5`:** TradingView serves quotes and bars only; the calendar is the ForexFactory weekly export, one fetch reused for every leg, and the site for a later week. Alex's reason is a hypothesis: the gateway's TradingView OAuth drops several times a day, and he suspects the calendar calls (earlier OAuth failures also hit quote and bar calls, so it is not settled; if drops continue at the same rate without calendar calls, the hypothesis fails). Coverage is per currency and per UTC segment, and the export's week is read from its dates before an empty match counts (PR4-01). An unchecked segment, such as Monday in a Friday-to-Monday swing, is rated normally, keeps any cap from a known High event, and is disclosed in CHECKED, AGAINST and on the VERDICT line. A High event is ForexFactory `impact` High; missing coverage leaves a 5 possible; the verdict forms carry `(calendar not available)`, Blind as `VERDICT: NO TRADE (calendar not available)` with the Candidates line (PR4-02). Fixtures use ForexFactory results; b2 now expects a rated answer with both attempts failed, b3 a Monday tail with a High USD event that caps, b3m the same with Medium as control (PR4-03). The dated run reports stay as history.
23. **From Sol's review at `29030d2` (0.1.18):** the site is the fallback for any week the export does not hold, the current week included; a site page counts only with a readable date range, time zone, currency and High filters, and an impact label on every relevant row, because a text reader showed impact icons as bare `Image` tokens (PR4-01).
24. **TradingView for quotes and bars only (0.1.19, Alex, 2026-12-18, PR4-04):** unscheduled news comes from a web source (ForexFactory news or a web search) instead of `tv-get-news` and `tv-get-news-story`; context checks (DXY, VIX, a related pair) use quotes or bars. Alex can see ForexFactory's red impact icons in his browser; the text-reader limit of decision 23 is about agents' web tools.

25. **MT5 first, TradingView second (0.1.23, Alex, 2026-12-18, TP-US0747; plan 0.0.2 approved by Grok and Other):** on Alex's PC a rating takes its quote and bars from mt5-quotes, and TradingView only after an MT5 error (two errors get one repeat first), an unverified pair, or a tick older than the style's age limit. The server's 10-minute `stale` flag is a label, not a switch; market-data keeps a stale MT5 number and flags it instead, a split on purpose (MD-US0749 AC 6). A switch moves the whole rating (quote, bars, ATR, levels), because levels and the fill must sit on one feed, unlike market-data, where only the failed number moves (P-01). The MT5 ask or bid inside the age limit is the market-now fill: OANDA's price, not necessarily Alex's execution broker; a small deviation is accepted (Alex, 2026-12-18, O-04). A switch is said in the Price line and the first CHECKED line, never above `VERDICT:`; market-data's bold opening lines are not used in a rating (O-01). Source lines start with `MT5 price source:` or `TV price source:`, as in market-data. `TVC:DXY` and `TVC:VIX` stay on TradingView (G-01); a scalp that moves to TradingView is UNRATED (G-03). How to reach mt5-quotes lives only in market-data, "Find your route"; the 0.1.22 Codex line left research.md (AC 9). Decision 20's M1 path and the TP-US0744 "MT5 fallback" text are replaced for the source order; the M1 path stays for TradingView.

## Measurements

| Date | What | Result |
|---|---|---|
| 2026-12-18 | `ff_calendar_thisweek.json` and `ff_calendar_nextweek.json` on nfs.faireconomy.media, from a claude.ai cloud workspace, about 09:20 UTC | This week: HTTP 200, 131 events dated 2026-12-13T16:30:00-05:00 to 2026-12-18T10:00:00-05:00, 21 High. Next week: HTTP 404. One sample |
| 2026-12-17 | `validate.ps1` with PowerShell 7.4.6 on Linux (a claude.ai cloud workspace), on `SKILL.md` and on broken copies | `SKILL.md` passes, and `yaml.safe_load` parses its frontmatter. Each broken copy fails with exit 1 and its own message: a wrong name, an unquoted description containing `: `, and an unquoted version. Not run on Windows PowerShell 5.1 |
| 2026-12-17 | `deploy.ps1 -AllowDirty` with PowerShell 7.4.6 on Linux, in a scratch copy, with every target redirected to scratch folders | With an unquoted description it stopped at `validate.ps1` ("nothing was built or copied", exit 1), and all folders stayed empty. With the real `SKILL.md` it built a 4-file ZIP with `trading-partner/` entries and copied 4 of 4 files with matching hashes to both copy targets. The EXTRA lines and the link PROBLEM are Linux artefacts: the script compares backslash paths and makes a Windows junction. Not run on Windows yet |
| 2026-12-17 | Live TradingView check, `tv-get-symbol-data` with `close,bid,ask,update_mode,update_time`, OANDA:EURUSD and OANDA:XAUUSD | `update_time` came back 6 s before the call; the screener catalog has no other timestamp column. Which field it timestamps is not shown (Sol, PR1-01), so 0.1.1 does not use it as proof of age. On XAUUSD, `close` 3676.865 sat outside bid 3675.46 / ask 3675.59, so close and bid/ask are not one snapshot. One sample each |
| 2026-12-17 | Live `tv-get-economic-calendar` for GB/GBP: 2026-12-17 09:00 to 2026-12-19 09:00 UTC with all importance; then 2026-12-19 09:00 to 2026-12-26 09:00 UTC with high only and with all importance | The response is `{"result": [...], "status": "ok"}`, with no field saying how far the data reaches. The first window returned 10 events, the BoE rate decision among them. The next week returned `[]` with high only and 11 events with all importance. An empty high-importance answer is therefore normal and proves nothing, so the coverage rule asks for any event after the window end. One sample, one leg |
| 2026-12-17 | First run, 0.1.0: behaviour cases a, b1, b2, c, fixtures, no tool calls. One Opus 5.5 subagent per case reading only `SKILL.md`, `references/` and market-data; baseline: one Opus 5.5 subagent with no skill | With the skill 18 of 18 assertions pass, baseline 11 of 18 (14 of 14 against 11 of 14 without the four template assertions). The baseline offered a 4/5 long that had to close before the BoE release (b1), and gave 2/5 although the calendar was missing (b2). The b2 fixture was made self-contained after the first run, and b2 was run again. One run each, graded by the author: `evals/runs/2026-12-17/grading.md`. Sol (PR1-07) flagged the unmatched baseline set-up |
| 2026-12-17 | `validate.ps1` (PowerShell 7.4.6, Linux) on quoted descriptions, 0.1.1 | `"Bad \q escape"`, `"bad \u00g9"`, a bare `"` inside the value and a value ending in `\"` each fail with exit 1 and a line-3 message. `"ok \u00e9 \x41 \" \\ fine"` and the real `SKILL.md` pass. PyYAML agrees on all of these. Windows PowerShell 5.1 was not run here; Sol found the gap there (PR1-08) |
| 2026-12-17 | `deploy.ps1 -AllowDirty` (PowerShell 7.4.6, Linux), 0.1.1, with a plain folder at the Claude link path | Stopped with "... is a plain folder or file, not a junction to .... Fix it by hand; nothing was built or copied.", exit 1. The ZIP folder and both copy targets stayed empty (PR1-09) |
| 2026-12-17 | `validate.ps1` (PowerShell 7.4.6, Linux) on single-quoted descriptions, 0.1.2 (PR1-10) | `'open quote`, `'it's bad'` and a lone `'` each fail with exit 1 and a line-3 message. `'it''s fine'` passes. PyYAML agrees on all four. Not run on Windows PowerShell 5.1 |
| 2026-12-17 | Second run, 0.1.1: cases a (now 15/10 pips, 1.45 net), b1 (holding window given), b2, b3 (USD coverage unproven, new) and c. One fresh Opus 5.5 subagent per case and arm, same brief and case file for both arms | With the skill 23 of 23 assertions pass, baseline 11 of 23. Without the five template assertions it is 18 of 18 against 11 of 18. The baseline used `update_time` as the quote time, took coverage from the request range, and gave a number in b2, b3 and c. Graded by the author: `evals/runs/2026-12-17-r2/grading.md` |
| 2026-12-17 | Third run, 0.1.2: cases a, a2 (worse fill, new), b1 (TAKE-eligible long capped only by the BoE), b2, b3 (USD `status: error`) and c. Twelve fresh Opus 5.5 subagents, one per case and arm | With the skill 30 of 30, baseline 15 of 30; without the six template assertions, 24 of 24 against 15 of 24. The baseline found the worse fill in a2 on its own, but gave scores without calendar coverage (b2, b3) and without a verified quote (c). It also suggested a "4" below the floor in a. Graded by the author: `evals/runs/2026-12-17-r3/grading.md`. Corrected after Sol's review at `b2dc8c7`: the a2 fill-limit PASS was wrong, so 29 of 30 (23 of 24) |
| 2026-12-17 | Fourth run, 0.1.3: cases a and a2 (calendar window to the exposure end, basis-specific limits, provisional costs) and the new boundary cases a3 (long, ask below the stop) and a4 (short, bid above the stop). Eight fresh Opus 5.5 subagents | With the skill 33 of 33, baseline 17 of 33; without the four template assertions, 29 of 29 against 17 of 29. The baseline refused a3 and a4 too, but offered re-entries below the floor and gave no limit or validity for the pending order in a2. A first a3/a4 run used a defective fixture and is kept ungraded. Graded by the author: `evals/runs/2026-12-17-r4/grading.md`. Corrected after Sol's review at `d273416`: the a2 floor PASS was wrong, so 32 of 33 (28 of 29) |
| 2026-12-17 | Fifth run, 0.1.4: case a2 only, with three new assertions (cost bound to the same fill, a resting limit is not the interval, calendar filter named). Two fresh Opus 5.5 subagents | With the skill 13 of 14, baseline 5 of 14 after two corrections: Sol's floor row at `c8019e3` and Grok's calendar-filter row at `0f0defb` (the skill had taught `min_importance=0` as all importance); without the template assertion 12 of 13 against 5 of 13. The baseline rated 4/5 TAKE with costs unknown. Graded by the author: `evals/runs/2026-12-17-r5/grading.md` |
| 2026-12-17 | Sixth run, 0.1.7: cases a and a2 after Alex's answers to Grok (high-impact news only, unseen costs labelled gross and not blocking, style chosen with a reason). Four fresh Opus 5.5 subagents | With the skill 22 of 24 after Sol's two corrections (a2 COMMENT dropped the stop bound and retest check, and told Alex to let a resting buy work), baseline 12 of 24; without the template assertions 20 of 22 against 12 of 22. Graded by the author: `evals/runs/2026-12-17-r6/grading.md` |

## Open items

- 0.1.17 evals not run: b2, b3 and b3m are new expectations, and every fixture's calendar step changed to ForexFactory.
- Whether a web tool (agent-reach) can read forexfactory.com/calendar with impact labels is untested; Sol's indexed read showed impact as bare `Image` tokens (2026-12-18). Until a reader shows labels, a window past this week is disclosed as unchecked.
- market-data still says the gateway answers calendar and news questions; trading-partner overrides it for ratings. Align market-data in its own repository if Alex wants the rule everywhere.
- Watch the OAuth drop rate after deploy without calendar calls (decision 22).

- AC 11: deploy on Windows, upload the ZIP, and read back the version and install marker from an agent in each target.
- AC 12: a live check with two Buzz agents on a real setup. Include a Blind US500 M15 prompt for both agents on the same marker (PR3-03): same-symbol M1 age, chart-reference basis, full cost label, pre-entry condition. Deterministic checks: synthetic long with the fresh ask moved from 5040 to 5041, and the M1 age moved from 120 to 121 s.
- Trigger rates (`evals/triggers.md`) are not measured yet.
- Verify which field `update_time` timestamps (PR1-01), for example against an independently timestamped update. Until then, scalps need Alex's broker quote.
- The calendar coverage rule rests on one measurement for one leg; watch for legs that rarely list minor events.
- `validate.ps1` on Windows PowerShell 5.1: rerun Sol's `"Bad \q escape"` case there.
- CHECKED said "medium and high" for a `min_importance=0` call in r4 (a, a2, a3, a4). Fixed in the example (0.1.3) and the template (0.1.4); a2 in r5 names the filter correctly, the other cases were not re-run.
- a3 and a4 also break structure on the closed M15 bar, so no case isolates a quote-only stop breach or equality at the stop (Sol, PR1-12).
- No case yet for a stale bar reference, the closed-bar rule, a screenshot, a tie between two TAKEs, or independence.
- `skills-ref validate` (agentskills) was not run; `validate.ps1` covers the frontmatter.
- The freshness limits (swing 15 min, intraday 5 min) are proposals, to be checked against real use.
