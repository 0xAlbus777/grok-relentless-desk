"""Replay a window on real prices, in UTC.

python replay.py --start 2026-12-31T03:30 --end 2026-12-31T10:30 --cash 200

  hindsight  knows the strongest move of each 10 minutes in advance and picks the right side --right of the time.
             Nobody can trade this live. Prints the middle result of 5,000 runs.
  plain      follows the strongest move of the LAST 10 minutes. This is what the rules do without the future.
"""
import argparse, random, statistics, time
from datetime import datetime, timezone
import api
from relentless import strongest, result, comeback


def play(data, levs, first, last, pick):
    """pick(round) -> (name, leverage, side). Returns (multiplier, trades)."""
    cash, back, trades = 1.0, None, []
    for t in range(first, last):
        p = back or pick(t)
        s = data.get(p[0], {}).get(t) if p else None
        if not s:
            back = None
            continue
        r = result(p[1], p[2], s[1] / s[0] - 1)
        cash *= 1 + r
        trades.append((t, *p, s[0], s[1], r, bool(back)))
        back = comeback(*p) if r < 0 and not back else None  # one comeback per loss
    return cash, trades


def moves(data, t):
    return {n: s[t][1] / s[t][0] - 1 for n, s in data.items() if t in s}


def hindsight(data, levs, first, last, right, rnd):
    best = {t: strongest(moves(data, t), levs) for t in range(first, last) if moves(data, t)}

    def pick(t):
        if t in best:
            n, lev, d = best[t]
            return n, lev, d if rnd.random() < right else -d
    return play(data, levs, first, last, pick)


def plain(data, levs, first, last):
    def pick(t):
        m = moves(data, t - 1)
        return strongest(m, levs) if m else None
    return play(data, levs, first, last, pick)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--start", required=True)
    p.add_argument("--end", required=True)
    p.add_argument("--cash", type=float, default=200)
    p.add_argument("--right", type=float, default=0.85)
    a = p.parse_args()
    ms = lambda s: int(datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp() * 1000)
    first, last = ms(a.start) // api.SLOT, ms(a.end) // api.SLOT
    levs, data = api.markets(), {}
    for n in levs:
        data[n] = api.slots(n, (first - 1) * api.SLOT, last * api.SLOT)
        time.sleep(0.15)
    runs = [hindsight(data, levs, first, last, a.right, random.Random(i))[0] for i in range(5000)]
    m, tr = plain(data, levs, first, last)
    print(f"hindsight  ${a.cash:g} -> ${a.cash * statistics.median(runs):,.2f}  ({a.right:.0%} right, middle of 5,000 runs)")
    print(f"plain      ${a.cash:g} -> ${a.cash * m:,.2f}  ({sum(x[6] > 0 for x in tr)} of {len(tr)} trades green)")


if __name__ == "__main__":
    main()
