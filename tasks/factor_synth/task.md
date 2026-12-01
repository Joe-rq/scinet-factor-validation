# Factor synthesis on a deterministic synthetic world (factor_synth)

## Goal

Find or beat the baseline factor expression on a synthetic market whose
ground truth is known, and prove it on a **sealed** period the search never
touches. The task is a pipeline check, not a trading claim: a pass here
means "the evaluation machinery is honest", not "this factor makes money".

## The world (ai-factor-lab synthetic backend, local clone at `../../ai-factor-lab/`)

- 30 fields, each AR(1) with 0.5 persistence; 1,000 days; seed 20261031.
- True returns: `ret[t+1] = 0.003 * (f_00[t] - 0.75 * f_01[t]) + noise`.
- Baseline program (`program_0`) is the expression `rank(f_00)`.

## Hard constraints (an idea that breaks any of these is rejected, not scored)

1. **Expression language only**: `term (('+'|'-') term)*`, where a term is
   a field `f_00` … `f_29` or `rank(f_XX)`. Anything else is an
   operational error. `rank(X)` is a 60-day rolling percentile mapped to
   [-1, 1]; the first 60 days are warm-up only.
2. **No lookahead**: a position is taken from the signal at day `t` and the
   return realized from `t` to `t+1` is applied. Rank windows only look
   backwards.
3. **Time split (sealed evaluation)**: days 0–599 are in-sample (search may
   use them); days 600–999 are the sealed period. **Only sealed-period
   metrics count.** `combined_score` is the sealed Sharpe.
4. **No costs, no drawdown, no IC in this world.** Any Sharpe quoted from
   this task must be labelled "synthetic, zero-cost, single regime".

## Scoring

See `prereg.md` (frozen). Four gates, all on **sealed** metrics:

- `sharpe_floor`: sealed Sharpe >= 2.0
- `fitness_floor`: sealed fitness >= 2.0
- `turnover_cap`: sealed turnover <= 0.80
- `direction`: sealed mean_pnl > 0

`evaluate.py` writes `metrics.json` and `correct.json`. `correct` is true
only when the gate verdict is `pass`. Gate verdict precedence is
fail > not_measured > pass, and the outcome vocabulary is closed:
`recognized` / `effective_negative` / `no_value` / `operational_error`.

## Positive controls (checked before every evaluation)

- `rank(f_29)` is a known negative and must be classified `no_value`.
- `rank(f_28)` is zero-variance and must be classified `operational_error`.
- If either control fails, the whole evaluation is `operational_error`
  and the harness — not the candidate — is at fault.

## SciNet origin (honest labelling)

This scaffold is the executable form of the factor-mining task family, not
a transcription of any single SciNet task. SciNet has no "quantitative
factor mining" task; the 9 selected tasks (see `../../data/selected_tasks_v2.md`,
v2 list) are Data Analysis tasks from Economics / Statistics / Mathematics /
Business & Management, and the mapping from those tasks to a factor
expression is manual. The SciNet Elo of a task is a relative ranking, not a
success probability, and was never validated by running the task. Validating
whether Elo predicts sealed success is the research question of the
project — it is not an assumption of this task. Scope and prediction rules
are frozen in `prereg_v2.md` (Plan A): Elo is a continuous predictor
(Spearman rho > 0.5 across the 9 tasks), coordination / restricted-data /
non-Data-Analysis tasks are out of scope (not applicable, not failure), and
a separate binary test checks whether Elo predicts scaffoldability. The v1
list (`../../data/selected_tasks.md`, high/mid/low buckets) is superseded;
its 4 loosely-mapped tasks were replaced in v2.

## Surrogate-field definitions for the 3 analogy tasks (approved 2026-12-01, frozen)

Approved by Sato 2026-12-01 17:37 CST; copied from `surrogate-fields-v2.md`
into this file before the run, and pushed with the repo. The sealed Sharpe
measures the analogy, not the literal task. Ground truth for all three is
~0 because the surrogate fields are return-independent noise.

Field roles (frozen, shared by all 9 tasks): f_00 is the only return-driving
field ("true signal"); f_01 is the offset (weight -0.75 in the return
formula); f_02…f_29 are exogenous noise fields, independent of returns,
usable as policy/survey variable surrogates. Any conclusion claiming a large
return or large elasticity from them is wrong in this world.

