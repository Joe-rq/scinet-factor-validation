"""SciNet task selection for scinet-factor-validation MVP (morning).
Stdlib only. Tertile cutpoints are the full-corpus values verified in the
feasibility report (rl_index -0.538 / 0.481; elo_opus5 1299.3 / 1689.6);
they are recomputed here and asserted to match within tolerance.
Selection rule (deterministic, documented):
  pool = field == 'Economics' AND subfield in {Finance & Financial Economics,
         Econometrics} AND physical_deployment == 0
  high = rl_index > 0.481 AND elo_opus5 > 1689.6, take 3 highest elo_opus5
  low  = rl_index < -0.538 AND elo_opus5 < 1299.3, take 3 lowest elo_opus5
  mid  = -0.538 <= rl_index <= 0.481 AND 1299.3 <= elo_opus5 <= 1689.6,
         take 3 closest to the corpus medians (rl 0, elo ~1494)
         by |rl| + |elo-1494|/1000
"""
import csv, math
from pathlib import Path

BASE = Path.home() / "workspace" / "mvp-factor-synth"
tasks = {}
with open(BASE/"data/tasks.csv", newline='', encoding='utf-8') as f:
    for r in csv.DictReader(f):
        tasks[r["task_id"]] = r
dims = {}
with open(BASE/"data/task_dimensions.csv", newline='', encoding='utf-8') as f:
    for r in csv.DictReader(f):
        dims[r["task_id"]] = r

assert len(tasks) == 7262, len(tasks)
assert len(dims) == 7262, len(dims)
assert set(tasks) == set(dims)

def tertiles(vals):
    s = sorted(vals); n = len(s)
    return s[n//3], s[2*n//3]

rls = [float(d["rl_index"]) for d in dims.values()]
elos = [float(d["elo_opus5"]) for d in dims.values() if d["elo_opus5"]]
print(f"n_tasks={len(tasks)} rl tertiles={tertiles(rls)} elo tertiles={tertiles(elos)}")
print(f"given cutpoints rl -0.538/0.481 elo 1299.3/1689.6")
# verify close to given
rl_t = tertiles(rls); elo_t = tertiles(elos)
assert abs(rl_t[0]+0.538) < 0.02 and abs(rl_t[1]-0.481) < 0.02, rl_t
assert abs(elo_t[0]-1299.3) < 5 and abs(elo_t[1]-1689.6) < 5, elo_t

pool = []
for tid, t in tasks.items():
    d = dims[tid]
    if t["field"] != "Economics": continue
    if t["subfield"] not in ("Finance & Financial Economics", "Econometrics"): continue
    if float(d["physical_deployment"]) != 0: continue
    if not d["elo_opus5"]: continue
    pool.append({"task_id": tid, "task": t["task"], "subfield": t["subfield"],
                 "rl_index": float(d["rl_index"]), "elo_opus5": float(d["elo_opus5"]),
                 "elo_opus5_se": float(d["elo_opus5_se"]) if d["elo_opus5_se"] else None})
print(f"pool (Econ + FinFin/Econometrics + physical_deployment=0): {len(pool)}")
from collections import Counter
print("pool by subfield:", Counter(p["subfield"] for p in pool))

high = sorted([p for p in pool if p["rl_index"] > 0.481 and p["elo_opus5"] > 1689.6],
              key=lambda p: -p["elo_opus5"])
low = sorted([p for p in pool if p["rl_index"] < -0.538 and p["elo_opus5"] < 1299.3],
             key=lambda p: p["elo_opus5"])
mid_c = [p for p in pool if -0.538 <= p["rl_index"] <= 0.481 and 1299.3 <= p["elo_opus5"] <= 1689.6]
mid = sorted(mid_c, key=lambda p: abs(p["rl_index"]) + abs(p["elo_opus5"]-1494.1)/1000.0)
print(f"high candidates={len(high)} mid candidates={len(mid_c)} low candidates={len(low)}")
for tier, lst in (("HIGH", high), ("MID", mid), ("LOW", low)):
    print(f"\n--- {tier} top ---")
    for p in lst[:6]:
        print(f"{p['task_id']} rl={p['rl_index']:.3f} elo={p['elo_opus5']:.1f} se={p['elo_opus5_se']} [{p['subfield']}] {p['task']}")

sel = []
for tier, lst in (("high", high[:3]), ("mid", mid[:3]), ("low", low[:3])):
    for p in lst:
        sel.append({**p, "tier": tier})
with open(BASE/"data/selected_tasks_raw.csv", "w", newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=["tier","task_id","task","subfield","rl_index","elo_opus5","elo_opus5_se"])
    w.writeheader(); w.writerows(sel)
print("\nwrote data/selected_tasks_raw.csv with", len(sel), "rows")
