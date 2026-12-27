"""Synthetic, disposable sources. Tests never inspect sealed outputs."""
import hashlib
import io
import tempfile
import unittest
from pathlib import Path
from c1b import custody as c
from c1b.observe import extract


class CustodyTests(unittest.TestCase):
    def test_sentinel_isolation_and_opaque_copy(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            source, vault = path / "DEMO.csv", path / "custody"
            c.make_vault(vault)
            with self.assertRaises(FileExistsError):
                c.make_vault(vault)
            header = c.HEADER + b"\n"
            valid = b"2021-12-31 15:25:00+05:30,1,1,1,1,7\n"
            sentinels = (b"2022-01-01 09:15:00+05:30,\xffNEVER_DECODE\n"
                         b"2023-12-31 15:25:00+05:30,TRAP_A\n"
                         b"2024-01-01 09:15:00+05:30,TRAP_B\n"
                         b"2025-08-26 15:25:00+05:30,TRAP_C\n")
            source.write_bytes(header + valid + sentinels)
            entry = c.route_file((source, vault))
            self.assertEqual(entry["counts"], dict(development=1, validation=2, reserved=2))
            self.assertEqual(entry["sha256"]["source"], hashlib.sha256(header + valid + sentinels).hexdigest())
            self.assertEqual(entry["sha256"]["development"], hashlib.sha256(header + valid).hexdigest())
            job = (vault / "development/DEMO.csv", 1, entry["sha256"]["development"])
            cache = [tuple(map(float, raw.split(b","))) for _, raw in c.development(job)]
            self.assertEqual(cache, [(1, 1, 1, 1, 7)])
            result = extract(job)
            self.assertEqual(list(result["days"]), ["2021-12-31"])
            self.assertEqual(result["counts"], {"rows": 1})
            self.assertNotIn("TRAP", repr(result))
            for injected in sentinels.splitlines(keepends=True):
                calls = []
                with self.assertRaises(c.BoundaryError):
                    for _, data in c.guarded(io.BytesIO(header + injected)):
                        calls.append(data)
                self.assertEqual(calls, [])
            with self.assertRaises(c.BoundaryError):
                list(c.development((job[0], 1, "wrong")))

    def test_bad_timestamps_fail_closed(self):
        for stamp in [b"2021-01-02", b"2021-01-02 09:15:00+00:00", b"2021-02-29 09:15:00+05:30",
                      b"01/01/2021 09:15:00+05:30", b"2021-12-31 09:15:00+05:300"]:
            with self.assertRaises((ValueError, c.BoundaryError)):
                c.stamp_of(stamp + b",ignored")
        for day in ("2015-02-01", "2025-08-27", "2026-01-02"):
            with self.assertRaises(c.BoundaryError):
                c.block(c.date.fromisoformat(day))
        self.assertEqual(c.block(c.START), "development")
        self.assertEqual(c.block(c.END), "development")
