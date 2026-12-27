"""Print an invented exchange calendar, factor table and tape. No files read."""
from datetime import date, timedelta
import json


def fixture():
    days = []
    day = date(2000, 12, 29)
    while len(days) < 33:
        if day.weekday() < 5:
            days.append(day.isoformat())
        day += timedelta(days=1)
    panels, sessions = [], []
    for t, day in enumerate(days[:32]):
        marks, bars, rows = {}, [], []
        for i in range(101):
            s = f"X{i:03d}"
            level = 100 if t <= 5 else 100 + ((i // 10 + t // 6 - 1) % 3)
            opening = 93 if (i, t) == (0, 3) else level
            marks[s] = level
            if t:
                bars.append({"symbol": s, "instant": "09:15", "open": opening, "tradable": True})
            if t % 5 == 0:
                # Scores are fixed inventions independent of future prints.
                j = (i + (0 if t <= 5 else t)) % 100
                rows.append({"id": s, "prior": i < 100, "eligible": True, "missing": [],
                             "momentum": j + 1, "f1": (4 if t == 15 else 70) - j,
                             "f2": j - 100, "f3": j, "f4": j // 2,
                             "signal_close": level, "atr": 2, "traded_value": 10_200_000})
        sessions.append({"date": day, "marks": marks, "prints": bars})
        if rows:
            panels.append({"date": day, "market_available": True, "f5": t != 10,
                           "simple": t != 20, "stocks": rows})
    return {"schema": "fortitude.c2b.scenario.v1", "source": "synthetic", "calendar": days,
            "block": {"start": days[1], "end": days[31]}, "sessions": sessions, "panels": panels}


if __name__ == "__main__":
    print(json.dumps(fixture(), separators=(",", ":")))
