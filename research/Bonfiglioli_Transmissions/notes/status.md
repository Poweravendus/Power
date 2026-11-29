# Bonfiglioli Transmissions (NSE: BONFIG, BSE: 544996) - status

## Decisions (dated)
- 26-Nov-2026: Fiscal year is the calendar year (Pros p.205). Labels: FY25A = year to 31-Dec-2025; FY26E = year to Dec-2026 (9 months actual + Q4 estimate). Forecast FY26E-FY30E.
- 26-Nov-2026: Valuation on FY27E EPS (year to Dec-2027). That 12-month window sits closest to the "FY28E" (Apr-27 to Mar-28) used for March-year companies in our other notes; FY28E (Dec-28) shown alongside in the multiple table.
- 26-Nov-2026: Basis = standalone (no subsidiaries, Pros p.253). Restated series used for FY23-FY25 for like-for-like (audited differs only by the BDSPL common-control pooling; FY25 audited = restated; Pros p.345). Conflict logged on Sources sheet.
- 26-Nov-2026: One P/E for all scenarios = 45x FY27E EPS: Prospectus peer average 51.6x trailing (Elecon, Shanthi, Schaeffler, Timken; p.110-112) rolled forward ~1.75 years (/1.15). No premium (royalty + fees 6.8% of revenue; parent owns IP and territory; wind tied to GE), no discount (ROCE 34%, net cash). EV/EBITDA cross-check 29x FY27E (IPO was 29.7x FY25, p.51).
- 26-Nov-2026: Base = most likely: F&S market growth per vertical (8.0% gear motors, 9.6% off-highway, 9.9% wind drives; p.156-178) plus share gain shown, haircut (company grew <10% a year FY23-FY25 vs 14.5% long-run; wind depends on GE). Lands 42-52% of the way from floor to guidance (FY27-FY30). Margin 18.2% (below 18.5% guidance; guidance itself is below the 19.7% 9MFY26 evidence - management blames forex and price lag).
- 26-Nov-2026: Bull = guidance in full: FY26 +20%, FY27-FY28 +15% (Call p.16 "next two years 15% CAGR"), extended at 15% to FY30; 18.5% margin.
- 26-Nov-2026: Floor (memo) = 9M actual + Q4 flat, then 7% a year, 17.5% margin.
- 26-Nov-2026: New heavy-duty plant at Talegaon priced on its own economics (66% materials, Rs.6-14 cr fixed cost, revenue Rs.10/45/90 cr FY28-FY30 base).
- 26-Nov-2026: FY24 inter-company sales taken as Rs.2,775.09 mn (p.228) not 2,755.09 (p.208): only the former adds to revenue.

## Result (base, 26-Nov-2026, CMP Rs.803.25)
- Target Rs.757 (45x FY27E EPS Rs.16.82), -5.8%, SELL, borderline (0.8 points from the -5% line). Bull Rs.810 (+0.8%), bear Rs.589 (-26.7%), floor Rs.676 (-15.8%). Chance of management's plan in the price: 88%.

## First questions the numbers raise
1. Why does India earn ~2x the group's EBITDA margin while paying 6.8% of revenue back as royalty + fees + commission? Will the parent ask for more (royalty base, service-fee allocation) now that minorities share the profit?
2. Group customers take ~120-150 days to pay vs ~80 days for third parties (Pros p.330): is BTL financing the group's distribution?
3. GE (largest customer FY25, 11.4% of revenue) is down ~30% in 2026; how much of FY27 wind depends on GE coming back, and on US tariffs?
4. Why did the company pay Rs.110 cr of dividend to the parent in H1FY26, months before an IPO in which it raised nothing?
5. Income-tax officers disallowed part of the BSPA service charges in five assessment years (Pros p.338): what does that say about the arm's-length level of the fees?

## Open questions
- Order book / programme pipeline (never disclosed).
- Segment margins; group vs third-party margins (not disclosed).
- Heavy-duty plant capex and capacity numbers; customers for heavy-duty.
- Whether "15% CAGR over CY26-CY28" is from a CY25 or CY26 base (call says "next two years"; we use CY26 base, which is the more demanding reading).
- Subscription data, anchor book, basis of allotment (not in the pack).

