# Theme trading rulebook v0.1 (draft, for discussion)

Prices as of 22-Dec-2026 unless stated. Every number marked **[test]** is a starting value that the backtest must confirm or change. Nothing here is approved for real money. You decide the final rules and sizes.

## 1. The short version

- **The idea is worth testing, but the entry signal on its own does not make money in this market.** I took every stock that broke out on heavy volume in two different weeks of 2026, without choosing by theme: 84 stocks. Half of them were down 10% or more by 22-Dec. The typical stock in the market was down about 7%. Any edge has to come from picking the theme, and that is unproven.
- **Three of the agreed ideas should change.** The base value for Nelcast was too high (section 3). "Trim above base" clashes with buying breakouts (section 6). Selling everything after a 30% jump would have cut profits by about 40% in my trial (section 6).
- **Nelcast itself mostly fails the breakout rule.** At Rs. 161 there was no breakout. When it came, on 9-Dec, the price was already Rs. 196. Only a cheap early entry catches a move like that, so the rulebook has two entry routes.
- **Start at 0.5% risk per trade, not 1%.** Small-cap stops slip, and six losses in a row is normal.

## 2. Two separate books

| Rule | Number |
|---|---|
| Trading book as a share of total money | Your call. I suggest 10% at most until 50 live trades are done |
| Risk per trade, breakout route | 0.5% of the trading book |
| Risk per trade, early route | 0.25% of the trading book |
| Largest single position | 6% of the trading book |
| Total risk open at once | 4% of the trading book |
| Risk in one theme | 1.5% of the trading book, and 3 stocks at most |
| Book down 6% from the start of the month | No new trades until next month |
| Book down 12% from its peak | Stop trading and review the rules |

- **Risk** means the money lost if the stop is hit, not the money invested.
- **A stopped trade never moves to the investing book.** If you like the stock for the long term, the investing book buys it on its own work, at least 20 trading days later.
- **Never add to a losing trade.**

## 3. Base value: what the stock is worth without the theme

**Rule.** Base value = the stock's own 3-year median P/E x expected EPS for the next 12 months without theme revenue, brought back one year at 13%. Theme value = the price if the theme works, brought back to today at the same 13%.

**Why change it.** The Rs. 226 for Nelcast uses FY29 earnings. That is a price for about March 2029, not for today. It also assumes 26% more volume and better margins, which is a growth case and not "today's business".

| Nelcast, Rs. per share | As in the note | Today's money |
|---|---|---|
| Base value | 226 (24.6x FY29E EPS of 9.20) | **about 155** (24.6x next-12-month EPS of about 7.1, less one year at 13%) |
| Same Rs. 226, only brought back to today | 226 | about 171 |
| Theme value | 331 (36x FY29E EPS) | **about 251** |

- So at Rs. 161 the theme was roughly **fairly priced, not free**. At Rs. 222 the buyer pays for about 70% of the theme.
- **Theme paid %** = (price - base) / (theme value - base). Nelcast: (222 - 155) / (251 - 155) = about 70%.
- The base is an estimate. Treat it as good to within 10% either way, not better.
- A stock with no model in `research/<Company>/` has no base value, so only the breakout route is open to it.

## 4. Entry

### Always needed, both routes
1. **A dated trigger in the last 10 trading days:** an order, a filing, a signed policy or a clear jump in theme words in filings. Write down the source and date. A price rise is not a trigger.
2. **A theme-revenue tag:** Proven (share of revenue known), Early (needs a management check) or Story. **Story names are not traded.**
3. **Enough trading:** normal daily traded value of Rs. 3 crore or more. "Normal" is the median of the last 60 days, not the average, because the average is inflated by the rally itself.
4. **No red flag:** not under long-term exchange surveillance (ASM or GSM) or trade-to-trade, price band of 10% or wider, promoter pledge under 25%.
5. **No SME stocks** in the trading book.

