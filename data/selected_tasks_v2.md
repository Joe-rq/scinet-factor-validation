# Selected tasks — v2 (Plan A, 2026-11-27)

Scope (frozen in `../tasks/factor_synth/prereg_v2.md`): category ==
`Data Analysis`, `physical_deployment == 0`, field in {Economics,
Statistics, Mathematics, Business & Management}. Pool recomputed from the
same CSVs (`tasks.csv`, `task_dimensions.csv`, downloaded 2026-11-27):
**416 tasks, Elo 815.9–3096.7, median 1873.2.**

No more high/mid/low tercile buckets. Elo is a continuous predictor; the 9
tasks cover the pool's Elo range (968.5–3096.7, span 2128.2, median 1402.6).

## The 9 tasks (Elo-sorted)

| task_id | Elo (se) | rl_index | field / subfield | mapping |
|---|---|---|---|---|
| SNT02639 | 968.5 (95.5) | 0.757 | Economics / Public Economics | Partial |
| SNT02425 | 983.2 (106.3) | 0.224 | Economics / Economic History | Direct |
| SNT02558 | 1077.0 (107.8) | 0.634 | Economics / Labor Economics | Restricted |
| SNT02643 | 1102.9 (101.7) | 0.005 | Economics / Public Economics | Partial |
| SNT02472 | 1402.6 (93.2) | 1.665 | Economics / Finance & Financial Economics | Direct |
| SNT00293 | 2194.8 (106.7) | 1.240 | Economics / (field level) | Direct |
| SNT02467 | 2817.6 (81.9) | 2.045 | Economics / Finance & Financial Economics | Direct |
| SNT02412 | 2966.2 (96.3) | 1.706 | Economics / Econometrics | Direct |
| SNT02459 | 3096.7 (96.9) | 1.941 | Economics / Finance & Financial Economics | Direct |

Mapping labels: **Direct** = expressible as a factor expression / sealed
metric as written. **Partial** = the computation type maps, but the domain
inputs do not exist in the synthetic world (runs as an analogue on
surrogate fields, defined in the run record before the run). **Restricted**
= the measure-construction maps, but the source data does not exist at all.

## Per-task review (all four low-Elo candidates entered)

- **SNT02639 (968.5, Partial) — ENTERED.** "Decompose incidence of taxes
  and transfers across income groups using microsimulation or structural
  models." Decomposition via a model is computational, but income groups /
  taxes / transfers do not exist in the synthetic world; it runs as
  "decompose a distribution into group contributions by applying a
  formula". Elo/rl disagree here (Elo 968.5, rl 0.757) — exactly the case
  that tests which indicator is more accurate.
- **SNT02425 (983.2, Direct) — ENTERED.** "Devise computational or
  counterfactual procedures to produce estimates that standard calculation
  cannot deliver." Devising a computational procedure is writing a factor
  expression; the counterfactual is the sealed period. The most directly
  runnable low-Elo task in the pool.
- **SNT02558 (1077.0, Restricted) — ENTERED with a restriction.** "Construct
  non-wage outcome measures, such as job match quality or absence, from
  survey and administrative data." Constructing a measure from fields maps
  (a factor expression IS a constructed measure), but survey /
  administrative data do not exist in the synthetic world; surrogate fields
  must be defined in the run record before the run.
- **SNT02643 (1102.9, Partial) — ENTERED.** "Estimate behavioral
  elasticities of taxable income, labor supply, or consumption in response
  to tax rate changes." Estimating an elasticity is computational, but tax
  rates / income / consumption data do not exist in the synthetic world;
  runs as an analogue on surrogate fields.
- **SNT02472 (1402.6, Direct) — RETAINED from v1.** "Evaluate the realized
  economic performance of trading or hedging strategies, accounting for
  implementation frictions." The most factor-relevant task in v1; the
  "frictions" part is untestable in the zero-cost world (known gap).
  Elo/rl disagree here too (Elo 1402.6, rl 1.665).
- **SNT00293 (2194.8, Direct) — NEW mid-range pick.** "Re-estimate results
  under alternative specifications, samples, or measures to assess
  robustness." Nearest Elo 2200 with a direct mapping; re-estimation under
  alternative specifications is exactly an ablation / robustness check.
- **SNT02467 / SNT02412 / SNT02459 — RETAINED from v1, all Direct.**
  Unchanged from the v1 review.

## What changed vs v1 (and why)

Dropped: SNT02469, SNT02475 (Ideation — outside the Data Analysis scope);
SNT02471 (Data Analysis, but an external-validity judgement across
developed/emerging markets — a single-regime world cannot test it);
SNT02452 (needs an instrument / natural experiment — not in the synthetic
world); SNT02396 (Elo 1126.8, direct, but only 24 Elo points from
SNT02643's 1102.9 — redundant for a continuous predictor with n=9; kept as
first alternate).

Low-Elo tasks skipped under the frozen skip rule (pure proof,
generalisation / transfer judgement, or qualitative theory-building cannot
be expressed as a factor expression), in Elo order: SNT04887 (815.9),
SNT01405 (829.1), SNT01403 (930.9), SNT02518 (978.3), SNT02381 (1031.9),
SNT02654 (1065.3), SNT02420 (1093.8), SNT02528 (1094.2). The skip rule is
also encoded in `../select_tasks_v2.py`.

## Remaining honest limits

- Only 4 of 9 tasks are below the pool median Elo (1873.2); the mid-range
  has a single anchor (SNT00293, 2194.8) between 1402.6 and 2817.6. With
  n=9 the Spearman test has weak power — a null result is informative
  about the design, not proof Elo is useless.
- 3 of 9 tasks (SNT02639, SNT02558, SNT02643) run as analogues on surrogate
  fields; their sealed Sharpe measures the analogue, not the literal task.
- Elo standard errors are ~82–108 points, so adjacent tasks in this list
  are not reliably ordered; only gaps of several hundred points are.
- Sealed period is still 400 days; the negative control's sealed Sharpe was
  1.4627 in v1, so the noise band is wide.
