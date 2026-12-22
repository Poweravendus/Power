# Theme engine: how it works (v1, 5-Dec-2026)

## What this folder is
- A top-down idea engine: theme, then value chain, then stocks.
- Built so we see a trend early, before it shows up in prices.
- It is not a screen of stocks that already doubled.
- No stock-level valuation or "priced in?" test. Multiples and entry are the investor's call (decided 5-Dec-2026).
- Crowding is read at the theme level only, as evidence for the stage.

## Files
- `PUBLISH_CHECKLIST.md`: steps every monthly edition must pass before it goes out (publish-day prices, 7-day news sweep, data-as-of date).
- `monthly/RADAR_2026-12.md`: **start here.** Monthly report for a CIO: current state, themes and stocks one by one, pecking order.
- `RADAR_v2_2026-12-05.md`: Whole-market radar of 15 themes in plain words, with a glossary and the pilot re-pick.
- `RADAR_v1_2026-12-05.md`: first radar (12 themes, power-heavy). Kept for reference.
- `word_tracker_2026-12-05.md`: how often theme words appear in Indian filings, this year vs last year.
- `data/`: raw tables (word tracker, price returns) behind the radar.
- `trading/RULEBOOK_v0.1.md` and `trading/BACKTEST_PROPOSAL.md`: draft theme trading rules, stress test and backtest plan (22-Dec-2026). Not approved for real money, not wired into the radar or letters.
- `themes/<nn>_<theme>/README.md`: one file per theme with the five sections below. Radar themes carry a short reading pack (3-6 documents); thermal and nuclear point to the pilot folder for the full set.
- `themes/PILOT_firm_power_supply_chain/`: the pilot, split into separate files and taken further.

## Five sections in every theme
1. **Stage and proof.** Which of the five stages, and the facts behind it.
2. **Value chain.** Bottlenecks first. Who earns at each step, including suppliers to suppliers.
3. **Stock list.** Exposure, run-up tag, market cap (liquidity).
4. **Reading pack.** Documents to read to form your own view, one line each.
5. **Leading indicators and kill rules.** What to track, and what would make us drop the theme.

## The five stages
| Stage | What it looks like | What it means for us |
|---|---|---|
| 1. Signal | Policy, global leaders or filings start talking. No Indian orders yet. | Read and track. Cheapest, but timing unknown. |
| 2. First orders | First orders land with Indian companies. Revenue not visible yet. | Best risk/reward entry window. |
| 3. Earnings show up | Orders turn into revenue and margins. Brokers start initiating. | Still works if the runway is long. |
| 4. Crowded | Most listed names up sharply, IPOs in the theme, everyone talks about it. | Watchlist; wait for a correction. |
| 5. Excess capacity | Capacity outruns demand, prices and margins fall. | Exit or avoid. |

## Rules used in v1
- **Universe:** market cap at least Rs. 1,000 crore, no SME stocks. This is an assumption; change it if you want.
- **Run-up tag:** a stock up more than 80% in 12 months is tagged WATCHLIST. It stays in the list, it is not dropped.
- **Liquidity:** market cap shown for each name. Tiers: Large above Rs. 50,000 crore, Mid Rs. 10,000-50,000 crore, Small Rs. 1,000-10,000 crore.
- **Sources:** every fact carries a source and date. Broker views are labelled as opinion.
- **Data:** StockScans (filings, concalls, prices, market cap) is the main Indian source; Screener and BSE are blocked from the cloud. Prices and market caps are as of close on 4-Dec-2026.

## Word tracker: method and limits
- StockScans `searchDocuments` with `groupBy=company` counts filing pages (concalls, annual reports, presentations, announcements) that mention an exact phrase.
- Two windows: 1-Dec-2024 to 30-Nov-2025 vs 1-Dec-2025 to 5-Dec-2026.
- **Control:** the phrase "working capital" grew 31% in pages over the same windows (174,659 to 228,208), so the document base itself grew about 31%. All growth figures are shown raw and adjusted for this.
- **Limits:**
  - Exact phrase only. "ECMS" also picks up an unrelated banking term, so that count is noisy.
  - A high count can mean hype as well as substance. BESS and data centre counts rose most, and both look crowded on other evidence.
  - Counts do not say whether a company has orders. Read the passages before acting.
- `findCompaniesByTheme` (semantic search) returned mostly unrelated companies for nuclear; do not rely on it. Use exact-phrase counts.
