# Qualiance International (NSE SME: QUALIANCE) - research status

**Updated:** 11-Nov-2026 (base reset). **Stage:** 2 (forecast model v2 + note v2) built; ACE cross-check still pending.

## Where we are
1. Document pack (35 PDFs) sent: scratchpad packs/qualiance/out/Qualiance-International-Investor-Docs.zip.
2. Model v1: FY23-FY26 restated; half-yearly (1HFY26 restated and audited, 2HFY26, FY26 audited, 1HFY27); segments (country, woven/knitted, concentration, capacity, realisation per piece, employees, other income detail); price check.
3. Correction recorded: the company was wrongly described as an NBFC from an aggregator site; it is a garment exporter (RHP p.102).

## Decisions
- 8-Nov-2026: Restated used for full years; audited for half-years (only basis available). Indian GAAP (SME).
- 8-Nov-2026: Manufacturing engine applies (capacity x utilisation x realisation), not a lending model.

## First questions the numbers raise
- Revenue fell 19% and PAT 29% in 1HFY27, the first half after listing (Rs.31.0 cr vs 38.5 cr). Management blames Swiss inspection timing (~Rs.6 cr awaiting inspection).
- One customer (Swiss government departments) = 57% of FY26 sales; Switzerland 81%; top 10 = 99.7%; no order book, no long-term contracts.
- FY26 realisation per piece +29% (Rs.1,502 to 1,936) while volume +12%: mix or price? Needed to judge margin durability (EBITDA margin 15% to 22%).
- Other income is 25-32% of PBT; FY26 FX gain Rs.3.2 cr. Core PBT ex other income Rs.12.0 cr.
- Promoter Vipul Badani borrowed Rs.3.76 cr from the company (Mar-26) while the company had Rs.28.5 cr of bank debt; interest Rs.0.30 cr; repaid in 1HFY27. FY24 rights issue of 84 lakh shares at Rs.10 settled against directors' loans.
- Working capital: NWC ~206 days of revenue; cumulative FY23-FY26 PAT Rs.21.2 cr vs FCF Rs.2.9 cr.
- IPO costs 13.1% of the Rs.45.1 cr raised. Expansion to 2.4x capacity (10.8 lakh pieces) on Rs.39.1 cr: who fills it, given 99.7% top-10 concentration?
- Attrition 30-64% a year on a 283-person workforce.

## v2 forecast and note (8-Nov-2026)
- Model v2: Drivers (scenario selector C3: 1 bear / 2 base / 3 bull), TAM, FY27E-FY30E P&L/BS/CF, valuation (12x FY28E EPS; 7x EV/EBITDA cross-check). Built by scratchpad scripts/add_qualiance_v2.py; scenarios run by qual_scen.py. All check rows ~0 in all three scenarios.
- Base: FY27E rev Rs.71.7 cr / PAT 9.1 cr; FY28E rev 100.7 / PAT 11.7 / EPS 8.67. Targets: bear Rs.32, base Rs.104 (SELL, -24%), bull Rs.240.
- Decisions: base fills the new unit at 12/25/40% (mgmt 30/60/90%); realisation held ~Rs.1,950 (FY26 jump = mix + inventory timing + FX); FX gain at 1% of exports; SME/concentration discount 50% to S P Apparels' 23.2x.
- New facts found: Swiss customs order Rs.13.8 cr FY26 (0.7 cr FY25); family salaries Rs.2.31 cr FY26 vs 0.84 cr; promoter group sold 13.37 lakh shares at Rs.127 pre-IPO; RHP said RCC building + COD Mar-2027, now PEB + Jul-2027; headcount 255 on PPT vs 283.
- Note: Qualiance_International_Note_v1.docx (6 pages).

