"""Select the v2 task list (Plan A) — reproducible.

Plan A (see task-list-v2-design-note.md):
  * Scope narrowed to category == 'Data Analysis', physical_deployment == 0,
    field in {Economics, Statistics, Mathematics, Business & Management}.
  * No more high/mid/low tercile buckets. Elo (elo_opus5) is a continuous
    predictor; the 9 tasks are chosen to cover the Elo range of the pool
    (416 tasks, Elo 815.9-3096.7), not to fill three buckets.
  * 9 slots:
      - 3 retained v1 high-Elo tasks with direct mapping
        (SNT02459, SNT02412, SNT02467 — all Data Analysis, all direct).
      - 4 lowest-Elo computational Data Analysis tasks (the design note's
        low candidates SNT02639, SNT02425, SNT02558, SNT02643), each
        manually reviewed below. Lower-Elo pool tasks were skipped only
        under the frozen skip rule: pure-proof, generalisation/transfer
        judgement, or qualitative theory-building tasks cannot be expressed
        as a factor expression in a single-regime synthetic world.
        Skipped, in Elo order: SNT04887 (815.9, proof/limits),
        SNT01405 (829.1, transfer judgement), SNT01403 (930.9, qualitative
        theory-building), SNT02518 (978.3, generalisation judgement),
        SNT02381 (1031.9, scale-up judgement), SNT02654 (1065.3,
        generalisation judgement), SNT02420 (1093.8, generalisation
        judgement), SNT02528 (1094.2, external-validity judgement).
      - 1 retained v1 task SNT02472 (Elo 1402.6, the most factor-relevant
        task in v1; direct mapping, frictions caveat kept).
      - 1 mid-range pick SNT00293 (Elo 2194.8): the task nearest Elo 2200
        with a direct mapping (robustness re-estimation = ablation).
  * Dropped from v1: SNT02469, SNT02475 (Ideation, not Data Analysis),
    SNT02471 (Data Analysis but external-validity judgement, single
    regime cannot test it), SNT02452 (needs an instrument / natural
    experiment, not in the synthetic world), SNT02396 (Elo 1126.8, direct
    but only 24 Elo points from SNT02643's 1102.9 — redundant for a
    continuous predictor with n=9; kept as first alternate).

Mapping labels: Direct = expressible as a factor expression / sealed
metric as written. Partial = the computation type maps, but the domain
inputs do not exist in the synthetic world (surrogate fields must be
defined in the run record). Restricted = the measure-construction maps,
but the source data (survey / administrative) does not exist at all.
"""
import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent
FIELDS = {"Economics", "Statistics", "Mathematics", "Business & Management"}

tasks = {r["task_id"]: r for r in csv.DictReader(open(BASE / "data/tasks.csv", encoding="utf-8"))}
dims = {r["task_id"]: r for r in csv.DictReader(open(BASE / "data/task_dimensions.csv", encoding="utf-8"))}

# --- pool stats (recomputed from the same CSVs) ---
pool = []
for tid, t in tasks.items():
    d = dims.get(tid)
    if not d or d["elo_opus5"] == "":
        continue
    if t["category"] != "Data Analysis" or t["field"] not in FIELDS:
        continue
    if float(d["physical_deployment"]) != 0:
        continue
    pool.append(float(d["elo_opus5"]))
pool.sort()
print(f"pool: n={len(pool)} elo {pool[0]:.1f}-{pool[-1]:.1f} "
      f"median={pool[len(pool)//2]:.1f}")

MAPPING = {
    "SNT02639": (
        "Partial",
        "Decomposition via microsimulation / structural model is computational, "
        "but income groups, taxes and transfers do not exist in the synthetic "
        "world; maps only as 'decompose a distribution into group contributions "
        "by applying a formula'. Also the Elo/rl disagreement case (Elo 968.5, "
        "rl 0.757): tests which indicator is more accurate.",
    ),
    "SNT02425": (
        "Direct",
        "Devising a computational / counterfactual procedure is exactly writing "
        "a factor expression plus a sealed evaluation; the counterfactual is "
        "the sealed period. Lowest-Elo task in v2 with a direct mapping.",
    ),
    "SNT02558": (
        "Restricted",
        "Constructing a measure from fields maps (a factor expression IS a "
        "constructed measure), but survey / administrative data (job match "
        "quality, absence) do not exist in the synthetic world; surrogate "
        "fields must be defined in the run record before the run.",
    ),
    "SNT02643": (
        "Partial",
        "Estimating an elasticity (a ratio of changes) is computational, but "
        "tax rates, taxable income, labour supply and consumption data do not "
        "exist in the synthetic world; runs as an analogue on surrogate fields.",
    ),
    "SNT02472": (
        "Direct",
        "Retained from v1. Evaluating realised performance of trading/hedging "
        "strategies maps directly to sealed Sharpe / fitness; the "
        "'implementation frictions' part is untestable in the zero-cost world "
        "(known gap, kept in the record). Elo/rl disagree here too "
        "(Elo 1402.6, rl 1.665).",
    ),
    "SNT00293": (
        "Direct",
        "Mid-range pick (Elo 2194.8, nearest Elo 2200 with a direct mapping). "
        "Re-estimating under alternative specifications / samples / measures "
        "is exactly an ablation / robustness check on a candidate expression.",
    ),
    "SNT02467": (
        "Direct",
        "Retained from v1. Deriving standardised quantitative measures from "
        "data by applying formulas maps to computing a factor expression's "
        "sealed metrics.",
    ),
    "SNT02412": (
        "Direct",
        "Retained from v1. Formal specification tests map to gate checks on a "
        "candidate (functional / distributional form).",
    ),
    "SNT02459": (
        "Direct",
        "Retained from v1. Describing return-series distribution / normality "
        "maps to sealed-period diagnostics of a candidate factor's returns.",
    ),
}

ORDER = ["SNT02639", "SNT02425", "SNT02558", "SNT02643", "SNT02472",
         "SNT00293", "SNT02467", "SNT02412", "SNT02459"]

rows = []
for tid in ORDER:
    t, d = tasks[tid], dims[tid]
    assert t["category"] == "Data Analysis", tid
    assert float(d["physical_deployment"]) == 0, tid
    assert t["field"] in FIELDS, tid
    label, mapping = MAPPING[tid]
    rows.append({
        "task_id": tid,
        "task": t["task"],
        "field": t["field"],
        "subfield": t["subfield"],
        "category": t["category"],
        "rl_index": float(d["rl_index"]),
        "elo_opus5": float(d["elo_opus5"]),
        "elo_opus5_se": float(d["elo_opus5_se"]),
        "factor_mapping": label,
        "notes": mapping,
    })

elos = [r["elo_opus5"] for r in rows]
assert elos == sorted(elos), "rows must be Elo-sorted"
with open(BASE / "data/selected_tasks_v2.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print(f"wrote {len(rows)} rows to data/selected_tasks_v2.csv")
print(f"v2 Elo coverage: {elos[0]:.1f}-{elos[-1]:.1f} (span {elos[-1]-elos[0]:.1f}), "
      f"median {elos[len(elos)//2]:.1f}")
for r in rows:
    print(f"{r['task_id']} elo={r['elo_opus5']:7.1f} (se {r['elo_opus5_se']:5.1f}) "
          f"rl={r['rl_index']:+.3f} [{r['factor_mapping']:10s}] "
          f"{r['field']}/{r['subfield']} :: {r['task']}")
