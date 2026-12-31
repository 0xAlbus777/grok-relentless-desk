"""Read any public Hyperliquid wallet day by day: how often it closes green, what it loses, whether it comes back.

python teacher.py 0x84e3c7dedf5f8938cf95ff3e4dce11c7edb6b0d6 --days 7
"""
import argparse, time
from datetime import datetime, timezone
import api


def by_day(fills):
    """{day: [closes, green closes, profit before fees]}, days in UTC."""
    out = {}
    for f in fills:
        pnl = float(f["closedPnl"])
        if pnl:
            d = out.setdefault(datetime.fromtimestamp(f["time"] / 1000, timezone.utc).strftime("%Y-%m-%d"), [0, 0, 0.0])
            d[0] += 1
            d[1] += pnl > 0
            d[2] += pnl
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("wallet")
    p.add_argument("--days", type=int, default=7)
    a = p.parse_args()
    print("day (UTC)    closes  green   profit before fees")
    for day, (n, g, pnl) in sorted(by_day(api.fills(a.wallet, int((time.time() - a.days * 86400) * 1000))).items()):
        print(f"{day}  {n:6}  {g:5}   {pnl:+14,.0f}")
    print("Closed trades only. Open positions and fees are not included.")


if __name__ == "__main__":
    main()