## Base reset, 11-Nov-2026 (base = most likely; old base kept as the floor)
- Why: the old base counted only what was committed (slow new-unit fill). Investor asked for a "most likely" base built from industry growth plus shown share gain, below management guidance.
- Old base (now the floor; memo on Valuations rows 57-65, pasted): revenue FY27E-FY30E Rs.71.7 / 100.7 / 128.3 / 160.1 cr; PAT 9.1 / 11.7 / 15.1 / 21.1 cr; FY28E EPS Rs.8.67; target Rs.104 (-24%), SELL.
- New base: revenue Rs.73.5 / 123.4 / 172.9 / 215.9 cr; EBITDA margin 19.4 / 19.7 / 20.3 / 20.8%; PAT 9.5 / 15.9 / 23.0 / 30.5 cr; FY28E EPS Rs.11.85; target Rs.142 (+4%), HOLD. Nearest line is SELL (8.7 points away; SELL above a CMP of Rs.150).
- Base drivers changed (Drivers base rows only, reasons in the merged source cells): existing-plant utilisation FY27 80% to 82%; new-unit fill 12/25/40% to 22/45/65%; price Rs.1,975 flat (floor Rs.1,950 from FY28); employee cost per piece Rs.445/465/480 (floor 420/435/450) for new-tailor ramp-up, which holds margins near the company's own record.
- Industry numbers used (Drivers block H, rows 122-159): global apparel 4.1% CAGR 2026-34, global textile and apparel trade 4% to 2030, India PPE 10.4% CAGR 2025-33, RMG export target 12-13% (not used, aspirational), ICRA 9-11% FY26 (RHP p.94-99; IBEF-sourced, no paid industry report). Actuals: India textile and garment exports FY26 -2.2% (US$35.8 bn), garments -1.4% (GTRI); garments to the EU +2.4% (US$4.66 bn); garments Apr-Sep 2026 -6.2% (CITI). Market ~0%, so growth = share gain: company FY23-26 CAGR 29.5% vs flat exports; base FY26-30 CAGR 29.4% (same pace), guidance-implied 36.7%, bull 40.6%.
- Position: base revenue 33% / 42% / 43% / 40% of the way from floor to bull (low end of the 40-75% range: short, poor delivery record - plant date slipped Mar-27 to Jul-27, 1HFY27 sales -19% - and top 10 = 99.7%). Base below guidance-implied revenue every year (-4% / -15% / -15% / -20%) and below the 21.7% margin guidance every year.
- Guidance: FY27 Rs.76-77 cr at FY26 margin (call p.6); new unit 30-35/60/90% fill, peak Rs.180 cr (call p.7, p.14); same combined margin later (call p.11). Bull broadly equals it on fill and margin but adds +3% a year price and 88% on the old plant, so bull FY30E Rs.301 cr vs ~Rs.269 cr guidance-implied. Not rebuilt.
- Chance of management's plan already in the price: (137.10 - 142) / (240 - 142) = -5%: the price sits just under the new base. Bear Rs.32 and bull Rs.240 unchanged; one P/E (12x FY28E) for all scenarios; peer multiples still pending from Bloomberg.
- Base needs ~Rs.6 cr of extra borrowing in FY28-FY29 (revolver) as working capital grows with sales.
- Checks: 0 formula errors; all check rows ~0 (<=0.0002) in bear, base and bull; selector back to 2. Sensitivities re-run (qual_sens_v2.json): mgmt fill Rs.176, floor fill Rs.100, no new customer Rs.49.
- Files: model updated in place (QUALIANCE_Model_v2.xlsx); note Qualiance_International_Note_v2.docx (8 pages; v1 untouched). Scripts: qual_base_reset.py, qual_scen.py, qual_sens_v2.py, build_qualiance_note_v2.js.

## Open questions
- Swiss contract structure (tenders? framework agreements? duration?), inspection process and payment terms.
- Restated vs audited differences each year (Rs.1.2 cr in FY26): what was re-allocated?
- Revaluation of land/building (reserve Rs.9.9 cr): when and by whom.

## File versions
- Model: QUALIANCE_Model_v1.xlsx (8-Nov-2026, historicals, untouched); QUALIANCE_Model_v2.xlsx (8-Nov-2026, forecasts); notes: Qualiance_International_Note_v1.docx (8-Nov-2026), Qualiance_International_Note_v2.docx (11-Nov-2026, base reset); evidence: notes/evidence.md

