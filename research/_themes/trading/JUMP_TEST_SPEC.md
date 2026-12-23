> SUPERSEDED by DOUBLER_TEST_SPEC.md (22-Dec-2026). This version was never completed.

# Second history test: sharp jumps on a real reason

Written 22-Dec-2026, before any list, reason or later price was looked up. This is a SECOND TRY on the same market history, after round one failed (REASON_TEST_RESULTS.md). The idea came from 7 cases in round one, so a narrow pass counts as weak evidence.

**Question:** when a stock jumps 15% or more in a week, does buying at that Friday's close beat the index over 3 months, and does having a real reason help?

**Dates:** StockScans can list past jumps only on Fridays back to April 2025. We use the Fridays that were also the last trading day of a month, outside March and September.
- Refine on: 30-May-2025, 29-Aug-2025, 31-Oct-2025, 28-Nov-2025.
- Test once on: 30-Jan-2026, 27-Feb-2026, 29-May-2026, 31-Jul-2026.

**Picking:** up at least 15% over the week, market value at least Rs. 500 crore, average trading at least Rs. 2 crore a day. Take the 15 largest by market value on each date. No picking by later result.

**Reason, set before any later price is looked up:** from filings and news dated on or before that Friday and no more than 10 days old.
- Company event: order, approval, deal, capacity, partnership.
- Results: quarterly numbers or guidance.
- Theme or policy: government, regulator, tariff or sector news that names the company or its industry, dated in the window.
- None found: no dated reason, or the company told the exchange it knows of none.
If two apply, the one the news itself credits for the move wins.

**Measure:** month-end closes. Buy at the listed Friday close, sell 1 and 3 months later. Result less the Nifty Smallcap 250, less 1% for costs.

**Pass:** 20 or more cases, positive middle and average, more than half beating the index, in BOTH periods, at 3 months. Checked for (a) all jumps with a real reason and (b) each reason type. A reason only helps if it also beats the "none found" group.

**Known gaps:** only 20 months of history and one market phase. Friday's close may be hard to buy in a stock locked at its upper limit. Delisted names are missing.
