# scinet-factor-validation

Validate whether SciNet's AI-feasibility predictions hold for quantitative
factor mining, using AI-Scientist-style task scaffolds audited by
Ledger / preregistration / sealed-holdout gates. Synthetic data only.
No real market data, no platform integration, no investment advice.

## Status (2026-11-28)

- Feasibility: **conditionally feasible** — see `docs/feasibility.md`.
- 1-day MVP, morning + midday: **GO for pipeline connectivity only** —
  see `docs/verdict.md`. It does not say a factor makes money.
- Task list: **v2 is frozen** — see `docs/verdict_v2.md` and
  `data/selected_tasks_v2.csv`.
- Afternoon real run: **not done**. AI-Scientist cannot run on the
  assistant's host (containers cannot start there — see
  `docs/docker-static-test.md`). It needs a Docker host
  (Altare Sandbox/Workstation or Oracle A1, grpo excluded) plus an
  agent API key.
- No repository contents here claim a real alpha. Every sealed Sharpe
  in this repo is labelled synthetic, zero-cost, single-regime, 400-day.

## The question

SciNet (Anatomy of Science, Lukas Althoff) gives every research task
an Elo rating for how likely Claude Opus 5 is to complete it. That Elo
was never validated by actually running the tasks. This project asks,
for quantitative factor tasks: does higher Elo predict higher sealed
success?

## Design (Scheme A, v2)

- Scope: `category = Data Analysis`, `physical_deployment = 0`,
  fields Economics / Statistics / Mathematics / Business & Management
  (416-task pool). Coordination, restricted-data, fieldwork and
  non-Data-Analysis tasks are **not applicable**, not failures.
- No high/mid/low tiers. Elo is a **continuous predictor**: Spearman
  correlation between Elo and sealed Sharpe, success threshold
  rho > 0.5, fixed before any real run (see
  `tasks/factor_synth/prereg_v2.md`, digest
  `44ccae6daab954e3f7712a4e82f971d3805fc30a1e01ccd0ab9664c55741e905`).
- Binary test: can Elo predict whether a task can be written as a
  scaffold at all? Coordination tasks are positive samples, AUC ≥ 0.8.
- v1 preregistration is kept unchanged in
  `tasks/factor_synth/prereg.md` (digest
  `4654138397c5814a288ecf2c376046c0c604d67aaaf17e544414303ad00c24ef`).

## v2 tasks (Elo 968.5–3096.7)

| task_id | Elo | mapping |
|---|---|---|
| SNT02639 | 968.5 | Partial |
| SNT02425 | 983.2 | Direct |
| SNT02558 | 1077.0 | Restricted |
| SNT02643 | 1102.9 | Partial |
| SNT02472 | 1402.6 | Direct |
| SNT00293 | 2194.8 | Direct |
| SNT02467 | 2817.6 | Direct |
| SNT02412 | 2966.2 | Direct |
| SNT02459 | 3096.7 | Direct |

3 of the 9 run as analogies on surrogate fields (SNT02639, SNT02558,
SNT02643): their sealed Sharpe measures the analogy, not the literal
task. The surrogate-field definition must be written into each task's
`task.md` before each run. Full per-task notes:
`data/selected_tasks_v2.md`. Why the v1 list was replaced:
`docs/task-list-v2-design-note.md`.

## The scaffold

`tasks/factor_synth/` is a hand-written AI-Scientist-style scaffold:

- `task.md` — goal, expression language (`+` / `-` / `rank()` only,
  60-day rolling percentile, no lookahead), sealed period.
- `evaluate.py` — imports `afm_core` from
  [ai-factor-lab](https://github.com/Joe-rq/ai-factor-lab), calls
  `simulate()` with a 600/400-day split, applies the frozen gates,
  writes `metrics.json` / `correct.json`.
- `program_0/` — baseline factor expression `rank(f_00)`.
- `prereg.md` / `prereg_v2.md` — frozen preregistrations.

Gates (all sealed-period): Sharpe ≥ 2.0, fitness ≥ 2.0,
turnover ≤ 0.80, mean_pnl > 0. `combined_score` is sealed Sharpe.

The sealed split is a patch to ai-factor-lab, not a fork:
`docs/sealed-split.patch` adds optional `split_day=600` to
`SyntheticPlatform.simulate()` (first 600 days in-sample, last 400
sealed). Without a split argument the output is unchanged, and
ai-factor-lab's own 34 tests still pass.

### Controls (verified, v1 and v2 identical)

| input | sealed Sharpe | outcome |
|---|---|---|
| baseline `rank(f_00)` | 3.9492 | recognized |
| negative control `rank(f_29)` | 1.4627 | no_value |
| zero-variance `rank(f_28)` | — | operational_error |

Note the negative control's sealed Sharpe is 1.4627 (in-sample
-0.7563): the 400-day sealed period has a wide noise band, and it is
only the Sharpe ≥ 2.0 gate that keeps it a `no_value`.

## Reproduce the screening

```bash
python3 scripts/select_tasks_v2.py   # v2 list, from data/tasks.csv
```

SciNet data in `data/` is CC BY 4.0 (Lukas Althoff / Cristian Alamos);
see `docs/feasibility.md` for the licence note and the Elo caveats.
This repo is Apache-2.0.

## Next steps

1. Real run on a Docker host with an agent key, one task at a time,
   `max_idea_cycles=2` first, recording time and cost.
2. Only when all 9 sealed Sharpes are in, compute Spearman rho.
   Expand to 12–20 tasks only if rho > 0.5; otherwise fix the
   mapping first.
