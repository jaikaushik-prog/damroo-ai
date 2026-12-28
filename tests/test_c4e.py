"""Release accounting, code coverage and feature parity on invented inputs only."""
from copy import deepcopy
from datetime import date, timedelta
import json
import subprocess
import sys
from types import SimpleNamespace
import unittest

from c1b.custody import BoundaryError
from examples.c4e.parity import compare
from fortitude.c4a.contract import ROOT, Session
from fortitude.c4a.formation import select
from fortitude.c4b.engine import Window
from fortitude.c4b.report import unobserved_sessions


# Run in a fresh interpreter so the test runner's imports cannot change the set.
CHECK_MODULES = """import sys, json
from pathlib import Path
from importlib import import_module
pkg = sys.argv[1]
root = Path.cwd()
for f in (root/"fortitude"/pkg).glob("*.py"):
    if f.stem != "__init__":
        import_module("fortitude."+pkg+"."+f.stem)
import fortitude.c3b.guarded
from fortitude.c4b.adapter import engine_files
a = import_module("fortitude."+pkg+".adapter")
bound = set(engine_files())
if pkg=="c4c":
    from fortitude.c4c.core import REFERENCE
    bound.update(REFERENCE)
    bound.update(a.CODE)
a.preflight()
modules = {Path(m.__file__).resolve() for m in list(sys.modules.values()) if getattr(m, "__file__", None)}
loaded = {f.relative_to(root).as_posix() for f in modules if f.is_relative_to(root)}
print(json.dumps(sorted(loaded - bound)))"""


class Readiness(unittest.TestCase):
    def test_import_coverage(self):
        exempt = ["fortitude/c4b/approvals.py"]
        for pkg in ("c4b", "c4c"):
            if pkg == "c4c":
                exempt.append("fortitude/c4c/approvals.py")
            output = subprocess.check_output([sys.executable, "-B", "-c", CHECK_MODULES, pkg],
                                             cwd=ROOT)
            self.assertEqual(json.loads(output), exempt)

    def test_unobserved_uses_record_presence_at_each_side_of_the_seam(self):
        start = date(2001, 1, 1)
        window = Window("alpha", 2, tuple(Session(start+timedelta(days=i)) for i in range(6)))
        panel = [SimpleNamespace(seen=bytearray(mask), positive=[0]*6, bars={})
                 for mask in ([1, 0, 0, 0, 1, 0], [0, 0, 0, 1, 0, 0])]
        result = unobserved_sessions(window, panel, {"source": "synthetic"})
        self.assertEqual(result, dict(history_unobserved=["2001-01-02"],
                                      target_unobserved=["2001-01-03", "2001-01-06"]))
        panel[0].seen.clear()
        with self.assertRaises(BoundaryError):
            unobserved_sessions(window, panel, {"source": "synthetic"})
        panel[1].seen.clear()
        self.assertEqual(unobserved_sessions(window, panel, {"source": "synthetic"}),
                         dict(history_unobserved=None, target_unobserved=None))
        with self.assertRaises(BoundaryError):
            unobserved_sessions(window, panel, {"source": "historical"})

    def test_exact_feature_comparison_and_order(self):
        # Sparse manifest keys translate to dense archive indices, in order.
        ids = {2*j+1: j for j in range(60)}
        records = [[j, 60, 7, 8, 9, 10, 11, .8, None] for j in ids]
        frames = {379: dict(stocks=records, pool=60, gate="ADMIT")}
        choices = select(records, "60")
        choices["BH10"] = tuple(list(ids)[:10])
        plans = {q: {379: dict(choices)} for q in ("60", "58")}
        picks = dict.fromkeys(("F", "B", "M", "134", "124", "123"), list(range(10)))
        policy = dict(mask=list(range(60)), short=list(range(18)),
                      raw_short=list(range(18)), picks=picks)
        ref = [dict(i=379, pool=60, gate="ADMIT", stocks=[[ids[j], *v] for j, *v in records],
                    policies={"60": policy, "58": policy})]
        window = SimpleNamespace(signals=(379,), owns=lambda i: True)
        matched = compare(window, frames, plans, ref, ids)
        self.assertEqual((matched["rows"], matched["c4c_lists"]), (60, 10))
        for key, wrong in (("pool", 61), ("gate", "INSUFFICIENT_HISTORY")):
            with self.assertRaisesRegex(ValueError, key):
                compare(window, frames, plans, [dict(ref[0], **{key: wrong})], ids)
        altered = deepcopy(ref)
        altered[0]["stocks"][2][5] = 10.00001
        with self.assertRaisesRegex(ValueError, "ordered_stock_rows"):
            compare(window, frames, plans, altered, ids)
        plans["58"][379]["U"] = tuple(reversed(choices["U"]))
        with self.assertRaisesRegex(ValueError, "c4b_selection"):
            compare(window, frames, plans, ref, ids)
