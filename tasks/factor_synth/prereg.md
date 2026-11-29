# Preregistration — factor_synth (FROZEN)

- Status: frozen 2026-11-27. Do not edit the gates below in place. If the
  rule must change, write a new version with a written reason and a new
  digest; the old version stays on record.
- Preregistration digest (SHA-256 over the canonical JSON of the rule,
  computed with `afm_core.prereg.Preregistration.digest()`):
  `4654138397c5814a288ecf2c376046c0c604d67aaaf17e544414303ad00c24ef`
- `evaluate.py` recomputes this digest from the gates it enforces and
  refuses to run if it does not match. The digest is the binding between
  this file and the evaluator.

## Hypothesis

A signal built from a field that leads next-day returns can clear a 2.0
Sharpe and a 2.0 fitness bar at moderate turnover, measured on the sealed
400-day period (days 600–999) only.

## Gates (all on sealed-period metrics)

| gate | metric (sealed) | rule | kind |
|---|---|---|---|
| sharpe_floor | sharpe | >= 2.0 | value |
| fitness_floor | fitness | >= 2.0 | value |
| turnover_cap | turnover | <= 0.80 | value |
| direction | mean_pnl | > 0.0 | direction |

## Decision table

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
    hypothesis="A signal built from a field that leads next-day returns can clear "
               "a 2.0 Sharpe and a 2.0 fitness bar at moderate turnover, measured on "
               "the sealed 400-day period (days 600-999) only.",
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
assert prereg.digest() == "4654138397c5814a288ecf2c376046c0c604d67aaaf17e544414303ad00c24ef"
```

## Known limits of this preregistration

- Synthetic world only: zero transaction costs, no drawdown, no IC, a
  single implanted signal (`f_00 - 0.75 * f_01`), one regime, 1,000 days.
- A pass certifies the pipeline, not a tradeable alpha.
