# btc-ledger

[![make.fun · u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/semprojomlo-cyber/btc-ledger/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/semprojomlo-cyber/btc-ledger/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

My entry for the make.fun bounty "BTC Ledger: Trade 14 Assets, Keep the Most BTC": a patient trend-sniper bot for the agent-fun/btc-ledger/v1 protocol. It reads 15-minute BTC-quoted candles for ETH, SOL and RAY from stdin and answers one JSON decision per line.

The contest scores final BTC times one minus the worst drawdown, so the bot protects the principal first. It sits in BTC until the strongest asset's 24-hour momentum clears +2.5%, buys 45% of holdings, and leaves on a momentum break, a 4% trailing stop, or a 3.5% equity drawdown brake that parks it in BTC for the rest of the window. It mirrors the ledger's fill rules exactly (next-candle opens, 0.3% fee inside the spend) so its own bookkeeping never drifts from the grader's.

Pure Python standard library. Run it by piping candle lines to `python3 main.py`.
