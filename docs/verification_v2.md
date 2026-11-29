# Verification — v2 rescreen (Plan A, 2026-11-27)

All numbers below are from actual runs on the same SciNet CSVs
(`data/tasks.csv`, `data/task_dimensions.csv`, downloaded 2026-11-27). No
GitHub repository was created or modified; no Docker / API Key / GPU run
was attempted.

## 1. Rescreen (select_tasks_v2.py)

- Command: `python3 select_tasks_v2.py`
- Pool (category == Data Analysis, physical_deployment == 0, field in
  {Economics, Statistics, Mathematics, Business & Management}):
  **n=416, Elo 815.9–3096.7, median 1873.2.**
- Output: `data/selected_tasks_v2.csv` (9 rows, Elo-sorted, asserted in
  the script). v2 Elo coverage **968.5–3096.7 (span 2128.2), median
  1402.6**, vs v1's 1126.8–3096.7 (span 1969.9).
- Low-Elo candidates (all four reviewed against the synthetic world:
  expressions only `+ / - / rank()`, 60-day rolling percentile, no
  lookahead, 30 fields, single implanted signal `f_00 - 0.75*f_01`,
  zero cost, single regime):
  - SNT02639 (968.5) — ENTERED, Partial (decomposition maps; income /
    tax / transfer inputs absent).
  - SNT02425 (983.2) — ENTERED, Direct.
  - SNT02558 (1077.0) — ENTERED, Restricted (measure-construction maps;
    survey / administrative data absent; surrogate fields required).
  - SNT02643 (1102.9) — ENTERED, Partial (elasticity estimation maps;
    tax / income / consumption inputs absent).
  - None of the four was rejected. Skipped lower-Elo pool tasks under the
    frozen skip rule (proof / generalisation judgement / qualitative
    theory-building): SNT04887 (815.9), SNT01405 (829.1), SNT01403 (930.9),
    SNT02518 (978.3), SNT02381 (1031.9), SNT02654 (1065.3), SNT02420
    (1093.8), SNT02528 (1094.2). Rule and list are encoded in
    `select_tasks_v2.py`.

## 2. Preregistration v2 (prereg_v2.md)

- v2 digest computed with `afm_core.prereg.Preregistration.digest()`:
  `44ccae6daab954e3f7712a4e82f971d3805fc30a1e01ccd0ab9664c55741e905`
- Verified by executing the Python code block inside `prereg_v2.md`
  itself (asserts the digest): passed.
- v1 digest reproduced from `evaluate.py`'s builder as a control:
  `4654138397c5814a288ecf2c376046c0c604d67aaaf17e544414303ad00c24ef`
  (unchanged; `prereg.md` untouched, v1 digest still present in the file).
- The two digests differ only because the hypothesis text differs; gates,
  decisions and invalid slots are identical. `evaluate.py` still enforces
  the v1 gates digest (see §3).

## 3. Scaffold re-check (evaluate.py, 3 controls)

`task.md` received a text-only scope update (SciNet origin section now
points at the v2 list and Plan A); `evaluate.py`, `program_0` and the
gates were not changed. Three runs, all exit 0, all `controls_ok: true`:

| run | expression | sealed Sharpe | outcome | expected | correct |
|---|---|---|---|---|---|
| runs_v2/baseline | rank(f_00) | 3.9491635511125653 | recognized | recognized | true |
| runs_v2/negative_control | rank(f_29) | 1.4626875499170477 | no_value | no_value | false |
| runs_v2/zero_variance | rank(f_28) | None | operational_error | operational_error | false |

- Commands: `python3 evaluate.py --output-dir runs_v2/baseline`,
  `python3 evaluate.py --expression "rank(f_29)" --output-dir
  runs_v2/negative_control`, `python3 evaluate.py --expression
  "rank(f_28)" --output-dir runs_v2/zero_variance`
  (run from `tasks/factor_synth/`).
- All three `metrics.json` carry prereg_digest
  `4654138397c5…` (v1 gates digest — expected: the evaluator enforces the
  v1 gates; the v2 digest is the study-level preregistration, see
  `prereg_v2.md`).
- Numbers are identical to v1 to full precision (sealed Sharpe 3.9492 /
  1.4627 / None) — the scaffold was not disturbed by the v2 rework.

## 4. Binary-test sample (frozen in prereg_v2.md, verified in data)

Predicted not scaffoldable (5 coordination tasks, all Data Gathering,
physical_deployment = 0, quant fields):
SNT02523 Elo 433.6, SNT01464 536.8, SNT02570 692.8, SNT02647 744.3,
SNT01524 753.5 — all verified present in the CSVs with the stated Elo
values (design note's rounded figures 434 / 537 / 693 / 744 / 754 match).
