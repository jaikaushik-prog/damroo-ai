"""A4G: prepare R5D's calendar review from public dates and row timestamps only.

    python -B review_tests/a4g_signoff.py public
    python -B review_tests/a4g_signoff.py scan   <validation folder> <private release folder> <output folder>
    python -B review_tests/a4g_signoff.py review <private release folder> <output folder>

`public` needs no private data. `scan` and `review` are for an authorised reviewer only. They
decode the first 26 characters of each row, its timestamp, and never the prices or volume. The
remaining bytes pass through the file hash undecoded. Nothing leaves the output folder, which
must be outside the repository. No project engine code is imported. See A4G-signoff.md.
"""
from datetime import date, timedelta
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

import a4d_calendar as a4d
from a4d_calendar import listed

ROOT = Path(__file__).resolve().parents[1]
START, SPLIT = date(2015, 2, 2), date(2022, 1, 1)
HEADER = b"date,open,high,low,close,volume"
STAMP = re.compile(rb"(\d{4}-\d\d-\d\d) (?:[01]\d|2[0-3]):[0-5]\d:[0-5]\d\+05:30,")
STREAMS = 497

# Annual NSE notices, weekday holidays as printed. A star marks a Muhurat session that day.
NOTICES = {
    "CMTR28337": """2015-01-26 Monday  2015-02-17 Tuesday  2015-03-06 Friday  2015-04-02 Thursday
        2015-04-03 Friday  2015-04-14 Tuesday  2015-05-01 Friday  2015-09-17 Thursday
        2015-09-25 Friday  2015-10-02 Friday  2015-10-22 Thursday  2015-11-11 Wednesday*
        2015-11-12 Thursday  2015-11-25 Wednesday  2015-12-25 Friday""",
    "CMTR31297": """2016-01-26 Tuesday  2016-03-07 Monday  2016-03-24 Thursday  2016-03-25 Friday
        2016-04-14 Thursday  2016-04-15 Friday  2016-04-19 Tuesday  2016-07-06 Wednesday
        2016-08-15 Monday  2016-09-05 Monday  2016-09-13 Tuesday  2016-10-11 Tuesday
        2016-10-12 Wednesday  2016-10-30 Sunday*  2016-10-31 Monday  2016-11-14 Monday""",
    "CMTR33746": """2017-01-26 Thursday  2017-02-24 Friday  2017-03-13 Monday  2017-04-04 Tuesday
        2017-04-14 Friday  2017-05-01 Monday  2017-06-26 Monday  2017-08-15 Tuesday
        2017-08-25 Friday  2017-10-02 Monday  2017-10-19 Thursday*  2017-10-20 Friday
        2017-12-25 Monday""",
    "CMTR36475": """2018-01-26 Friday  2018-02-13 Tuesday  2018-03-02 Friday  2018-03-29 Thursday
        2018-03-30 Friday  2018-05-01 Tuesday  2018-08-15 Wednesday  2018-08-22 Wednesday
        2018-09-13 Thursday  2018-09-20 Thursday  2018-10-02 Tuesday  2018-10-18 Thursday
        2018-11-07 Wednesday*  2018-11-08 Thursday  2018-11-23 Friday  2018-12-25 Tuesday""",
    "CMTR39612": """2019-03-04 Monday  2019-03-21 Thursday  2019-04-17 Wednesday  2019-04-19 Friday
        2019-05-01 Wednesday  2019-06-05 Wednesday  2019-08-12 Monday  2019-08-15 Thursday
        2019-09-02 Monday  2019-09-10 Tuesday  2019-10-02 Wednesday  2019-10-08 Tuesday
        2019-10-27 Sunday*  2019-10-28 Monday  2019-11-12 Tuesday  2019-12-25 Wednesday""",
    "CMTR42877": """2020-02-21 Friday  2020-03-10 Tuesday  2020-04-02 Thursday  2020-04-06 Monday
        2020-04-10 Friday  2020-04-14 Tuesday  2020-05-01 Friday  2020-05-25 Monday
        2020-10-02 Friday  2020-11-14 Saturday*  2020-11-16 Monday  2020-11-30 Monday
        2020-12-25 Friday""",
    "CMTR46623": """2021-01-26 Tuesday  2021-03-11 Thursday  2021-03-29 Monday  2021-04-02 Friday
        2021-04-14 Wednesday  2021-04-21 Wednesday  2021-05-13 Thursday  2021-07-21 Wednesday
        2021-08-19 Thursday  2021-09-10 Friday  2021-10-15 Friday  2021-11-04 Thursday*
        2021-11-05 Friday  2021-11-19 Friday"""}
ELECTIONS = {date(2019, 4, 29), date(2019, 10, 21)}          # closed after the annual list
BUDGETS = {date(2015, 2, 28), date(2020, 2, 1)}              # Saturday sessions
# C1C's published list of whole-market gaps in the development data.
C1C_GAPS = """2015-07-21 2015-10-30 2016-01-01 2016-02-08 2016-05-19 2016-12-07 2017-06-27
    2017-10-06 2018-01-15 2018-04-26 2018-11-14 2019-06-04 2019-09-13 2019-12-23 2020-10-21
    2021-05-11 2021-08-20 2021-11-29""".split()
PREDICTED = ["2022-03-10", "2022-09-28", "2023-04-18", "2023-07-28", "2023-11-06"]
DIGESTS = dict(
    history="3e5d9bae33d28bee5a50f6747288db1bc87d68cb792c80f0c00d65e6d4d638a3",
    target="e09fb935979041a83dd6935cbc3f4877d55b4f8c8271e216084845543c8d2b8a",
    history_unobserved="961cf46335e6520cf83d9355e8aaa9086bf107a3afba4961551bcb4a78521bad")