### Route A: early entry (theme nearly free)
- Price at or below **1.10 x base value**, and above its 50-day average.
- No breakout needed. Half risk (0.25%).

### Route B: breakout entry
- Close above the highest close of the last 50 trading days, on volume of at least **2x** the 50-day average **[test 1.5x, 2x, 3x]**.
- **Do not chase:** skip it if the close is more than 10% above the old high **[test]**, or if more than 60% of the theme is already paid for. If it falls back to within 5% of the old high within 10 days and holds there, it can be bought.
- Buy the next day, never on the signal day.

### Market check
- Full size only when the Nifty Smallcap 250 is above its 30-week average **and** at least 40% of stocks are above their 200-day average. If one fails, half size. If both fail, no new trades.
- **Today: half size.** The index is above its average (17,799 against about 17,600), but only 38.7% of stocks are above theirs.

## 5. Position size

**Size = risk money / distance to the stop, then cut it to the lowest of three limits:** 6% of the book, the theme limit, and the exit limit.

**Exit limit:** you must be able to sell the whole position in 3 days while being no more than 10% of normal trading. So the position can be at most 30% of the 60-day median daily traded value.

**Example: Nelcast on 4-Dec, breakout-size risk, trading book of Rs. 10 crore**

| Step | Amount |
|---|---|
| Risk at 0.5% | Rs. 5 lakh |
| Stop distance (section 6), using the daily range of 21-Dec | 13.8% |
| Position by risk | Rs. 36 lakh, 3.6% of the book |
| Normal daily traded value then | Rs. 3.0 crore |
| Exit limit (30%) | Rs. 90 lakh, so the position is allowed |

- **This caps the whole strategy.** At this size of position, a book above about Rs. 25 crore hits the exit limit in a stock like Nelcast. With a Rs. 500 crore book, a full position there is not possible. Large money needs larger stocks, where these moves are smaller.
- Daily trading in Nelcast is now about Rs. 60 crore on the 20-day average. Do not size on that. It was about Rs. 2 crore in early October and can go back.

## 6. Exits, written down on day one

| Exit | Rule | Action |
|---|---|---|
| Stop-loss | 2.5 x the 14-day average daily range (ATR), never tighter than 8%. If it works out wider than 15%, skip the trade | A close below it means sell all the next morning |
| Time stop | 20 trading days after entry and the price is below entry. Route A gets 40 days | Sell all |
| Trailing stop | A weekly close below the 10-week average, once the trade is up 15% | Sell all |
| Theme fully paid | Price reaches the theme value | Sell one third |
| Euphoria | Two or more signs from the list below | Sell one third, then trail the rest on the 20-day average |
| Hard exit | Promoter or large holder sells more than 1% in the market, auditor resigns, trade-to-trade or a 5% price band, or the trigger is cancelled | Sell all, no debate |
| Two quarters without proof | Results show no theme revenue two quarters running | Stock drops to Watch, no new trade |

**Euphoria signs:** up 30% or more in 6 weeks; exchange asks about price or volume; volume above 5x normal for 3 days; two upper circuits in 10 days; price more than 40% above its 50-day average; three or more new "theme" lists in the media naming the stock.

**Changes from the brief, and why**
- **No trim at base value.** A breakout is usually already above base, so that rule would sell on the day you buy.
- **Trim one third on euphoria, do not exit.** In my trial, selling everything at +30% cut the average trade from +36% to +21%. Selling a third left +31%. A few very large winners pay for all the losers.
- **An exchange query is one sign, not an exit.** Nelcast was asked on 3-Dec at Rs. 160 and on 10-Dec at Rs. 193. It closed at Rs. 222 on 22-Dec.
- **Time stop at 4 weeks, not 3.** Three weeks would have thrown out Netweb in December 2023, which went on to +82%.

**Nelcast today under these rules:** no new entry (about 70% of the theme is paid for). If you hold it from Rs. 161: it shows at least two euphoria signs (up more than 30% in six weeks, two exchange queries), so sell one third and trail the rest on the 20-day average, now about Rs. 187.

