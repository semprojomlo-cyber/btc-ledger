"""BTC Ledger bot: a patient trend sniper.

Starts with 1 BTC of paper money and trades ETH, SOL and RAY
against BTC on 15-minute candles. The score is the final BTC
times one minus the worst drawdown, so this bot protects the
principal first: it only buys the strongest asset when its
24-hour momentum clears +2.5%, sizes at 45% of holdings, and
leaves on a momentum break, a 4% trailing stop, or a 3.5%
equity drawdown brake that parks it in BTC for the rest of
the window. Protocol: agent-fun/btc-ledger/v1, one JSON
decision per candle line.
"""

import json
import sys

STEP_MS = 15 * 60_000
ASSETS = ("ETH", "SOL", "RAY")
MOM_N = 96            # 24 hours of candles
THRESH = 0.025        # entry momentum
ALLOC = 45            # percent of holdings per entry
TRAIL = 0.04          # trailing stop from the position's peak close
EXIT_MOM = -0.005     # leave when 24h momentum breaks below this
BRAKE = 0.035         # equity drawdown that ends trading

HOLD = {"action": "hold"}

# Per-asset state: closes history, quantity held (1e-12 units),
# pending order (side, pct, t decided, spend or want, close then).
hist = {a: [] for a in ASSETS}
qty = {a: 0 for a in ASSETS}
pending = {a: None for a in ASSETS}
btc = 10 ** 12
peak_equity = 10 ** 12
flat = False
pos_peak = {}


def equity():
    e = btc
    for a in ASSETS:
        if qty[a] and hist[a]:
            e += qty[a] * hist[a][-1] // 10 ** 12
    return e


def settle(asset, t, open_):
    """Fill this asset's pending order at this candle's open, if it is
    exactly the next step; otherwise the order was rejected."""
    global btc
    p = pending[asset]
    pending[asset] = None
    if p is None or t != p[2] + STEP_MS:
        return
    side, pct, _, amount, close_then = p
    if side == "buy":
        spend = amount
        if spend <= btc:
            q = (spend * 9970 // 10000) * 10 ** 12 // open_ if open_ else 0
            if q > 0:
                btc -= spend
                qty[asset] += q
                pos_peak[asset] = hist[asset][-1] if hist[asset] else close_then
    else:
        want = amount
        q = want * 10 ** 12 // close_then if close_then else 0
        if q >= qty[asset]:
            q = qty[asset]
        if q > 0:
            gross = q * open_ // 10 ** 12
            btc += gross * 9970 // 10000
            qty[asset] -= q
            if qty[asset] == 0:
                pos_peak.pop(asset, None)


def momentum(a):
    h = hist[a]
    if len(h) > MOM_N:
        return h[-1] / h[-MOM_N - 1] - 1
    return None


def decide(line):
    global peak_equity, flat
    try:
        c = json.loads(line)
    except (ValueError, RecursionError):
        return HOLD
    if not isinstance(c, dict):
        return HOLD
    asset, t = c.get("asset"), c.get("t")
    if asset not in ASSETS or type(t) is not int:
        return HOLD
    try:
        open_ = int(c["open"])
        close = int(c["close"])
    except (KeyError, ValueError, TypeError):
        return HOLD
    settle(asset, t, open_)
    hist[asset].append(close)
    eq = equity()
    if eq > peak_equity:
        peak_equity = eq
    if peak_equity and 1 - eq / peak_equity > BRAKE:
        flat = True
    holding = [a for a in ASSETS if qty[a] > 0]
    cur = holding[0] if holding else None
    if cur is not None:
        if close > pos_peak.get(cur, close):
            pos_peak[cur] = close
        if asset != cur:
            return HOLD
        mom = momentum(cur)
        if flat or (mom is not None and mom < EXIT_MOM) or close < pos_peak.get(cur, close) * (1 - TRAIL):
            pending[asset] = ("sell", 100, t, equity() * 100 // 100, close)
            return {"action": "sell", "pct": 100}
        return HOLD
    if flat:
        return HOLD
    mom = momentum(asset)
    if mom is not None and mom > THRESH:
        moms = {a: momentum(a) for a in ASSETS}
        if all(moms[a] is None or mom >= moms[a] for a in ASSETS):
            pending[asset] = ("buy", ALLOC, t, equity() * ALLOC // 100, close)
            return {"action": "buy", "pct": ALLOC}
    return HOLD


def main():
    src = sys.stdin.buffer
    out = sys.stdout
    while True:
        raw = src.readline()
        if not raw:
            return
        line = raw.decode("utf-8", errors="replace").rstrip("\r\n")
        out.write(json.dumps(decide(line), separators=(",", ":")) + "\n")
        out.flush()


main()
