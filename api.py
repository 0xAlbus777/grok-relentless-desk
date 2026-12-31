"""Read-only access to the public Hyperliquid info API. No keys, no orders."""
import json, time, urllib.request

URL = "https://api.hyperliquid.xyz/info"
SLOT = 600_000  # one round: 10 minutes in ms


def info(body, tries=5):
    req = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.load(r)
        except OSError:
            if i == tries - 1:
                raise
            time.sleep(2 * (i + 1))


def markets(limit=100):
    """{name: max leverage} for the biggest markets by 24h volume, crypto plus stocks (dex 'xyz')."""
    out = []
    for dex in ("", "xyz"):
        meta, ctx = info({"type": "metaAndAssetCtxs", "dex": dex})
        for u, c in zip(meta["universe"], ctx):
            if not u.get("isDelisted"):
                out.append((float(c["dayNtlVlm"]), u["name"], u["maxLeverage"]))
    out.sort(reverse=True)
    return {name: lev for _, name, lev in out[:limit]}


def slots(coin, start_ms, end_ms):
    """{round number: (open, close)} built from two 5-minute candles. Round number = time // 10 minutes."""
    rows = info({"type": "candleSnapshot", "req": {"coin": coin, "interval": "5m", "startTime": start_ms, "endTime": end_ms}})
    by = {r["t"]: r for r in rows}
    out = {}
    for t, r in by.items():
        if t % SLOT == 0 and t + SLOT // 2 in by:
            out[t // SLOT] = (float(r["o"]), float(by[t + SLOT // 2]["c"]))
    return out


def fills(wallet, start_ms):
    """Every fill of a public wallet since start_ms. The API returns 2,000 at a time."""
    out = []
    while True:
        page = info({"type": "userFillsByTime", "user": wallet, "startTime": start_ms, "aggregateByTime": True})
        out += page
        if len(page) < 2000:
            return out
        start_ms = page[-1]["time"] + 1
