#!/usr/bin/env python3
"""Evaluator for the factor_synth task.

Usage:
    python3 evaluate.py [--program-dir program_0] [--expression EXPR]
                        [--output-dir .]

    The AI-Scientist harness invokes the evaluator with a different
    spelling of the same two arguments:
        python3 evaluate.py --program-path <program_dir>/src/program.py
                            --results_dir <program_dir>
    Both spellings are accepted and mean the same thing; --program-path
    overrides --program-dir when both are given, --results-dir overrides
    --output-dir when both are given.

What it does, in order:
  1. Rebuilds the frozen preregistration from prereg.md and checks its
     digest against PREREG_DIGEST. A mismatch is a harness failure.
  2. Runs the positive controls first: rank(f_29) must classify as
     no_value and rank(f_28) as operational_error. If either fails, the
     whole evaluation is operational_error and the exit code is 2
     (the harness is broken, not the candidate).
  3. Simulates the candidate expression with split_day=600, scores the
     SEALED period (days 600-999) with the frozen gates, and writes
     metrics.json + correct.json.

Exit codes: 0 = evaluation completed (a candidate failing the gates is a
valid measurement, not an error); 2 = harness failure (prereg mismatch,
control failure, or unreadable program); 1 = unexpected error.

Only the sealed metrics count. In-sample metrics are reported for
diagnosis and never gate the verdict.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _backend_src() -> Path:
    """Locate the ai-factor-lab backend (afm_core).

    The evaluator is staged by the AI-Scientist harness into an experiment
    directory away from the task dir, so the in-place relative path
    (``../../ai-factor-lab`` from this file) only works when run from the
    task dir itself. The harness always sets TASK_SOURCE_DIR to the task
    dir (evaluate_program allowlists it), and ai-factor-lab is a sibling
    of the task dir's parent, so that resolves the staged case. First
    candidate with an afm_core directory wins.
    """
    candidates = [HERE.parent.parent / "ai-factor-lab" / "src"]
    task_source = os.environ.get("TASK_SOURCE_DIR")
    if task_source:
        candidates.append(
            Path(task_source).expanduser().parent.parent / "ai-factor-lab" / "src"
        )
    for cand in candidates:
        if (cand / "afm_core").is_dir():
            return cand
    return candidates[0]


sys.path.insert(0, str(_backend_src()))

from afm_core.classify import classify  # noqa: E402
from afm_core.gates import evaluate as evaluate_gates  # noqa: E402
from afm_core.gates import verdict as gate_verdict  # noqa: E402
from afm_core.prereg import Gate, Preregistration  # noqa: E402
from afm_core.synthetic import SyntheticPlatform  # noqa: E402

SPLIT_DAY = 600
PREREG_DIGEST = "4654138397c5814a288ecf2c376046c0c604d67aaaf17e544414303ad00c24ef"
CONTROL_NEGATIVE = "rank(f_29)"  # must classify as no_value
CONTROL_ZERO_VAR = "rank(f_28)"  # must classify as operational_error

HYPOTHESIS = (
    "A signal built from a field that leads next-day returns can clear "
    "a 2.0 Sharpe and a 2.0 fitness bar at moderate turnover, measured on "
    "the sealed 400-day period (days 600-999) only."
)


def build_preregistration() -> Preregistration:
    return Preregistration(
        hypothesis=HYPOTHESIS,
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


def read_expression(program_dir: Path) -> str:
    program = program_dir / "src" / "program.py"
    text = program.read_text(encoding="utf-8")
    match = re.search(r"""EXPRESSION\s*=\s*["']([^"']+)["']""", text)
    if not match:
        raise ValueError(f"{program} does not define EXPRESSION = \"...\"")
    return match.group(1).strip()


def classify_expression(
    platform: SyntheticPlatform, prereg: Preregistration, expression: str
) -> dict:
    """Simulate one expression with the split and classify it (sealed)."""
    try:
        result = platform.simulate(expression, split_day=SPLIT_DAY)
        metrics = result.as_dict()
        failure = None
    except ValueError as exc:  # unparsable expression / unknown field
        metrics = {name: None for name in ("sharpe", "fitness", "turnover", "returns", "mean_pnl")}
        failure = str(exc)
    gate_results = evaluate_gates(prereg, metrics)
    outcome, rationale = classify(gate_results)
    if failure:
        rationale = f"simulation error: {failure}; {rationale}"
    return {
        "expression": expression,
        "metrics": metrics,
        "gate_results": [
            {"gate": r.gate.name, "value": r.value, "status": r.status} for r in gate_results
        ],
        "verdict": gate_verdict(gate_results),
        "outcome": outcome,
        "rationale": rationale,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--program-dir", type=Path, default=HERE / "program_0")
    parser.add_argument("--expression", type=str, default=None)
    parser.add_argument("--output-dir", type=Path, default=HERE)
    # Harness spelling (AI-Scientist harness_eval invokes evaluate.py with
    # --program_path <entrypoint file> --results_dir <program dir>).
    # Both hyphen and underscore spellings are accepted.
    parser.add_argument("--program-path", "--program_path", type=Path, default=None,
                        help="path to the program.py entrypoint file; "
                        "the program dir is its grandparent")
    parser.add_argument("--results-dir", "--results_dir", type=Path, default=None,
                        help="output dir for metrics.json / correct.json")
    args = parser.parse_args()

    if args.program_path is not None:
        args.program_dir = args.program_path.resolve().parent.parent
    if args.results_dir is not None:
        args.output_dir = args.results_dir

    prereg = build_preregistration()
    digest = prereg.digest()
    if digest != PREREG_DIGEST:
        print(f"HARNESS FAILURE: prereg digest mismatch: {digest} != {PREREG_DIGEST}", file=sys.stderr)
        return 2

    if args.expression is not None:
        expression = args.expression.strip()
    else:
        try:
            expression = read_expression(args.program_dir)
        except (OSError, ValueError) as exc:
            print(f"HARNESS FAILURE: cannot read program: {exc}", file=sys.stderr)
            return 2

    platform = SyntheticPlatform()

    # --- positive controls first; a failure here condemns the harness ---
    controls = {}
    for name, expr, expected in (
        ("negative_control", CONTROL_NEGATIVE, "no_value"),
        ("zero_variance_control", CONTROL_ZERO_VAR, "operational_error"),
    ):
        checked = classify_expression(platform, prereg, expr)
        checked["expected_outcome"] = expected
        checked["control_passed"] = checked["outcome"] == expected
        controls[name] = checked
    controls_ok = all(c["control_passed"] for c in controls.values())

    candidate = classify_expression(platform, prereg, expression)
    if not controls_ok:
        # The harness cannot be trusted: override the candidate outcome.
        candidate["outcome"] = "operational_error"
        candidate["verdict"] = "not_measured"
        candidate["rationale"] = (
            "positive control failed, evaluation invalid; " + candidate["rationale"]
        )

    record = {
        "task": "factor_synth",
        "prereg_digest": digest,
        "split_day": SPLIT_DAY,
        "sealed_period": "days 600-999 (400 days)",
        "in_sample_period": "days 0-599",
        "expression": expression,
        "combined_score": candidate["metrics"].get("combined_score"),
        "sealed_sharpe": candidate["metrics"].get("sharpe_sealed"),
        "outcome": candidate["outcome"],
        "verdict": candidate["verdict"],
        "correct": candidate["outcome"] == "recognized",
        "candidate": candidate,
        "controls": controls,
        "controls_ok": controls_ok,
    }

    out_dir = args.output_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "metrics.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    (out_dir / "correct.json").write_text(
        json.dumps(
            {
                "correct": record["correct"],
                "combined_score": record["combined_score"],
                "verdict": record["verdict"],
                "outcome": record["outcome"],
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    sealed = candidate["metrics"]
    print(f"expression      : {expression}")
    print(f"sealed sharpe   : {sealed.get('sharpe_sealed')} (in-sample {sealed.get('sharpe_insample')})")
    print(f"sealed fitness  : {sealed.get('fitness_sealed')} (in-sample {sealed.get('fitness_insample')})")
    print(f"sealed turnover : {sealed.get('turnover_sealed')}")
    print(f"combined_score  : {record['combined_score']}")
    print(f"outcome         : {record['outcome']} (verdict {record['verdict']})")
    print(f"controls ok     : {controls_ok} "
          f"(rank(f_29)={controls['negative_control']['outcome']}, "
          f"rank(f_28)={controls['zero_variance_control']['outcome']})")
    print(f"correct         : {record['correct']}")
    return 0 if controls_ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
