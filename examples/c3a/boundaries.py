"""Run Claude's synthetic boundary cases through C3A and the unchanged R2 clock."""
import json
from pathlib import Path

from fortitude.factors.events import cutoff, excursion, first_shock, log_levels
from r2 import events as binary

FIXTURES = Path(__file__).resolve().parents[2] / "review_tests" / "a3a_fixtures.json"


def compare():
    cases = json.loads(FIXTURES.read_text(encoding="utf-8"))
    inputs = {c["id"]: c["inputs"] for c in cases["cases"]}
    # F3-17 describes its 126-point history in prose.
    history = ["-0.0057"] * 7 + ["-0.0055"] + ["0"] * 118
    shock = inputs["F3-17"]["shock"]
    q = cutoff(history)
    cut = binary.threshold(list(map(float, history)))
    exact = first_shock([shock] + [0] * 22, [q.threshold] * 23, [shock] + [0] * 74)
    original = binary.shock([float(shock)] + [0] * 22, [cut] * 23, [float(shock)] + [0] * 74)
    results = {"F3-17": dict(decimal=str(q.threshold), r2_float=repr(cut),
                             reference=exact.status, r2=original.state)}
    for key in ("F4-14", "F4-15"):
        moves = inputs[key]["moves"]
        levels = log_levels(moves)
        event = excursion(levels)
        floats = list(map(float, moves))
        current = peak = 0.0
        for move in floats:  # Match R2's sequential addition, including its order.
            current += move
            peak = max(peak, current)
        results[key] = dict(decimal=str(levels[-1] - levels[event.a]),
                            r2_float=repr(current - peak), reference=event.status,
                            r2=binary.excursion(floats).state)
    return dict(schema="fortitude.c3a.boundaries.v1", source="synthetic", cases=results)


if __name__ == "__main__":
    print(json.dumps(compare(), sort_keys=True, indent=2))
