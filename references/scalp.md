# Scalp

Read this only when Alex says scalp. Everything in `SKILL.md` still applies; this file changes the
timeframes, the price evidence and the event window.

- **Timeframes.** Signal M1 to M15. Controlling timeframe H1, context M15 (a proposal, not
  calibrated): the trend cap in `references/scoring.md` uses H1 for a scalp, in place of H4 or D1.
  If Alex names a higher signal timeframe for a scalp, ask which he means rather than mixing the
  two. Structure, levels and R:R as in `SKILL.md`, section 5, with a structural stop; no fixed pip
  stop.
- **Price evidence.** A verified execution quote: a `bid` and `ask` pair with the time it was
  quoted, from one source, at the decision, with the spread computed from that pair. That means
  a verified MT5 tick at the decision (the first source, `references/research.md`, "Quote and
  bar source"), or a quote Alex supplies from his broker (text or a screenshot with the time). A
  TradingView `bid`/`ask` does not qualify until it is verified which field `update_time`
  timestamps (README, Open items), and there is no bar-reference path for scalp, so a scalp that
  moves to TradingView is UNRATED, with the failed MT5 step named.
  - No verified execution quote or spread: **UNRATED**, no score, the gap named, and say what
    would make it rateable (Alex's broker bid/ask with the time).
  - A measured spread that makes an otherwise rateable scalp unsuitable now: **WAIT**, with the
    spread and what it would need to be.
- **Costs.** The spread is a large part of a scalp's reward. R:R to take 1 is net of the measured
  spread, and labelled `gross of <the other costs>` when any applicable cost (financing over the
  rollover, commission) sits outside the figure.
- **Session.** Name the session the trade sits in (Asian, London, New York) and whether it crosses
  the daily rollover, where spreads widen.
- **Events.** The event rule in `references/scoring.md` applies, with the exposure window measured
  in minutes of this scalp's life. After a release: a fresh rating only once the spread and the
  trigger have been checked again.
