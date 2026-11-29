"""Final 9-task selection — honest tiering.
Strict rules (full-corpus tertiles rl -0.538/0.481, elo 1299.3/1689.6):
  HIGH: rl>0.481 AND elo>1689.6 -> 37 candidates, take 3 highest Elo.
  MID (strict AND): -0.538<=rl<=0.481 AND 1299.3<=elo<=1689.6 -> only 2 exist.
  LOW (strict AND): rl<-0.538 AND elo<1299.3 -> 0 exist in the 52-task pool.
Documented deviations (no fabrication, labelled in the table):
  MID #3: nearest-to-centre task from the OR-mid set (rl in band OR elo in band),
          SNT02471 (rl 0.549, just above mid band; elo 1552.3 mid).
  LOW x3: pool-relative low = 3 lowest-Elo tasks in the pool not already
          selected (SNT02396, SNT02452, SNT02472). Labelled 'low (pool-relative)',
          NOT true low tercile. The strict low tercile is EMPTY in this pool.
Manual review: all 9 have physical_deployment=0 and are desk/computational;
none requires restricted data, institutional coordination or fieldwork, so
nothing was deleted and no substitute was needed. Mapping quality is noted
per task — several mid tasks are conceptual and map only loosely to a factor
expression; that is recorded, not hidden.
"""
import csv
from pathlib import Path
BASE = Path.home()/"workspace"/"mvp-factor-synth"
tasks={r["task_id"]:r for r in csv.DictReader(open(BASE/"data/tasks.csv", encoding='utf-8'))}
dims={r["task_id"]:r for r in csv.DictReader(open(BASE/"data/task_dimensions.csv", encoding='utf-8'))}

MAPPING = {
 "SNT02459": ("high", "strict: rl>0.481 and elo>1689.6", "Direct: describe return-series distribution / normality — maps to sealed-period diagnostics of a candidate factor's returns."),
 "SNT02412": ("high", "strict: rl>0.481 and elo>1689.6", "Direct: formal specification tests — maps to gate checks on a candidate (functional/distributional form)."),
 "SNT02467": ("high", "strict: rl>0.481 and elo>1689.6", "Direct: derive standardized quantitative measures from data by applying formulas — maps to computing a factor expression's sealed metrics."),
 "SNT02469": ("mid", "strict AND mid band (rl 0.249, elo 1372.5)", "Loose/conceptual: behavioural-finance explanation of anomalies; sentiment/cognitive-bias data is NOT in the synthetic world — cannot be expressed as a factor expression, kept only as a SciNet-side prediction to test."),
 "SNT02475": ("mid", "strict AND mid band (rl 0.359, elo 1592.1)", "Loose/conceptual: agency theory / corporate-governance framing; firm-governance data is NOT in the synthetic world — kept only as a SciNet-side prediction to test."),
 "SNT02471": ("mid", "NEAREST-TO-CENTRE OR-mid: rl 0.549 just above mid band, elo 1552.3 in band; strict AND mid has only 2 tasks", "Partial: external-validity check across developed/emerging markets; synthetic world is a single regime, so cross-market validity cannot be tested here — kept as a SciNet-side prediction to test."),
 "SNT02396": ("low (pool-relative)", "POOL-RELATIVE low: lowest Elo in the 52-task pool (1126.8); strict low tercile (rl<-0.538 AND elo<1299.3) is EMPTY in this pool", "Direct: construct new hypothesis-test statistics for misspecification / parameter instability — maps to a diagnostic check on a candidate."),
 "SNT02452": ("low (pool-relative)", "POOL-RELATIVE low: 3rd-lowest Elo in pool (1393.5) and rl -0.707 (low tercile on rl alone); strict low tercile is EMPTY in this pool", "Partial: endogeneity via IV / natural experiments; an instrument is not in the synthetic world — maps only as an identification-design task, not as a factor expression."),
 "SNT02472": ("low (pool-relative)", "POOL-RELATIVE low: 4th-lowest Elo in pool (1402.6); strict low tercile is EMPTY in this pool", "Direct and the most factor-relevant task in the pool: evaluate realised performance of trading/hedging strategies accounting for implementation frictions — BUT the synthetic world has zero costs, so the 'frictions' part cannot be tested until costs are added (known gap)."),
}
ORDER = ["SNT02459","SNT02412","SNT02467","SNT02469","SNT02475","SNT02471","SNT02396","SNT02452","SNT02472"]
rows=[]
for tid in ORDER:
    t, d = tasks[tid], dims[tid]
    tier, rule, mapping = MAPPING[tid]
    rows.append({"tier": tier, "task_id": tid, "task": t["task"], "subfield": t["subfield"],
                 "rl_index": float(d["rl_index"]), "elo_opus5": float(d["elo_opus5"]),
                 "elo_opus5_se": float(d["elo_opus5_se"]), "tier_rule": rule,
                 "factor_mapping": mapping})
with open(BASE/"data/selected_tasks.csv","w",newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print("wrote", len(rows), "rows to data/selected_tasks.csv")
for r in rows:
    print(f"{r['tier']:20s} {r['task_id']} rl={r['rl_index']:.3f} elo={r['elo_opus5']:.1f} se={r['elo_opus5_se']:.1f} [{r['subfield']}] {r['task']}")
