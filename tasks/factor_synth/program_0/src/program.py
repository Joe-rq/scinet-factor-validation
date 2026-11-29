"""Baseline program for factor_synth: the known-positive expression.

The evaluator reads EXPRESSION from this file. Keep the language tiny:
terms joined by '+'/'-', each term a field f_00..f_29 or rank(f_XX).
"""

EXPRESSION = "rank(f_00)"


def main() -> None:
    print(EXPRESSION)


if __name__ == "__main__":
    main()
