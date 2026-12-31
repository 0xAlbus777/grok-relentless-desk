"""python test_desk.py, works offline."""
import csv, random
import replay, teacher
from relentless import strongest, result, comeback

# the pick is move x leverage, not the biggest move
assert strongest({"BTC": -0.004, "BANANA": 0.05}, {"BTC": 40, "BANANA": 3}) == ("BTC", 40, -1)
assert abs(result(10, -1, 26.459 / 27.95 - 1) - 0.52445) < 1e-5
assert result(10, 1, -0.5) == -0.25 - 0.009  # loss cap, then fees
assert comeback("NEAR", 10, 1) == ("NEAR", 10, -1)

# the published trades follow the rules and compound to the published number
rows = list(csv.DictReader(open("trades_2026-12-31.csv")))
cash, lost = 200.0, None
for r in rows:
    side = 1 if r["side"] == "long" else -1
    assert (r["comeback"] == "yes") == bool(lost)
    if lost:
        assert (r["market"], side) == lost
    x = result(int(r["leverage"]), side, float(r["exit"]) / float(r["entry"]) - 1)
    cash *= 1 + x
    lost = (r["market"], -side) if x < 0 and not lost else None
assert len(rows) == 42 and sum(float(r["result_pct"]) > 0 for r in rows) == 36
assert abs(cash - 11401.80) < 0.01, cash

# plain mode never looks ahead: it can only follow the round before
data, levs = {"A": {0: (100, 102), 1: (102, 101), 2: (101, 100)}}, {"A": 5}
m, tr = replay.plain(data, levs, 1, 3)
assert [(t[3], t[7]) for t in tr] == [(1, False), (-1, True)]
assert replay.hindsight(data, levs, 0, 3, 1.0, random.Random(1))[0] > m

day = teacher.by_day([{"time": 0, "closedPnl": "5"}, {"time": 1, "closedPnl": "-2"}, {"time": 2, "closedPnl": "0.0"}])
assert day == {"1970-01-01": [2, 1, 3.0]}
print("all good")