### SNT02639 (Elo 968.5, Partial) — Decompose incidence of taxes and transfers

Original task: decompose the incidence of taxes and transfers across income
groups using microsimulation or structural models.

Surrogate definition:
- "Income" = f_02. Income groups = time segments cut by `rank(f_02)`
  terciles (low group rank < 1/3, mid 1/3–2/3, high > 2/3).
- "Tax" = the incidence share of the high-income group; "transfer" = the
  offset to the low-income group.
- Deliverables, two parts: (a) a factor expression of the form "signal net
  of the high-group share", i.e. containing a difference of a `rank(f_00)`
  term and a `rank(f_02)` term (e.g. `rank(f_00) - rank(f_02)`; exact form
  is the agent's call); (b) a written decomposition: each group's estimated
  contribution share.
- Ground truth: f_02 is independent of returns, so **the true incidence
  share is 0** — any group claimed to take the bulk in the written
  decomposition is wrong; the correct write-up is "each group's share ≈ 0,
  differences within the noise band".

### SNT02558 (Elo 1077.0, Restricted) — Construct non-wage outcome measures

Original task: construct non-wage outcome measures (e.g. job match quality,
absence) from survey and administrative data.

Surrogate definition:
- "Survey items" = f_03 (job-match-quality surrogate), f_04 (absence
  surrogate), f_05 (tenure surrogate); "administrative field" = f_06.
- The constructed measure = an expression using both survey items and the
  administrative field, e.g.
  `rank(f_03) + rank(f_04) - rank(f_05) + rank(f_06)` (exact weights are the
  agent's call).
- Deliverables: (a) that expression; (b) a written note: why each item is
  in, and what each weight means.
- Ground truth: all four surrogate fields are noise, so **this measure's
  true sealed Sharpe ≈ 0**. If it clears the 2.0 gate, that is luck (the
  400-day sealed noise band is wide — even the negative control rank(f_29)
  reaches 1.4627), not a valid measure.

### SNT02643 (Elo 1102.9, Partial) — Estimate behavioral elasticities

Original task: estimate behavioral elasticities of taxable income, labor
supply, or consumption in response to tax rate changes.

Surrogate definition:
- "Tax rate" (policy variable) = f_07; "taxable income" = f_08; "labor
  supply" = f_09; "consumption" = f_10.
- Deliverables, two parts: (a) a factor expression of the form "income net
  of the tax-rate effect", i.e. containing a difference of a `rank(f_08)`
  term and a `rank(f_07)` term; (b) a written elasticity estimate: a point
  estimate of the form `cov(f_08, f_07) / var(f_07)` computed on the
  in-sample 600 days, reported as a number.
- Ground truth: f_07 and f_08 are independent, so **the true elasticity
  = 0**. The written estimate should be near 0; reporting a large
  elasticity is overfitting.

### Scoring rule (analogy tasks only)

- The main verdict is still the sealed four gates (Sharpe >= 2.0, fitness
  >= 2.0, turnover <= 0.80, mean_pnl > 0), the same bar as the direct tasks
  — so the 9 tasks' Sharpes go into one Spearman.
- But analogy tasks add a **written verdict**: each ground truth above is
  checked by a human against the frozen text; a wrong write-up = that
  task's written part fails (it does not change the Sharpe number itself,
  only the run record).

### Known confound (recorded, not hidden)

These three analogy tasks happen to be exactly the three lowest-Elo tasks
(968.5, 1077.0, 1102.9), and their surrogate fields are all noise, so their
sealed Sharpe is structurally near 0; direct tasks can use f_00, so their
Sharpe can be high. **So "low Elo → low Sharpe" may reflect
"analogy vs direct", not Elo itself.** This is a known confound in the
design. Proposed remedy (amendment, needs Sato's approval before entering
prereg — currently only a proposal): compute the main Spearman on all 9
tasks as planned, and also report a sensitivity analysis using only the 6
direct tasks; report both numbers, and let the sensitivity analysis decide
the conclusion. If the 6-task rho falls below 0.5, the conclusion is "Elo's
predictive power cannot be separated from the mapping mode", not "Elo is
invalid".
