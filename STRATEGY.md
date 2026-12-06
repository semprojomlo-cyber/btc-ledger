# Strategy — BTC Ledger bot

## What decides a trade

The bot watches the three tradable assets (ETH, SOL, RAY, all quoted
in BTC) on 15-minute candles and computes, for each, its 24-hour
momentum: the latest close divided by the close 96 candles earlier,
minus one. It holds at most one asset at a time.

**Entry.** When the bot is flat in BTC, it buys the asset whose
24-hour momentum is the strongest of the three, but only if that
momentum is above +2.5% — a full day of sustained strength, not a
single green candle. The buy is 45% of total holdings (the rules
require every trade to be at least 20% of holdings).

**Exit.** A position is sold in full when any of these fires:

- its 24-hour momentum falls below -0.5%,
- its close falls 4% below the highest close since entry
  (a trailing stop), or
- the equity brake below trips.

**The brake.** The bot tracks its equity peak. If the marked-to-market
equity ever falls more than 3.5% below that peak, it sells everything
and stays in BTC for the rest of the window.

## Why it is built this way

The score is the final BTC multiplied by one minus the worst
drawdown, so a single deep dip permanently taxes everything the bot
earns afterwards. Fees of 0.3% per trade also punish churn: in a
choppy three-day window, an always-active bot can trade hundreds of
times and bleed out on fees and whipsaws. This bot therefore trades
rarely and only on a confirmed day-long trend, keeps almost half the
stack in BTC even while positioned, and treats the drawdown brake as
the most important rule: capital preservation first, trend capture
second.

## Bookkeeping

The bot mirrors the ledger's own arithmetic so its internal state
never drifts from the grader's: an order decided on one candle fills
at the next candle's open (and only if that candle is exactly one
15-minute step later), a buy's fee comes out of its spend, a sell's
proceeds are net of the 0.3% fee, and positions are marked at the
latest closes. On the kit's practice window (1–4 December) this
strategy finishes at about 0.987 BTC with a worst drawdown of about
1.3% over 8 filled trades, against about 0.81 BTC and a 19% drawdown
for the kit's candle-direction momentum baseline.
