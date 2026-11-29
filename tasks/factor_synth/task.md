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
