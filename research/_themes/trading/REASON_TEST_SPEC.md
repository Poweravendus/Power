# History test by reason type: rules fixed before seeing results

Written 22-Dec-2026, before any price was looked up for the events. Question: after a company announces a real reason, does buying at the next available weekly close beat the Nifty Smallcap 250?

**Announcement windows (fixed by calendar, outside results season):** 1 to 10 March and 1 to 10 September each year.
- Refine on: Sep 2022, Mar 2023, Sep 2023, Mar 2024, Sep 2024.
- Test once on: Mar 2025, Sep 2025, Mar 2026, Sep 2026.

**Types and target cases per window:** orders 5, drug or plant approvals 3, acquisitions 3. Capacity news is left out: the search mostly returns results-day releases. Policy events are too few to test and will be shown as single cases only.

**Picking cases:** StockScans filing search, newest first, in each window. Take hits in the order listed, one per company per window, until the target is reached. Skip only if: not a new award, approval or deal by the company itself (tax orders, repeats, buyback notices), no value given (orders only), or no price history. Never skip because of how the stock did. Every skip for missing prices is counted.

**Price:** weekly closes. Entry is the first weekly close AFTER the announcement date (a Friday or weekend announcement enters at the next week's close). Exit after 4 and 12 weeks. No stop loss in the first pass.
**Reaction:** last weekly close before the announcement week to entry.
**Measure:** stock return less index return, less 1% for costs. Report count, median, average, share that beat the index, best and worst.

**Size test (orders):** order value per year of contract against sales in the last financial year before the announcement: under 5%, 5 to 15%, 15 to 30%, over 30%. If the period is not given, 2 years.
**Reaction test:** entry up under 5%, 5 to 15%, over 15% from before the news.

**A type "works" only if** it has 20 or more cases, a positive median and average after costs, and more than half beat the index, in BOTH periods. Under 20 cases in a period = no answer.

**Known gaps:** delisted companies are missing from StockScans, which flatters results. Weekly closes hide the first-day move. Announcements in a window overlap, so they share the same market mood.

## Changes made 22-Dec-2026, still before any event price was looked up

1. **Sales floor.** The company must have had sales of Rs. 100 crore or more in the last financial year before the announcement. Reason: "newest first" pulled in many tiny SME names nobody could trade at size. Sales known at the time are used on purpose. Filtering on today's index members would have picked companies that later grew.
2. **Target raised to 5 per window for approvals and acquisitions.** At 3 per window neither could reach the 20 cases a period that the pass rule needs, so the test could never have given an answer. Order of work: orders, then approvals, then acquisitions.
3. **If a window has fewer than 5 cases,** extend it to the 20th of the same month, then stop.
4. **Values** are used as filed, including tax where only that figure is given. In a joint venture, only the company's own share counts. Orders stated only in MW, tiers or units are skipped as having no value.

## Orders, older period: result and what is carried into the one-time test (written before any 2025 or 2026 event price was looked up)

25 cases, Sep 2022 to Sep 2024, after 1% cost and against the Nifty Smallcap 250. Avantel (Mar 2023) was skipped for missing prices, so Olectra took its place. Dev Information Technology was skipped at sales of just under Rs. 100 crore.

| Hold | Cases | Median | Average | Beat the index | Best | Worst |
|---|---|---|---|---|---|---|
| 4 weeks | 25 | -2.0% | +0.7% | 9 | +24% | -13% |
| 12 weeks | 25 | +5.0% | +8.1% | 14 | +74% | -25% |

Order size did not help: the 4 orders above 30% of yearly sales had a 12-week median of -11%, and only 1 beat the index. The groups are far too small to prove the reverse.

**Carried into the test, fixed now:**
1. Main question: do order wins held 12 weeks pass the rule set above? The 4-week hold has already failed.
2. Side question: do orders above 15% of yearly sales do better than smaller ones? The daily scan scoring assumes they do.
3. No other filter is added. The older data does not support one, and adding one now would be fitting to 25 cases.

## Test-period order cases and the approval definition, fixed before their prices were looked up

**Orders:** Mar 2025: BR Goyal, Vinyas, RDB, J Kumar, Oriental Rail. Sep 2025: Rajshree Polypack, Atmastco, Rajesh Power, Sahana, MTAR. Mar 2026: OBSC, Univastu, 3i Infotech, Marine Electricals, Jayesh Logistics. Sep 2026: 3i Infotech, Ameenji, Atmastco, then Iware (if its order has a value) and Focus Lighting, with Dilip Buildcon as reserve. SPEB, Skytech, Nacdac, Takyon and Dhara Rail were skipped on the sales floor.
One contamination to declare: Oriental Rail's 2025 prices were already on screen from the older period.

**What counts as an approval:** a US FDA product approval, final or tentative, or a plant clearance (inspection report received, "voluntary" or "no action" status, or an inspection closed with zero observations). An inspection that ended with observations, a launch of an already approved drug, or a passing mention does not count. Older period is priced first.