class Stop(Exception):
    """A reason that names no security, path or price."""


def need(ok, why):
    if not ok:
        raise Stop(why)


def digest(value):
    """C4B's convention, which R5D uses: sorted keys, compact ASCII JSON, no newline."""
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def history():
    """The development sessions, from exchange notices alone."""
    named = {d: n for text in NOTICES.values() for d, n in listed(text).items()}
    muhurat = {d for d, n in named.items() if n.endswith("*")}
    closed, out, day = (set(named)-muhurat) | ELECTIONS, [], START
    while day < SPLIT:
        if day in muhurat | BUDGETS or day.weekday() < 5 and day not in closed:
            out.append(day.isoformat())
        day += timedelta(days=1)
    return out


def public():
    """The three review fields that need no private data, checked against fixed digests."""
    fields = dict(history=history(), target=[r[0] for r in a4d.calendar()],
                  history_unobserved=C1C_GAPS)
    for name, dates in fields.items():
        need(digest(dates) == DIGESTS[name], name+" differs from its published digest")
    return fields


def private(path, name=None):
    """A plain local path outside the repository. No links or junctions on the way."""
    path = Path(path).absolute()
    need(".." not in path.parts and (name is None or path.name == name), "unexpected folder")
    need(not path.resolve().is_relative_to(ROOT), "private files must stay outside the repository")
    need(not any(p.is_symlink() or p.is_junction() for p in (path, *path.parents)), "linked path")
    return path


def load(path):
    raw = path.read_bytes()
    return json.loads(raw.decode("utf8")), sha256(raw).hexdigest()


def bound(release):
    """The manifest and calendar named by this exact release record."""
    record, pin = load(release/"release.json")
    inputs = record["inputs"]
    need(inputs["target"] == "validation" and inputs["history"] == ["development"]
         and [p["name"] for p in inputs["parts"]] == ["validation"], "not a validation release")
    part = inputs["parts"][0]
    manifest, m = load(release/"validation.manifest.json")
    clock, c = load(release/"validation.calendar.json")
    need((m, c) == (part["manifest"], part["calendar"]), "manifest or calendar not in the release")
    need(not a4d.reconcile(clock), "calendar differs from the exchange notices")
    return pin, manifest, dict(manifest=m, calendar=c)


def observed(path, rows, want):
    """Dates with at least one row. The same bytes are hashed and read."""
    seen, last, n, check = set(), b"", 0, sha256()
    need(path.is_file() and path.stat().st_nlink == 1, "missing or linked stream")
    with path.open("rb") as stream:
        head = stream.readline()
        need(head.removeprefix(b"\xef\xbb\xbf").rstrip(b"\r\n") == HEADER, "unexpected header")
        check.update(head)
        for line in stream:
            check.update(line)
            stamp = STAMP.match(line)                # nothing after the first comma is decoded
            need(stamp and stamp[0] > last, "malformed or unordered timestamp")
            last = stamp[0]
            seen.add(stamp[1])
            n += 1
    need(n == rows and check.hexdigest() == want, "stream differs from the manifest")
    return {d.decode() for d in seen}


def save(path, value):
    with path.open("x", encoding="ascii", newline="\n") as out:      # never overwrite evidence
        out.write(json.dumps(value, sort_keys=True, indent=1)+"\n")


def scan(folder, release, out):
    folder, release, out = private(folder, "validation"), private(release), private(out)
    target = public()["target"]
    need(not (out/"empty-sessions.json").exists(), "an earlier scan exists")
    _, manifest, files = bound(release)
    need(len(manifest) == len({m[0] for m in manifest}) == STREAMS, "stream count")
    need(all(re.fullmatch(r"[A-Z0-9][A-Z0-9&-]*", m[0]) for m in manifest), "stream name")
    seen = set()
    for key, rows, want in manifest:                 # named files only, no directory listing
        seen |= observed(folder/(key+".csv"), rows, want)
    extra = seen-set(target)
    need(not extra, f"{len(extra)} dates with rows are not exchange sessions")
    empty = [d for d in target if d not in seen]
    save(out/"empty-sessions.json", dict(
        schema="fortitude.a4g.empty.v1", inputs=files, streams=len(manifest),
        sessions=len(target), target_unobserved=empty,
        predicted_but_observed=sorted(set(PREDICTED)-set(empty)),
        not_predicted=sorted(set(empty)-set(PREDICTED))))
    return "Scan saved. Read empty-sessions.json locally and explain every difference it lists."


def review(release, out):
    release, out = private(release), private(out)
    fields = public()
    pin, _, files = bound(release)
    found, _ = load(out/"empty-sessions.json")
    need(found["inputs"] == files, "the scan used other files than this release")
    empty = found["target_unobserved"]
    need(empty == [d for d in fields["target"] if d in set(empty)], "not an ordered session list")
    doc = dict(schema="fortitude.r5d.calendar.v1", block="validation", release_sha256=pin,
               target_unobserved=empty, **fields)
    save(out/"calendar-review.json", doc)
    return "Review saved. Record this digest separately with your name and the time: "+digest(doc)


def main(args):
    if args == ["public"]:
        return "\n".join(f"{k}: {len(v)} dates, sha256 {DIGESTS[k]}" for k, v in public().items())
    if len(args) == 4 and args[0] == "scan":
        return scan(*args[1:])
    if len(args) == 3 and args[0] == "review":
        return review(*args[1:])
    raise Stop("usage: public | scan <validation> <release> <output> | review <release> <output>")


if __name__ == "__main__":
    try:
        print(main(sys.argv[1:]))
    except Stop as why:
        sys.exit(f"Stopped: {why}")
    except (OSError, ValueError, KeyError, TypeError, IndexError) as error:
        sys.exit(f"Stopped: unreadable input ({type(error).__name__})")     # no private detail