## 24-Nov-2026: management meeting + per-piece / per-machine benchmarks (investor's files in inputs/)
- Meeting (Nov-2026): sales ~60% Swiss government (Armasuisse, customs, SBB, cantons), 20% one US UPF-50 buyer, 20% smaller Swiss/UK. Swiss institutions ~Rs.40-60 cr a year (~Rs.50 cr typical) vs Rs.61.5 cr in FY26; management calls Swiss "mature", own share estimate 25-30% of ~Rs.200 cr. Tenders 60% technical / 40% price, annual orders split across approved suppliers; some awards to 2032, a group re-tenders ~2028. Five SBB tenders (~Rs.10 cr) decided Jan-Feb 2027 (not awarded). New factory = private-label performance wear (Agilitas, Skechers trials; no signed volumes); +600 machines, +1,000 workers on ~340; building ~Mar-2027, commercial output Jul-2027; capex ~Rs.40 cr. Inputs ~80% imported (RHP said ~40%), cash purchases, 8-9 payable days. Broker (HEM) FY28 Rs.131 cr / PAT 24 cr, FY29 Rs.202 cr / 40 cr discussed without an order bridge (= our bull).
- Investor's peer table: price per piece FY26 Pearl Rs.643, Gokaldas India Rs.765, Banswara Rs.831, KPR Rs.175, SP Rs.136; per machine SP Rs.17.3 lakh (FY25), Young Brand Rs.23.2 lakh, Maral Rs.9.8 lakh; Qualiance Rs.31.8 lakh on 240 machines (X post, unverified).
- Our checks: value added per piece Rs.715 -> 1,098 FY24-26 (+54%, same as price): real mix shift, not pass-through. Pieces per machine ~1,240 -> 1,640 (if 240 machines) vs SP ~12,800: complexity, not efficiency. Management's Rs.180 cr peak needs ~Rs.1,960 a piece = ~Rs.35 lakh a machine, above today's Swiss work and 1.5-3.5x peers.
- Model change (Drivers rows 161-180, sheet Unit_Economics; scripts/qual_newunit.py): new unit priced and costed separately. Base Rs.1,100 a piece (bear 800, bull 1,960), materials 54% (56 / 46), labour 22% of revenue (25 / 24); existing-plant labour per piece back to Rs.420/435/450. Garment sales, material and employee cost rows rewired.
- Result: base revenue Rs.73.5 / 102.5 / 130.0 / 154.0 cr; EBITDA margin 19.4 / 16.8 / 16.1 / 16.2%; PAT 9.5 / 10.5 / 12.5 / 15.7; FY28E EPS Rs.7.84; target Rs.94 (-31%) SELL (was Rs.142 HOLD). Bull Rs.214 (+56%; now ~guidance: Rs.149 / 216 / 272 cr), bear Rs.24. Chance of plan in price ~36%. Floor re-based at private-label prices: Rs.71 (old floor Rs.104 kept as text).
- Sensitivities: new price Rs.1,400 -> Rs.105; Rs.1,600 -> Rs.112; Rs.1,960 with brand costs -> Rs.124; management fill at Rs.1,100 -> Rs.113; base at peer 23.2x -> Rs.182 (BUY). Multiple matters as much as the factory.
- Checks: 0 formula errors; balance sheet, cash, PAT and segment checks 0 under bear, base and bull; selector at 2. CMP still NSE close 8-Nov-2026 (NSE blocked from this container) - replace with Bloomberg.
- Note v3 (9 pages, every page checked): Qualiance_International_Note_v3.docx; v2 untouched.

