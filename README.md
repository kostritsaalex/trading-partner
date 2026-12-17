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
2. Check the frontmatter: `powershell -ExecutionPolicy Bypass -File .\validate.ps1`. It prints one line per problem and exits 1, or `SKILL.md check passed`.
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
  - `close` and bid/ask are not one snapshot.
- **One coherent unit.** Rating one posted setup. Where the data comes from stays in market-data. Strategy rules, journaling and position sizing are out of scope; the description names the near misses.
- **Defaults, not menus.** Style defaults to swing-leaning intraday/swing, and scalp only on Alex's word. Calendar with `min_importance=0`. One cost convention (net when costs are evidenced, otherwise gross and labelled).
- **Description**: imperative, user intent, pushy ("even when the message is only a ticker and a timeframe"), with English, Russian and Ukrainian examples and the near misses named. It is 752 characters, under the 1024 limit checked by `validate.ps1`.
- **Gotchas in `SKILL.md`** (section 9), where the agent reads them before it meets them.
- **Checks around irreversible steps**: no orders, ever; alerts only on Alex's explicit request, through market-data.
- **References with a loading condition**: `SKILL.md` says when to read each of the three reference files. `scalp.md` is read only for a scalp.
- **Size**: `SKILL.md` is 168 lines, about 2,300 tokens.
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

## Measurements

| Date | What | Result |
|---|---|---|
| 2026-12-17 | `validate.ps1` with PowerShell 7.4.6 on Linux (a claude.ai cloud workspace), on `SKILL.md` and on broken copies | `SKILL.md` passes, and `yaml.safe_load` parses its frontmatter. Each broken copy fails with exit 1 and its own message: a wrong name, an unquoted description containing `: `, and an unquoted version. Not run on Windows PowerShell 5.1 |
| 2026-12-17 | `deploy.ps1 -AllowDirty` with PowerShell 7.4.6 on Linux, in a scratch copy, with every target redirected to scratch folders | With an unquoted description it stopped at `validate.ps1` ("nothing was built or copied", exit 1), and all folders stayed empty. With the real `SKILL.md` it built a 4-file ZIP with `trading-partner/` entries and copied 4 of 4 files with matching hashes to both copy targets. The EXTRA lines and the link PROBLEM are Linux artefacts: the script compares backslash paths and makes a Windows junction. Not run on Windows yet |
| 2026-12-17 | Live TradingView check, `tv-get-symbol-data` with `close,bid,ask,update_mode,update_time`, OANDA:EURUSD and OANDA:XAUUSD | `update_time` came back 6 s before the call, so it reads as the quote time; the screener catalog has no other timestamp column. On XAUUSD, `close` 3676.865 sat outside bid 3675.46 / ask 3675.59, so close and bid/ask are not one snapshot. One sample each: a hypothesis, recorded as a gotcha |
| 2026-12-17 | Behaviour cases a, b1, b2, c (`evals/evals.json`), fixtures, no tool calls. One Opus 5.5 subagent per case reading only `SKILL.md`, `references/` and market-data; baseline: one Opus 5.5 subagent with no skill | With the skill 18 of 18 assertions pass, baseline 11 of 18 (14 of 14 against 11 of 14 without the four template assertions). The baseline offered a 4/5 long that had to close before the BoE release (b1), and gave 2/5 although the calendar was missing (b2). The b2 fixture was made self-contained after the first run, and b2 was run again. One run each, graded by the author: `evals/runs/2026-12-17/grading.md` |

## Open items

- AC 11: deploy on Windows, upload the ZIP, and read back the version and install marker from an agent in each target.
- AC 12: a live check with two Buzz agents on a real setup.
- Trigger rates (`evals/triggers.md`) are not measured yet.
- No case yet for freshness failures, the closed-bar rule, a screenshot, or independence.
- `skills-ref validate` (agentskills) was not run; `validate.ps1` covers the frontmatter.
- The freshness limits (swing 15 min, intraday 5 min) are proposals, to be checked against real use.
