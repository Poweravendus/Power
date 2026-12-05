# Top-down theme engine: handoff brief (agreed in discussion, 5-Dec-2026)

## What the investor wants
- A proper, in-depth **top-down** idea engine that connects macro and sector trends to stock ideas early, before the story is priced in.
- It is **not** a screen of stocks that have already doubled. Example he gave: data centres, and precision engineering such as MTAR, which ran in recent months.
- It must read widely:
  - open-source broker views;
  - global company results and earnings calls;
  - policy;
  - Indian filings and earnings calls.
- It must connect all of these.
- He wants to **combine everything**: themes, the value chain, bottom-up checks, and a test of what the price already discounts.
- He is the user; he makes the final judgement calls (stage of a theme, multiples).

## Agreed design: theme, then value chain, then stock, then priced in?
1. **Theme radar (top-down).** These signals usually lead Indian stocks by 6-18 months:
   - global capex (hyperscalers, grids, defence);
   - global leaders moving first (e.g. GE Vernova, Vertiv, Korean transformer makers);
   - policy (budgets, PLI schemes, tariffs and anti-dumping duties, China+1);
   - how often theme words appear in Indian filings and earnings calls, quarter by quarter (rising from a low base = early);
   - trade data.
2. **Value-chain map.** For each theme, who benefits at every step, including suppliers to suppliers.
   - The money is usually in **second-order beneficiaries** (e.g. US data-centre power, then Bloom Energy fuel cells, then MTAR hot boxes) and in **bottlenecks** with pricing power (transformers, cables, switchgear, cooling).
   - AI tags each company's exposure as a % of revenue from annual reports and earnings calls.
3. **Stage of the theme:**
   1. signal;
   2. first orders (best entry);
   3. earnings show up;
   4. crowded (MF buying, P/E at 2x history, IPOs in the theme);
   5. excess capacity (exit).
4. **Bottom-up check:** real exposure, order inflow, capacity being added, margins; quality and red-flag filters.
5. **Priced in?** Reverse-engineer the growth the current price implies and compare it with what the theme can deliver.
6. **Deep dive** on survivors with the stock-research workflow (`WORKFLOW.md`: brief, assumptions one by one, JSW-format model, report in `REPORT_FORMAT.md` with a Moat section, questions for management).

## Ground rules from this work
- **Back-tests are only for calibration.** Use them to learn what past themes looked like 12 months before the move (e.g. transformers, defence, EMS, rail), never to pick stocks that have already run.
- **Sources:**
  - live search and filings (built-in knowledge stops around mid-2026);
  - Screener and BSE work from the container, NSE is blocked;
  - the investor's Bloomberg / ACE exports are the best data.
- **Every claim carries a source and date.** Broker views are opinions; label them as such.
- **Style:**
  - plain language; Rs. and Rs. crore; no em-dashes;
  - stress-test, don't agree by default (the investor's standing preference);
  - keep reports simple: heading, sub-heading, pointers, in the investor's format.

## Proposed first steps
1. **Theme radar v1.** About 10-12 candidate themes, each with evidence, a stage estimate and leading indicators. Candidates:
   - data-centre power and cooling;
   - nuclear;
   - grid capex;
   - defence exports;
   - castings and forgings import substitution;
   - EMS;
   - rail;
   - specialty chemicals China+1.
2. **One pilot theme end to end.** Map, exposure list, stage, priced-in check, then 2-3 names for a deep dive.
3. **Automate the repeatable parts:** a tracker of theme words in BSE filings and earnings calls; quarterly global-signal updates; a periodic radar refresh.

## Where things live
- Repo `poweravendus/power`, branch `claude/peaceful-bardeen-pk5tbx`.
- Stock research: `research/<Company>/`. Shared rules and templates: `research/_briefs/`.
- Suggested home for this work: `research/_themes/`.
