"""One synthetic close in, one audit trace out. Standard input/output only."""
from dataclasses import asdict
from decimal import Decimal
from fractions import Fraction
import json
import sys

from .features import Day, simple_history
from .hmm import Candidate, choose_month
from .policy import decide


def evaluate(data):
    if data["schema"] != "fortitude.r3a.input.v1" or data["source"] != "synthetic":
        raise ValueError("expected a synthetic R3A snapshot")
    day = Day(**data["today"])
    market = day.market(data["prior_members"])
    history = simple_history(data["prior_regular_rv"])
    month = choose_month(Candidate(**item) for item in data.get("candidates", []))
    posteriors = {int(k): v for k, v in data.get("stress_by_seed", {}).items()}
    gates = decide(market, history, month, posteriors)
    try:
        v1 = gates.v1_flags()
    except ValueError:
        v1 = None
    return dict(schema="fortitude.r3a.output.v1", source="synthetic",
                market=dict(rv=market.rv, vector=market.vector, gaps=market.gaps,
                            sample=asdict(market.sample), share=market.sample.share),
                history=asdict(history), month=asdict(month), gates=asdict(gates),
                c2b_v1=v1, proposed_panel_flags=gates.panel_flags())


def display(value):
    """Canonicalize only the two floating diagnostics, after all decisions."""
    if isinstance(value, float):
        return float(format(value, ".14g"))
    if isinstance(value, dict):
        return {k: display(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [display(x) for x in value]
    return value


def encode(value):
    if isinstance(value, Fraction):
        return str(value)
    raise TypeError("invalid output type")


def main():
    try:
        if len(sys.argv) != 1:
            raise ValueError("standard input only")
        data = json.load(sys.stdin, parse_float=Decimal)
        print(json.dumps(display(evaluate(data)), default=encode, allow_nan=False,
                         indent=2, sort_keys=True))
    except (ValueError, KeyError, TypeError, AttributeError, ArithmeticError) as exc:
        sys.exit(f"Invalid R3A synthetic snapshot ({type(exc).__name__})")


if __name__ == "__main__":
    main()
