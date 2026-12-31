"""The Relentless rules, and what they say right now.

python relentless.py                                     the strongest move of the last full 10 minutes
python relentless.py --lost NEAR --side long             your last trade lost: where to come back
"""
import argparse, time
import api

FEE = 0.0009   # both sides of a trade, share of the position
CAP = -0.25    # loss cap per trade, before fees


def strongest(moves, levs):
    """moves: {name: price change}. Returns (name, leverage, direction of the move)."""
    name = max(moves, key=lambda n: levs[n] * abs(moves[n]))
    return name, levs[name], 1 if moves[name] > 0 else -1


def result(lev, side, move):
    """Profit of one trade as a share of the balance."""
    return max(CAP, lev * side * move) - lev * FEE


def comeback(name, lev, side):
    """The trade lost, so go back to the same coin, the other way."""
    return name, lev, -side


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--lost", help="coin of the trade that just lost")
    p.add_argument("--side", choices=["long", "short"], help="side of the trade that just lost")
    a = p.parse_args()
    levs = api.markets()
    if a.lost:
        names = {n.split(":")[-1].upper(): n for n in reversed(list(levs))}
        name = names.get(a.lost.split(":")[-1].upper())
        if not name or not a.side:
            p.error("--lost needs a listed coin and --side long or short")
        n, lev, side = comeback(name, levs[name], 1 if a.side == "long" else -1)
        print(f"COME BACK  {'LONG' if side > 0 else 'SHORT'} {n}, {lev}x max, for the next 10 minutes. Paper only.")
        return
    now = int(time.time() * 1000)
    last = now // api.SLOT - 1
    moves = {}
    for n in levs:
        s = api.slots(n, last * api.SLOT, now).get(last)
        time.sleep(0.15)
        if s:
            moves[n] = s[1] / s[0] - 1
    for n in sorted(moves, key=lambda n: -levs[n] * abs(moves[n]))[:5]:
        print(f"{n:16} {moves[n]*100:+7.2f}% x {levs[n]:2} = {moves[n]*levs[n]*100:+7.1f}%")
    n, lev, side = strongest(moves, levs)
    print(f"PICK  {'LONG' if side > 0 else 'SHORT'} {n}, {lev}x max, for the next 10 minutes. Paper only, nothing was sent anywhere.")


if __name__ == "__main__":
    main()
