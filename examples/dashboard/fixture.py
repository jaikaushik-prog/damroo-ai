"""Three synthetic C2B inputs. The CLI emits one JSON object and no results."""
import argparse
import json


DATES = ("2001-01-05", "2001-01-08", "2001-01-09", "2001-01-10",
         "2001-01-11", "2001-01-12", "2001-01-15")
CASES = ("01", "02", "03")


def stock(key, momentum, factors):
    return {"id": key, "prior": True, "eligible": True, "missing": [],
            "momentum": momentum, **factors, "signal_close": 100,
            "atr": "2.50", "traded_value": 18_360_000}


def universe():
    # Give each candidate a distinct observed value on each fictional scale.
    # Only raw inputs are transmitted. C2B applies its own screen and ranks.
    scales = {
        "f1": (11, 10, [(10 + 4*i) / 1000 for i in range(21)]),
        "f2": (3, 16, [(-140 + 5*i) / 100 for i in range(21)]),
        "f3": (8, 13, [(i - 10) / 50 for i in range(21)]),
        "f4": (15, 9, [(i - 10) / 1000 for i in range(21)]),
    }
    a, b, peers = {}, {}, [{} for _ in range(19)]
    for factor, (i, j, levels) in scales.items():
        a[factor], b[factor] = levels[i], levels[j]
        remaining = [v for n, v in enumerate(levels) if n not in (i, j)]
        if factor == "f4":
            remaining = remaining[:10][::-1] + remaining[10:][::-1]
        for row, value in zip(peers, remaining, strict=True):
            row[factor] = value

    rows = [stock("A", .12, a), stock("B", .12, b)]
    for n, factors in enumerate(peers, 1):
        raw = n / 100 if n <= 10 else (n + 2) / 100
        rows.append(stock(f"X{n:02d}", raw, factors))
    # All 49 additional names are eligible, with nonpositive F1.
    for n in range(20, 69):
        other = {"f1": -n / 1000, "f2": -2, "f3": -.3, "f4": -.02}
        rows.append(stock(f"X{n:02d}", -n / 1000, other))
    return rows


def scenario(case):
    if case not in CASES:
        raise ValueError("expected 01, 02 or 03")
    stocks = universe()
    admit = case != "03"
    sessions = []
    for t, day in enumerate(DATES):
        marks = {row["id"]: 100 for row in stocks}
        marks["B"] = 100 + min(t, 5)
        prints = []
        if t:
            for row in stocks:
                name = row["id"]
                price = 100 if name != "B" else 100 + t - 1
                if case == "02" and t == 3 and name == "B":
                    # Only this opening quote changes. Subsequent recovery is
                    # deliberately identical, even if the position has exited.
                    price = 92
                prints.append({"symbol": name, "instant": "09:15", "open": price, "tradable": True})
        sessions.append({"date": day, "prints": prints, "marks": marks})
    return {"schema": "fortitude.c2b.scenario.v1", "source": "synthetic",
            "calendar": list(DATES), "block": {"start": DATES[1], "end": DATES[-1]},
            "sessions": sessions, "panels": [
                {"date": DATES[0], "market_available": True, "f5": admit,
                 "simple": admit, "stocks": stocks}
            ]}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("--case", choices=CASES, required=True)
    print(json.dumps(scenario(cli.parse_args().case), sort_keys=True, separators=(",", ":")))