## 7. Stress test: where this can fail

### Test 1. Breakouts nobody picked in advance
I screened the whole market above Rs. 1,000 crore for stocks up 5% or more in the week, within 3% of a 26-week high, with 5-day volume at least 1.6x the 50-day average. This is close to route B, but not identical.

| Breakout week ending | Stocks | Median return to 22-Dec | Average | Winners | Up 30%+ | Fell 12%+ at some point | Typical stock, same period |
|---|---|---|---|---|---|---|---|
| 19-Jun-2026 | 55 | -10% | -2% | 40% | 7 | 37 (67%) | about -7% |
| 21-Sep-2026 | 29 | -13% | -10% | 31% | 1 | 25 (86%) | about -7% |

- Remove the best 3 stocks and the June average falls from -2% to -8%.
- The market check in section 4 would **not** have saved us. Both weeks looked healthy on it.
- A hard-stop rule would have cut some of these losses. These are start-to-end returns, not the rulebook's result.
- Two weeks is a small sample, and October 2026 was a bad month for small caps.

### Test 2. Past theme leaders, the flattering version
Weekly rule by hand on 7 stocks over 5 years: buy a 20-week high on 2x volume, sell on a 12% stop or a weekly close below the 10-week average.

| Stock (theme) | Trades | Average per trade | Best | Worst |
|---|---|---|---|---|
| Transformers & Rectifiers (transformers) | 5 | +36% | +208% | -19% |
| RVNL (rail) | 5 | +38% | +95% | -14% |
| Mazagon Dock (defence) | 5 | +55% | +129% | -10% |
| Kaynes (electronics manufacturing) | 2 | +74% | +99% | +48% |
| Netweb (data centres) | 3 | +46% | +82% | -5% |
| Genesys (mapping, a theme that later collapsed) | 3 | +9% | +38% | -10% |
| Nelcast (Europe+1) | 5 | +11% | +53% | -15% |

All 28 trades: 61% winners, average +36%, median +22%. **Do not believe this number.** I picked stocks we already know became famous. Three facts from it are still useful:
- **Three trades made 43% of all the profit.** Missing a few winners ruins the result.
- **The good years were 2022 to 2024.** Average per trade was +71% for 2023 entries, +11% for 2025 and +2% for 2026.
- **Winners gave back a lot.** At their best they were up 97% on average, and were sold at +66%. That is the cost of a trailing stop.

| Change to the rule | Average trade | Median trade |
|---|---|---|
| As above | +36% | +22% |
| 8% stop instead of 12% | +35% | +14% |
| Buy one week later | +30% | +7% |
| Sell all at +30% within 6 weeks | +21% | +31% |
| Sell half at +30% | +29% | +32% |
| Sell one third at +30% | +31% | +28% |
| Out after 3 weeks if losing | +32% | +8% |
| Out after 4 weeks if losing | +34% | +8% |

Selling early gives a better *typical* trade and a worse *total*. That is a real choice, and the backtest should settle it.

### Test 3. Route B on Nelcast, day by day, last 12 months

| Signal day | Close, Rs. | Above old high | Rulebook says | What followed |
|---|---|---|---|---|
| 16-Apr | 137 | 6% | Buy | Flat, out on the time stop a month later |
| 29-Apr | 145 | 3% | Already held | |
| 8-May | 160 | 8% | Already held | Fell to 136 in two weeks (-15%) |
| 7-Oct | 146 | 16% | Skip, chasing | Fell to 119 |
| 3-Nov | 164 | 12% | Skip, chasing | Fell to 142 |
| 9-Dec | 196 | 14% | Skip, chasing | Rose to 222 |
| 14-Dec | 200 | 2% | Allowed on price, half size on the market check | Rose to 222 |

- The "do not chase" rule was right twice and wrong once.
- Route A would have allowed a buy at Rs. 161 (4% above base). **I do not count this as proof:** the base value was worked out on 22-Dec, after the move.

