# Preregistration — factor_synth v2 (FROZEN, Plan A)

- Status: frozen 2026-11-27. This is a **new** preregistration, not an edit
  of v1. The v1 preregistration (`prereg.md`, digest
  `4654138397c5814a288ecf2c376046c0c604d67aaaf17e544414303ad00c24ef`) stays
  frozen and on record; `evaluate.py` still enforces the v1 gates digest,
  because the gates are unchanged. This v2 digest covers the extended
  study hypothesis (same gates, new scope + prediction rules). The two
  digests differ only because the hypothesis text differs.
- Preregistration digest (SHA-256 over the canonical JSON of the rule,
  computed with `afm_core.prereg.Preregistration.digest()`):
  `44ccae6daab954e3f7712a4e82f971d3805fc30a1e01ccd0ab9664c55741e905`

## Scope — what counts as in scope (Plan A)

Validation is narrowed to **category = Data Analysis**,
`physical_deployment = 0`, field in {Economics, Statistics, Mathematics,
Business & Management}. Pool: 416 tasks, Elo 815.9–3096.7 (recomputed from
the same SciNet CSVs, see `../select_tasks_v2.py`).

## Exclusion rules (not applicable, NOT failure)

The following are out of scope for this validation. Excluding them is not
a failed run and must never be recorded as one:

- category != Data Analysis (e.g. Ideation, Data Gathering, Reading);
- `physical_deployment != 0` (needs hands-on / field work);
- coordination tasks — negotiate / coordinate / acquire / partner with an
  institution to access data (e.g. SNT02523, SNT01464, SNT02570, SNT02647,
  SNT01524);
- restricted-data tasks — the task's inputs are confidential / proprietary
  data that cannot be obtained;
- generalisation / external-validity judgement tasks — assessing whether
  findings transfer across contexts, which a single-regime synthetic world
  cannot test (e.g. SNT02518, SNT02420, SNT02528).

## Continuous prediction (primary hypothesis)

Across the 9 v2 tasks (`../data/selected_tasks_v2.csv`), the Spearman
correlation between a task's SciNet Elo (`elo_opus5`) and its agent
program's sealed Sharpe (`combined_score`) exceeds **0.5**.

- Per-task outcome: each v2 task is run as its own factor_synth analogue
  run; the outcome is the final program's `combined_score` (sealed Sharpe,
  days 600–999). Tasks labelled Partial / Restricted run as analogues on
  surrogate fields; the surrogate definition must be written into that
  run's `task.md` **before** the run.
- Success standard (fixed before any real run, never adjusted afterwards):
  Spearman rho > 0.5. At n=9 this is weak power (one-sided p ≈ 0.08 at
  rho = 0.5) — a null result is informative about the design, not proof
  that Elo is useless. Report rho with its p-value; also report Pearson r
  as a secondary, exploratory number.
- No more high/mid/low group-mean comparison. rl_index is recorded for
  every task but is exploratory only; it is not a second primary predictor.

## Binary test (scaffoldability)

Can Elo predict whether a task **can be written as a factor_synth
scaffold**? Frozen sample (14 items, labels fixed before any run):

- Predicted scaffoldable (9): the v2 tasks, labelled
  scaffoldable-as-analogue (including the Partial / Restricted ones).
- Predicted not scaffoldable (5): the lowest-Elo coordination tasks in the
  quant fields — SNT02523 (Elo 433.6), SNT01464 (536.8), SNT02570 (692.8),
  SNT02647 (744.3), SNT01524 (753.5). All are Data Gathering,
  `physical_deployment = 0`, and all require negotiating / coordinating
  access to restricted data.
- Predictor: Elo. Metric: AUC of Elo as a classifier of scaffoldability.
  Success standard (fixed before any run): AUC >= 0.8.
- Honest limit, stated in advance: within the Data Analysis family all 9
  v2 tasks are scaffoldable across Elo 968–3097, so Elo does **not**
  separate scaffoldability inside the runnable family. The binary test
  only shows whether Elo separates runnable tasks from coordination tasks.
  Report the AUC **and** this within-family fact together; never report
  the AUC alone.

## Gates (unchanged from v1, all on sealed-period metrics)

| gate | metric (sealed) | rule | kind |
|---|---|---|---|
| sharpe_floor | sharpe | >= 2.0 | value |
| fitness_floor | fitness | >= 2.0 | value |
| turnover_cap | turnover | <= 0.80 | value |
| direction | mean_pnl | > 0.0 | direction |

## Decision table (unchanged from v1)

| gate verdict | outcome |
|---|---|
| pass (all gates) | recognized |
| fail, direction gate failed | effective_negative |
| fail, value gate failed | no_value |
| not_measured, nothing failed | operational_error |

Verdict precedence: fail > not_measured > pass. A run that measured
nothing is `operational_error`, never a failure.

## How the digest is computed

```python
from afm_core.prereg import Gate, Preregistration
prereg = Preregistration(
    hypothesis="Within Data Analysis tasks (physical_deployment = 0; fields "
               "Economics, Statistics, Mathematics, Business & Management), "
               "a task's SciNet Elo (elo_opus5) positively predicts its "
               "sealed-period factor performance: across the 9 v2 tasks, the "
               "Spearman correlation between elo_opus5 and the agent "
               "program's sealed Sharpe (combined_score) exceeds 0.5. "
               "Separately, Elo predicts scaffoldability: coordination / "
               "restricted-data-access tasks cannot be written as a "
               "factor_synth scaffold, while Data Analysis tasks can. Gates "
               "are measured on the sealed 400-day period (days 600-999) only.",
    gates=(
        Gate("sharpe_floor", "sharpe", ">=", 2.0, "value"),
        Gate("fitness_floor", "fitness", ">=", 2.0, "value"),
        Gate("turnover_cap", "turnover", "<=", 0.80, "value"),
        Gate("direction", "mean_pnl", ">", 0.0, "direction"),
    ),
    decisions={
        "pass": "recognized",
        "fail": "no_value, or effective_negative when the direction gate fails",
        "not_measured": "operational_error; nothing was decided",
    },
    invalid_slots=(
        "sharpe_floor:not_measured",
        "fitness_floor:not_measured",
        "turnover_cap:not_measured",
        "direction:not_measured",
    ),
)
assert prereg.digest() == "44ccae6daab954e3f7712a4e82f971d3805fc30a1e01ccd0ab9664c55741e905"
```

## Known limits of this preregistration

- Synthetic world only: zero transaction costs, no drawdown, no IC, a
  single implanted signal (`f_00 - 0.75 * f_01`), one regime, 1,000 days.
- A pass certifies the pipeline, not a tradeable alpha.
- 3 of 9 v2 tasks run as analogues on surrogate fields; their sealed
  Sharpe measures the analogue, not the literal SciNet task.
- Conclusions apply only to Data Analysis tasks in the four quant fields.
  Nothing here claims anything about coordination, fieldwork, or
  non-quantitative research tasks.
- Sealed period is 400 days; the v1 negative control's sealed Sharpe was
  1.4627, so the noise band is wide and n=9 has weak power.