## 29-Nov-2026: model restructure (investor brief _briefs/MODEL_RESTRUCTURE_BRIEF.md)
- Saved model edited in place (BONFIG_Model_v2.xlsx; a rebuild with bft_build_model.py would undo the 28-Nov final-check fixes). Pre-restructure copy in scratchpad rs/bak; git has the old version. Note NOT edited.
- New tabs after the engine: Drivers_Bear, Drivers_Base, Drivers_Bull, Drivers_Floor. Each: what the scenario assumes; history FY23A-FY25A, H1FY26A, 9MFY26A of the same driver (end-market revenue, group vs third-party sales, royalty + fees %, materials %, employee %, other expenses %, EBITDA margin, utilisation, revenue per hour and per employee, receivable / group receivable / inventory / payable days, capex, depreciation) next to FY26E-FY30E; scenario inputs blue on their tab, common inputs blue on Drivers_Base only (green links elsewhere); a tab-vs-engine check; snapshot of results (run 29-Nov-2026).
- Engine 'Drivers' (name unchanged): bear/base/bull rows are green links to the tabs, grouped and hidden; common inputs link to Drivers_Base; LIVE rows keep CHOOSE with a 4th option. Floor is now selector 4 (Drivers_Floor) instead of brun.py overriding the base rows; brun.py superseded by scripts/rs_run_2026-11-29.py.
- Proof of no change (scripts/rs_snapshot_2026-11-29.py, before the valuation change): every numeric cell of every original sheet, scenarios 1/2/3, identical (1,978 cells each, 0 differences); floor via selector 4 identical to the old override in every output cell (only the selector and the overridden input cells differ).
- Valuation basis changed: plain average of the Prospectus peers' latest trailing P/E, no roll-forward, no discount (was 45x = 51.6x / 1.15 on FY27E). Valuation year FY28E = Jan-Dec 2028 (closest 12 months to FY29E of March-year companies; 9 of 12 months overlap). EV targets use net debt at the previous year end.
- Peers (Screener, close 27-Nov-2026; consolidated pages as the Prospectus used consolidated EPS; Shanthi standalone, no subsidiaries): P/E Elecon 31.8x, Shanthi Gears 60.8x, Schaeffler India 43.6x, Timken India 51.2x -> average 46.85x, used 47x (median 47.4x; standalone-page average 47.5x; Prospectus 28-Sep-2026 average 51.6x). EV/EBITDA 16.5 / 37.9 (Shanthi computed from Screener figures) / 25.9 / 31.4 -> 27.9x, used 28x. P/BV 3.9 / 8.3 / 9.3 / 7.4 -> 7.2x, used 7x. Shanthi EV/EBITDA and P/BV to be checked on Bloomberg.
- New sheet Valuation_Matrix (investor's JSW layout): P/E 35/47/59x, EV/EBITDA 21/28/35x, P/BV 5/7/9x, FY24A-FY30E, FY28E at the peer average in yellow; live off the selector. Valuations primary method now FY28E EPS x 47x; scenario table and floor memo re-pasted.
- New targets (FY28E EPS x 47x, CMP Rs.803.25 26-Nov-2026): floor Rs.728 (EPS 15.50, -9.3%), bear Rs.590 (12.56, -26.5%), base Rs.843 (17.95, +5.0%), bull Rs.958 (20.38, +19.2%). Cross-checks on base: 28x EV/EBITDA Rs.794, 7x P/BV Rs.594.
- Rating on base: HOLD (+5.0%; 10.0 points from both the BUY and SELL lines). At the latest Screener close Rs.803.00 (27-Nov-2026, memo): +5.0%. Chance of management's plan already in the price = (803.25 - 843) / (958 - 843) = -35%: the price is below our base.
- Checks: 0 formula errors (2,922 formulas). All CHECK rows ~0 in all four scenarios (max 0.001 = the known H1FY25 channel rounding on Segments). Selector left at 2 (base).
- Open for the lead: bear (Rs.590) still sits below the floor (Rs.728) by design. The note still carries the old 45x FY27E basis (SELL, Rs.757) until the investor finalises the multiple.

## Files and versions
- BONFIG_Model_v1.xlsx (26-Nov-2026): historicals FY23-FY25, H1, quarters, segments, group vs third-party, sources.
- BONFIG_Model_v2.xlsx (26-Nov-2026): + Drivers, TAM, Unit_Economics, forecasts FY26E-FY30E, Valuations (pasted scenarios by scripts/brun.py).
- Bonfiglioli_Transmissions_Note_v1.docx (26-Nov-2026).
- Pack: scratchpad packs/bonfiglioli/out/Bonfiglioli-Investor-Docs.zip (README.txt, FINANCIAL_SOURCES.md inside).
- Scripts: scripts/bft_data.py (inputs), bft_build_model.py (v1/v2), brun.py (scenario runner and paste; superseded 29-Nov-2026), bft_note_v1.py (note), fetch_company_docs.sh, pg.py, fp.py.
- 29-Nov-2026 restructure: rs_restructure_2026-11-29.py (tabs + engine rewire), rs_snapshot_2026-11-29.py (before/after proof), rs_valuation_2026-11-29.py (peer basis, Valuation_Matrix, Valuations), rs_run_2026-11-29.py (scenario runner, paste, checks); run_results_29Nov2026.json; screener_peers_27Nov2026.json.

## 29-Nov-2026: v3 single-case model and note v2 (new workflow; assumptions proposed, not yet agreed)
- The investor asked us to build the model and report on our own while he was away, the Qualiance way. Assumptions are in notes/assumptions_proposed.md: most likely, below guidance.
- Model: BONFIG_Model_v3.xlsx, in the JSW format (FinSumm, Assumptions, Financials, Qtrly, Valuation), built by scripts/build_v3_model.py.
  - History is read from v2 (restated, final-checked) in Rs. mn.
  - Recalculated with 0 errors; balance sheet, cash and quarterly checks all 0.
- Result:
  - revenue Rs.2,419 / 2,691 / 2,984 crore in FY26E-FY28E;
  - EBITDA margin 19.6% / 18.4% / 18.2%;
  - EPS Rs.16.8 / 17.3 / 19.0.
- Valuation: 47x FY28E (Dec-2028; plain peer average) = Rs.892, +11% on Rs.803.25, HOLD. Cross-checks: 28x EV/EBITDA Rs.825; 7x book Rs.605.
- Sensitivities (notes/qfm_sensitivities.json): guidance growth Rs.967; slow growth Rs.824; royalty 6% Rs.802; materials 63.3% Rs.835; GE loss Rs.860. Each 1x of P/E = Rs.19.
- Note: Bonfiglioli_Transmissions_Note_v2.docx (5 pages, the investor's format), built by scripts/build_note_v2.py; price chart in exhibits/. Questions: notes/questions_for_management.md.
- The v2 model and v1 note are kept unchanged; the v1/v2 scenario results (Rs.843 HOLD on the v2 base) are superseded once the investor agrees the v3 assumptions.
- 29-Nov-2026: note v3 = v2 + a Moat section (scripts/build_note_v3.py). Verdict: a wide moat in wind and off-highway (design-in, share), held on licence from the parent; supports a full peer multiple, not a premium. Numbers unchanged.