## 29-Nov-2026: model restructure (investor's request; _briefs/MODEL_RESTRUCTURE_BRIEF.md). Note not edited.
- **Restructured** (QUALIANCE_Model_v2.xlsx, saved in place): new tabs Drivers_Bear / Drivers_Base / Drivers_Bull after the engine 'Drivers' (sections A-G and I in engine order; FY24A / FY25A / FY26A / 1HFY27A actuals next to FY27E-FY30E; basis column; snapshot of what each scenario produces, run 29-Nov-2026; FY29E target at the peer P/E). Scenario inputs are blue on their own tab; common inputs blue on Drivers_Base only, green links on Bear / Bull. Engine 'Drivers' (not renamed): bear / base / bull sub-rows are green links to the tabs, grouped and hidden; common inputs link to Drivers_Base; LIVE CHOOSE rows unchanged; note in A4. Section H (industry and guidance memo) left on Drivers. No Drivers_Floor tab: the floor is not a selector scenario but a pasted memo (base with existing plant 80/82% and new-unit fill 12/25/40%), re-run by script. New sheet Valuation_Matrix (investor's JSW layout: P/E, EV/EBITDA, P/BV blocks FY24-FY30E, live off the selector; FY29E at the peer average in yellow; scenario table; peer table). 1HFY27 history: utilisation ~80% is management's figure, so 1HFY27 pieces (~1.8 lakh), realisation (~Rs.1,710) and labour per piece (~Rs.340) are estimates.
- **Proof the rewiring changed nothing:** every cell of every original sheet (2,735 cells) compared before and after under selector 1, 2 and 3: 0 differences (max difference 0), 0 formula errors. The only new cells on old sheets are text (the A4 note and basis text copied to the LIVE rows). After the valuation step, P&L, Segments, Half-yearly, TAM and Unit_Economics are still identical; only Valuations (by design) and Drivers rows 145 / 148 (they read the floor memo, now pasted unrounded) moved.
- **Peers and multiples (Screener, consolidated, NSE close 27-Nov-2026, fetched 29-Nov-2026):** Gokaldas Exports P/E 42.7x, EV/EBITDA 16.7x, P/BV 2.54x; S P Apparels 21.6x, 12.1x, 2.29x. Average (= median) of the two RHP peers: P/E 32.15x -> 32x (L/H 24x / 40x), EV/EBITDA 14.4x -> 14x (11x / 18x), P/BV 2.42x -> 2.4x (1.8x / 3.0x). No discount (the 50% SME discount is removed). Memo peers, not averaged (not in the RHP): KPR Mill 40.0x / 26.6x / 6.7x; Pearl Global 36.3x / 24.2x / 8.0x. Consolidated basis because the RHP used it (S P Apparels 23.21x at Rs.930.45 implies EPS Rs.40.09 = consolidated FY26). Standalone P/E: Gokaldas 26.1x, S P Apparels 25.2x (average 25.7x). EV/EBITDA is computed from Screener figures (market cap + Sep-26 borrowings - cash, over four quarters of operating profit): check on Bloomberg.
- **Targets on FY29E at 32x (CMP Rs.137.10, NSE 8-Nov-2026, kept for Bloomberg; Screener close 27-Nov-2026 Rs.126.00 is a memo):** floor EPS Rs.6.08 -> Rs.195 (+42%); bear EPS Rs.-1.32 (loss) -> P/E n.m. (P/BV 2.4x Rs.141, EV/EBITDA 14x Rs.25); base EPS Rs.9.30 -> Rs.298 (+117%); bull EPS Rs.26.25 -> Rs.840 (+513%). EV/EBITDA cross-check at 14x: base Rs.209.
- **Rating on the base: BUY** (was SELL at 12x FY28E). Nearest line: BUY (+15%), 102 points away; the base turns HOLD above a price of Rs.259 and SELL above Rs.313. **Chance of management's plan in the price: (137.10 - 297.53) / (840.12 - 297.53) = -30%** (the price is below the base). At the old 12x on FY29E the base would be Rs.112 (-19%); at 26x (standalone peer average) Rs.242 (+76%). The multiple now drives the call; the investor will finalise it.
- **Checks:** 0 formula errors; under bear, base and bull: PAT rebuild, balance sheet, cash and segment checks <=0.0001, half-year checks <=0.0002 (rounding of the filing), Valuations C54 (live minus pasted target) 0, tab snapshot vs live P&L 0. Selector back to 2. Sensitivities on the new basis: new-unit price Rs.1,400 -> Rs.351, Rs.1,600 -> Rs.387, Rs.1,960 -> Rs.450; management fill -> Rs.360.
- **Scripts:** qual_restructure.py (tabs and rewiring), qual_restructure_proof.py (dump / compare), qual_restructure_valuation.py (Valuation_Matrix, peers, Valuations), qual_restructure_paste.py (scenario, floor and sensitivity runs; pasted values), qual_restructure_text.py (labels, Sources row 8), qual_restructure_check.py (all scenarios, all checks), qual_restructure_rowmap.json (tab row map). Not committed.

## 29-Nov-2026: simple single-case model v3 (investor's house format)
- Built QUALIANCE_Model_v3.xlsx (scripts/build_v3_model.py) in the format of the investor's JSW Energy model: FinSumm, Assumptions, Financials (P&L, BS, CF, ratios incl. DuPont), Qtrly (half-yearly), Valuation (matrix). Rs. mn. No scenarios.
- Assumptions = notes/assumptions_agreed.md (existing plant 85%, Rs.1,800 +2.5%; new factory Jul-27, 30/50/80%, Rs.1,600 +2.5%; materials 46%/50%; labour Rs.420 +4% / 24%; overheads Rs.70 mn +5% + 3% / Rs.50 mn new; FX 1% of exports; WC days 110-85 / 65-55; capex Rs.320 / 71 mn; 20x FY29E).
- Not discussed, set by me: export share 92% FY27 then 88% (only drives FX gain); IPO cash earning interest 0.4 of FY27; minimum cash Rs.30 mn with a revolver; LT debt amortising Rs.10 mn a year; packing credit Rs.128 mn flat.
- Result: revenue Rs.694 / 1,234 / 1,622 / 2,211 mn; EBITDA margin 17.8 / 16.6 / 17.0 / 18.4%; PAT Rs.79 / 132 / 176 / 281 mn approx; FY29E EPS ~Rs.13.1; target 20x = ~Rs.262 (+91% vs Rs.137.10), BUY. Cross-checks: 12x EV/EBITDA ~Rs.234, 2x P/BV ~Rs.164.
- Checks: 0 formula errors; balance sheet and cash checks 0 in all years; FY26 half-year PAT ties to audited Rs.106.69 mn.

## 29-Nov-2026: note v5 in the investor's report format
- Investor rejected the v4 look ("looks Claude built": rules under headings). Saved his 12-section outline and the PGInvIT format in research/_briefs/REPORT_FORMAT.md; research/_briefs/report_template.docx is his PGInvIT file with the body emptied (styles, numbering, double page border, page numbers kept).
- Qualiance_International_Note_v5.docx (5 pages) built on that template by scripts/build_note_v5.py: key-information table; then Company overview, Business model, Industry, Products, Segments, Historical numbers, Value chain, Growth drivers, Assumptions and forecast, Peer comparison, Outlook and valuation (with why the stock fell and a price chart since listing), Risks (including red flags) and 4 questions for management.
- All numbers come from QUALIANCE_Model_v3.xlsx: TP Rs.262 (20x FY29E EPS Rs.13.1), BUY, +91% on CMP Rs.137.10 (8-Nov); +108% on Rs.126 (27-Nov).
- New industry/trade points added: Swiss industrial tariffs removed from Jan-2024; India-EFTA TEPA in force Oct-2025; India-UK agreement; US tariff risk on the US buyer (16.6% of FY26 sales).
- 29-Nov-2026: note v6 = v5 + a Moat section (investor's request; scripts/build_note_v6.py). Verdict: a narrow moat (approved-supplier status, certified supply chain) around the Swiss work, about 60% of today's sales; no moat in the new brand business. Still 5 pages. Numbers unchanged.
