"""AS1 and AS9. Instructions govern new admission only, never exits."""
from dataclasses import dataclass
from fractions import Fraction

from .features import Market, RVHistory, number
from .hmm import Month, forecast, hmm_blocks

ADMIT = "ADMIT"
BLOCK = "DISCRETIONARY_BLOCK"
ABSTAIN = "ABSTAIN"
MISSING = "MISSING_CURRENT_MARKET"
SHORT = "INSUFFICIENT_HISTORY"
FALLBACK = "HMM_UNAVAILABLE_SIMPLE_FALLBACK"


@dataclass(frozen=True)
class Outcome:
    decision: str
    source: str
    missing_reason: str | None = None
    fallback: str | None = None

    @property
    def admission(self):
        return {ADMIT: True, BLOCK: False, ABSTAIN: None}[self.decision]


@dataclass(frozen=True)
class Gates:
    market_available: bool
    f5: Outcome
    simple: Outcome
    ungated: Outcome
    q: Fraction | None = None
    hmm_missing: str | None = None

    def panel_flags(self):
        """Proposal for C2B v2. The companion trace preserves the reasons."""
        return dict(market_available=self.market_available,
                    f5=self.f5.admission, simple=self.simple.admission)

    def v1_flags(self):
        flags = self.panel_flags()
        if self.market_available and None in (flags["f5"], flags["simple"]):
            raise ValueError("C2B v1 cannot represent per-arm abstention")
        return flags


def simple_gate(market: Market, history: RVHistory):
    if market.gaps:
        return Outcome(ABSTAIN, "NONE", MISSING)
    threshold = number(history.threshold)
    if (history.slots != 126 or not 100 <= history.valid <= 126
            or threshold is None or threshold < 0):
        return Outcome(ABSTAIN, "NONE", SHORT)
    veto = number(market.rv) > threshold and number(market.sample.breadth) < Fraction(2, 5)
    return Outcome(BLOCK if veto else ADMIT, "SIMPLE")


def decide(market: Market, history: RVHistory, month: Month | None = None,
           stress_by_seed=None):
    """Pass filtered stress p for today, keyed by seed. No seed reselection."""
    simple = simple_gate(market, history)
    if market.gaps:
        return Gates(False, simple, simple, simple, hmm_missing=MISSING)
    ungated = Outcome(ADMIT, "NONE")
    model = month.selected if month else None
    missing = "NO_ELIGIBLE_SEED"
    if model is not None:
        p = (stress_by_seed or {}).get(model.seed)
        if p is None:
            missing = "MISSING_FILTERED_P"
        else:
            try:
                q = forecast(p, model.calm_to_stress, model.stress_to_stress)
            except ValueError:
                missing = "INVALID_FILTERED_P"
            else:
                f5 = Outcome(BLOCK if hmm_blocks(q) else ADMIT, "HMM")
                return Gates(True, f5, simple, ungated, q)
    f5 = (simple if simple.decision == ABSTAIN else
          Outcome(simple.decision, "SIMPLE", fallback=FALLBACK))
    return Gates(True, f5, simple, ungated, hmm_missing=missing)
