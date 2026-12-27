"""Check supplied synthetic evidence and probabilities. No estimation."""
from dataclasses import dataclass
from fractions import Fraction

from .features import number

SEEDS = (11, 23, 47)
FLOOR = Fraction(1, 1_000_000)


def probability(value):
    p = number(value)
    if p is None or not 0 <= p <= 1:
        raise ValueError("invalid probability")
    return p


def forecast(stress_p, calm_to_stress, stress_to_stress):
    """AS4. Form the complement AFTER conversion to exact decimal fractions."""
    p, a, b = map(probability, (stress_p, calm_to_stress, stress_to_stress))
    return (1 - p) * a + p * b


def hmm_blocks(q):
    return probability(q) >= Fraction(3, 5)


def _distribution(row):
    pair = tuple(map(probability, row))
    if len(pair) != 2 or sum(pair) != 1:
        raise ValueError("expected two probabilities summing to one")
    return pair


def _transition(matrix):
    if len(matrix) != 2:
        raise ValueError("expected two transition rows")
    return tuple(map(_distribution, matrix))


def filter_step(previous, transition, emission=None):
    """One supplied likelihood update. None advances one missing live step."""
    p = _distribution(previous)
    t = _transition(transition)
    b = (1, 1) if emission is None else tuple(map(number, emission))
    if len(b) != 2 or any(x is None or x < 0 for x in b):
        raise ValueError("invalid emission likelihoods")
    weights = [b[j] * (p[0] * t[0][j] + p[1] * t[1][j]) for j in range(2)]
    total = sum(weights)
    if not total:
        raise ValueError("zero evidence")
    return tuple(x / total for x in weights)


def variances_ok(values):
    """AS2 applies component by component before any rounding or flooring."""
    xs = tuple(map(number, values))
    return bool(xs) and all(x is not None and x >= FLOOR for x in xs)


def stress_index(mean_log_rv_z):
    """Means are expressed in training standard deviations of log RV."""
    a, b = map(number, mean_log_rv_z)
    if a is None or b is None or abs(a - b) < 1:
        return None
    return int(b > a)


def episodes(training_stress):
    """Filtered stress p in live order. A missing vector contributes None."""
    count = run = calm = 0
    for item in training_stress:
        if item is None:
            run = 0
        elif probability(item) <= Fraction(1, 2):
            run = 0
            calm += 1
        else:
            run += 1
            if run == 3:
                if not count or calm >= 5:
                    count += 1
                # Also restart separation when this run merges.
                calm = 0
    return count


@dataclass(frozen=True)
class Candidate:
    """Prior month-start evidence only, with gaps explicit in training_stress."""
    seed: int
    converged: bool
    log_likelihood: object
    mean_log_rv_z: list
    variances: list
    transition: list
    training_stress: list


@dataclass(frozen=True)
class Eligible:
    seed: int
    stress_index: int
    calm_to_stress: Fraction
    stress_to_stress: Fraction
    observations: int
    spells: int


@dataclass(frozen=True)
class Month:
    selected: Eligible | None
    rejected: dict


def _check(candidate):
    if candidate.converged is not True:
        return None, "NOT_CONVERGED"
    if number(candidate.log_likelihood) is None:
        return None, "INVALID_LIKELIHOOD"
    p = candidate.training_stress
    observed = sum(x is not None for x in p)
    if len(p) > 504 or observed < 252:
        return None, "TRAINING_SUPPORT"
    v = candidate.variances
    if len(v) != 2 or any(len(row) != 3 or not variances_ok(row) for row in v):
        return None, "INVALID_VARIANCE"
    j = stress_index(candidate.mean_log_rv_z)
    if j is None:
        return None, "INSUFFICIENT_SEPARATION"
    runs = episodes(p)
    if runs < 3:
        return None, "INSUFFICIENT_EPISODES"
    t = _transition(candidate.transition)
    return Eligible(candidate.seed, j, t[1-j][j], t[j][j], observed, runs), None


def choose_month(candidates=()):
    """Freeze the best eligible seed before considering current probabilities."""
    supplied = {}
    for candidate in candidates:
        k = candidate.seed
        if type(k) is not int or k not in SEEDS or k in supplied:
            raise ValueError("unexpected or duplicate seed")
        supplied[k] = candidate
    rejected, eligible = {}, []
    windows = set()
    for k in SEEDS:
        if k not in supplied:
            rejected[k] = "NOT_SUPPLIED"
            continue
        item = supplied[k]
        try:
            model, reason = _check(item)
        except (TypeError, ValueError):
            model, reason = None, "INVALID_EVIDENCE"
        if reason:
            rejected[k] = reason
            continue
        windows.add(tuple(x is not None for x in item.training_stress))
        eligible.append((number(item.log_likelihood), model))
    if len(windows) > 1:
        return Month(None, {k: rejected.get(k, "INCOMPARABLE_WINDOWS") for k in SEEDS})
    # SEEDS order resolves a training-likelihood tie deterministically.
    selected = max(eligible, key=lambda pair: pair[0])[1] if eligible else None
    return Month(selected, rejected)
