# Backtest proposal for the theme trading rulebook

22-Dec-2026. Nothing here has been run yet.

## 1. The question to answer
Not "did transformers go up?". We know they did. The questions are:
1. Does the entry rule beat buying the **same stocks on random days** with the same exits?
2. Does adding a **theme** filter improve plain breakouts? Section 7 of the rulebook shows plain breakouts lost money in 2026.
3. Which exit rules help, and which only feel safe?

## 2. The main trap
The brief lists transformers, defence, rail, electronics manufacturing, data centres and Europe+1. **All six are themes we remember because they ran.** A test on these alone will pass whatever the rules are. So:
- **Add six themes that failed or faded:** mapping and geospatial, affordable housing finance, microfinance, agrochemicals, steel pipes and sugar. StockScans theme baskets for the first four were down over 3 years as of 22-Dec-2026 (geospatial -25% a year, microfinance -24%, agrochemicals -15%, affordable housing -4%). Steel pipes were down 11% a year and sugar 19% in one year.
- **Picking failures by hand is also hindsight.** So the cleaner version, if the data allows it, is to run all 46 StockScans theme baskets with no choosing, and use the twelve themes as the detailed case studies. Those baskets hold today's members, so they need the same fix for missing names.
- **Date every theme from documents of that time.** A theme starts when a dated policy, order or jump in filing mentions appears, never when the price moved.
- **Freeze the stock list on that date,** including names that later collapsed, merged or were delisted.
- **Write the lists before looking at returns,** and commit them to the repo so they cannot be changed later.

## 3. Data: the one blocker

| Source | What it gives | Problem |
|---|---|---|
| StockScans (connected) | Weekly closes for 5 years, daily closes for only 3 months | Daily rules cannot be tested. Its terms line says "for reading, not for export". Failed but listed names such as Gensol are there; Dewan Housing, which was delisted, is not |
| Screener chart data | Daily closes and volume | Blocked from this thread. No daily high and low in the file I saw. Listed names only, as far as I can tell |
| NSE and BSE daily price files | Everything, including delisted names | Blocked from this thread |
| **ACE Equity or Bloomberg export** | Everything needed, adjusted for splits | Needs you or your team to pull it |

**What to export:** all NSE main-board stocks, **including delisted ones**, January 2017 to December 2026, daily: date, symbol, ISIN, open, high, low, close adjusted for splits and bonuses, volume, traded value, market cap, and price band if available. Plus the Nifty Smallcap 250 and Nifty 500. If the full market is too large, take every stock that was ever between Rs. 1,000 crore and Rs. 50,000 crore.

## 4. Four tests, in order

| Test | What is traded | What it tells us |
|---|---|---|
| 1. Control | Same stocks, random entry days, same exits, repeated 1,000 times | The bar to beat |
| 2. Breakouts only | Route B on every eligible stock, no theme | Whether the signal has value |
| 3. Breakouts in themes | Route B only on the frozen theme lists | Whether **our** work adds value |
| 4. Exits one by one | Test 3 with each exit switched off in turn | Which exits earn their place |

**Route A (early entry) cannot be backtested honestly.** We have no base values written at the time, and making them now would use hindsight. It can only be tested forward, on paper.

## 5. How trades are simulated
- Signal at the close, buy at the **next day's open**. Stops trigger on the close and sell at the next open.
- **Slippage each way:** 0.5% above Rs. 25 crore of normal daily trading, 1% for Rs. 5 to 25 crore, 2% below that. Then run it again with double.
- **Locked circuits:** if the stock is stuck at its lower limit, no sale that day. The loss runs until it trades.
- Position never above 10% of a day's normal trading.
- Transaction tax, stamp duty and 20.8% short-term tax, with losses set off within the year.

## 6. Time split

| Period | Use |
|---|---|
| 2017 to 2021 | Build and adjust |
| 2022 to September 2024 | Check. This was the easy market, so a pass here means little |
| **October 2024 to December 2026** | **Final exam. Opened once.** The hard market, and the closest to today |

I have already seen part of the final period in the rulebook's stress test, so it is not fully clean. No rule was tuned to pass it.

**Limit the tinkering.** Six settings only: volume multiple, chase limit, stop width, time stop, trailing average, trim size. Three values each, changed one at a time. If a rule works only at one exact value, it is luck.

## 7. Pass or fail, agreed before we look

| Measure | Needed to pass |
|---|---|
| Number of trades in the final period | At least 100, otherwise "not proven" |
| Average result per trade after costs | At least +0.25 times the money risked |
| Against random entry days | Better in at least 95% of the 1,000 runs |
| Without the best 5% of trades | Not below zero |
| Worst fall in the trading book | Under 20% |
| After tax, against holding the Nifty Smallcap 250 | Better, or the same with half the fall |
| With double slippage | Still positive |

**Also reported:** how often the rules caught a theme's big move, average gain and loss, how much of the peak profit was given back, slippage in illiquid names, longest losing streak, and results by theme and year.

**If test 3 does not beat test 2, our theme picking adds nothing to trading.** Then the radar stays a research tool and the trading book is not opened. My honest expectation is that this is the hardest test to pass.

## 8. After a pass
1. **Paper trading:** at least 3 months and 20 trades on live radar names, both routes, logged with the time of the signal.
2. **Small money:** 0.25% risk per trade for the next 30 trades.
3. **Full rule size** only if live results are within the range the backtest showed.

**Daily letters:** I would not print *entry, trim, exit* flags before a pass, because readers will act on them. What can safely go in earlier, if you want it: price against base value, theme paid %, and euphoria signs, as plain facts.