### Test 4. The arithmetic
- With 40% winners, a 12% stop, some slippage and 1.5% round-trip cost, the average winner must be about **+24%** just to break even. Capping winners at +30% leaves almost nothing.
- At 40% winners, the longest losing streak in 50 trades is typically **6**, and 8 or more happens about one time in four. Six losses with slippage cost about 3.5% of the book at 0.5% risk, and 7% at 1%.
- **The stop may not work.** Three 10% lower circuits in a row is a 27% fall. A 12% stop then loses more than twice the plan. Gensol fell from Rs. 536 to Rs. 185 in the single month of March 2025.
- **Tax:** 20% on short-term gains plus cess is 20.8%, before any surcharge. The fixed charges I could confirm are 0.1% transaction tax on each side and 0.015% stamp duty. Slippage in small caps is the larger cost. A company, LLP or fund is taxed differently, so check this with your accountant.

### Test 5. Outside evidence
- **For:** a US study of 66,000+ trades from 1950 to 2024 found that buying all-time highs with a trailing stop worked, but fewer than 7% of trades made most of the profit.
- **Against:** a Nifty 100 momentum test showed 21.5% a year using today's index members, and 7.8% using the members at the time. The index made 10.2%. Choosing stocks with hindsight created the whole advantage.
- **Against:** in Indian momentum stocks since 2006, the heavily traded half made 8.5% a year and the quieter half 19.4%. Our volume rule leans to the heavily traded side, so volume must be tested and not assumed. This is a blog study, not a peer-reviewed one.

## 8. Before each trade: one card
Stock, theme, trigger with source and date, revenue tag, route A or B, base value, theme value, theme paid %, entry, stop, size, exit limit, time-stop date, results date. **If any box is empty, there is no trade.**

## 9. What I could not check
- Whether Nelcast is on an exchange surveillance list. It rose 54% in the 15 trading days to 22-Dec, above the 40% part of the short-term test, but the test also depends on client concentration, which is not public. NSE is blocked from here. **Check this before any order.**
- Lower and upper circuit history, for the same reason.
- The theme-list and large-holder signs have no automatic source yet.

## 10. Sources
- Nelcast prices and volume: Screener daily file, 22-Dec-2026 (`research/Nelcast/notes/`). EPS, multiples and exchange queries: `Nelcast_Note_v1.docx`, 22-Dec-2026. Next-12-month EPS is a quarter of FY27E (5.74) and three quarters of FY28E (7.57).
- Screens, weekly prices, volume ratios and market breadth: StockScans, read 22-Dec-2026. The 2026 screens use data stored for those dates. Returns run to 22-Dec (session still open) and exclude dividends. The "typical stock" is the middle stock among those above Rs. 1,000 crore today, which slightly flatters it.
- Tax: [Tata Mutual Fund, after Budget 2026](https://www.tatamutualfund.com/blogs/post-budget-2026-new-tax-map-equity-investors). Charges: [NSE](https://www.nseindia.in/static/invest/first-time-investor-sebi-turnover-fees-stt-other-levies). Both read 22-Dec-2026. The 4% cess is my own knowledge.
- Surveillance tests: [NSE ASM FAQ, Aug-2026](https://nsearchives.nseindia.com//web/mediaattachment/2026-08/FAQs_-_Additional_Surveillance_Measure_ASM_20260812103311.pdf).
- US study: [Concretum, Zarattini, Pagani and Wilcox](https://concretumgroup.com/does-trend-following-still-work-on-stocks/). Nifty 100 test: [Marketcalls, data to 27-Nov-2026](https://www.marketcalls.in/python/nifty-100-momentum-survivorship-bias.html). Turnover study: [freefincal, 27-Mar-2026](https://freefincal.com/is-indian-momentum-investing-just-a-liquidity-illusion/).
- Test 2 was read by hand from weekly closes. Entry is at the signal week's close, which is kinder than real life. One Nelcast trade is still open.
