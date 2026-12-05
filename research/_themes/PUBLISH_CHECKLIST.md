# Monthly theme radar: pre-publish checklist

Run every step before each monthly edition goes out. Do not publish if a step is not done; say which one is pending instead.

## 1. Publish-day prices
- Re-pull prices, 1M/3M/1Y/3Y returns and market caps for every stock named in the report, on the publish day (StockScans getPriceReturns, getValuation one company per call).
- Use the latest trading-day close. Write that date on page 1.
- Re-pull market breadth and index strength (StockScans getMarketBreadth, getSectorStrength).
- Re-check the WATCHLIST tag (up more than 80% in 1Y) for every stock.

## 2. Seven-day sweep (macro)
Search live web (sorted by date, "extended" mode) and StockScans getNews for the last 7 days on each of:
- RBI policy rate and stance; date of the last and next MPC meeting.
- Retail inflation (latest month) and the RBI forecast.
- GDP (latest quarter) and the RBI forecast.
- Rupee per dollar.
- Brent crude.
- Monsoon or rainfall, drought declarations, state government orders affecting lenders or farmers.
- US tariffs and trade deals affecting India.
- Fill the "numbers behind this" table in Part 1 with value, date and source for each line.

## 3. Seven-day sweep (themes and stocks)
- StockScans getNews (last 7 days) for every stock in the top list and every stock in the deep themes.
- StockScans searchDocuments with sort=newest (last 7 days) for orders, results and announcements.
- One live web search per deep theme for policy, regulation or broker notes.
- Anything newer than the last results call goes in as an "Update" line under that stock or theme, with date and source. Broker views are labelled opinion.

## 4. Calendar check
- List what is scheduled in the publish week (RBI, inflation, GDP, results, policy votes). If a big event falls within 2 days, wait for it or say plainly that it is pending.
- Fill "Due before the next edition" at the end of Part 3.

## 5. Re-test the calls
- After steps 1 to 4, re-read the pecking order. If any new fact changes a theme's risk, change the call and say why in "What changed".

## 6. Page 1 and final checks
- Page 1 shows "Data as of": the price close date and the date news was checked up to.
- No em or en dashes; Rs. and Rs. crore; every fact has a source and date; no stock valuation or multiples.
- Rebuild the page and PDF, check the PDF visually, push to the branch, copy the PDF to /mnt/project-files/theme-engine/.
