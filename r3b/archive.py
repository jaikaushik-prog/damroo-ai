"""JSON only. No source rows, symbols or filenames in the archived panels."""
import gzip
import hashlib
import json
import os
from pathlib import Path
import tempfile

from c1b.custody import DOCUMENTS, direct, require
from r2.clock import check_clock

VERSION = "0e71fac59953e9c1d968be37136e996e19ed6c9a"
FILES = ("decisions", "labels")


def digest(path):
    require(path.is_file() and path.stat().st_nlink == 1)
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


class Archive:
    def __init__(self, create=False):
        check_clock()
        root = direct(Path(os.environ["TEMP"]) / "Fortitude-R3B-dev")
        require(not root.is_relative_to(DOCUMENTS))
        root.mkdir(exist_ok=True)
        self.meta = {"version": VERSION}
        if create:
            self.folder = direct(Path(tempfile.mkdtemp(dir=root, prefix="pilot-")))
        else:
            markers = [direct(p) for p in root.glob("pilot-*/complete.json")]
            require(bool(markers))
            latest = max(markers, key=lambda p: p.stat().st_mtime_ns)
            self.folder = latest.parent
            self.meta = json.loads(latest.read_text(encoding="ascii"))
            require(self.meta["version"] == VERSION)

    def file(self, name):
        require(name in FILES)
        return direct(self.folder / (name + ".json.gz"))

    def write(self, name, data):
        path = self.file(name)
        payload = json.dumps(data, separators=(",", ":"), allow_nan=False).encode("ascii")
        with path.open("xb") as out:
            out.write(gzip.compress(payload, compresslevel=2, mtime=0))
        self.meta[name] = digest(path)

    def finish(self):
        require(all(k in self.meta for k in FILES))
        with (self.folder / "complete.json").open("x", encoding="ascii") as out:
            json.dump(self.meta, out)

    def read(self, name):
        path = self.file(name)
        require(digest(path) == self.meta[name])
        return json.loads(gzip.decompress(path.read_bytes()))
