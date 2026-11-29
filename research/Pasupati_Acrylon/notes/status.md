# Pasupati Acrylon Ltd (BSE 500456 | NSE PASUPTAC) - status

## Files (versions)
- PASUPTAC_Model_v1.xlsx - historicals FY17A-FY26A + 12 quarters (Q3FY24-Q2FY27), segments, sources. Recalc: 0 errors. 28-Nov-2026.
- PASUPTAC_Model_v2.xlsx - adds Drivers (selector C3: 1 bear, 2 base, 3 bull, 4 floor memo), TAM, Unit_Economics, Valuations; FY27E-FY30E. Recalc: 0 errors; all checks 0 in floor/bear/base/bull; selector left at 2.
- Pasupati_Acrylon_Note_v1.docx - 7 pages. 28-Nov-2026.
- exhibits/exhibit1_fibre_and_segments.png
- scripts/: fetch_docs.sh, list_*.txt, price_csv.py, pg.py, fp.py, pal_data.py, pal_build_model.py, pal_run.py, pal_exhibit.py, pal_note_v1.py, model_map.json, run_results_28Nov2026.json
- Pack: scratchpad packs/pasupati/out/Pasupati-Acrylon-Investor-Docs.zip

## Rebuild
WARNING (29-Nov-2026): do NOT run the rebuild below - it would undo the 28-Nov final-check fixes and the 29-Nov restructure. Edit the saved model in place; scenario runner is now scripts/rs_run.py (pal_run.py pastes the old FY28E layout).
python3 scripts/pal_build_model.py . both && python3 scripts/pal_run.py PASUPTAC_Model_v2.xlsx scripts/model_map.json scripts/run_results_28Nov2026.json && python3 scripts/pal_exhibit.py PASUPTAC_Model_v2.xlsx exhibits && python3 scripts/pal_note_v1.py

## Decisions (dated)
- 28-Nov-2026: Business lines verified from documents: acrylic staple fibre/tow/tops (42,000 MTPA), CPP film only (10,000 MTPA; no BOPP), and a THIRD segment the brief did not mention - 150 KLPD grain ethanol distillery (COD 24/25-Mar-2025; consents for 180 KLPD). Ethanol is 32% of FY26 revenue, so it is modelled as its own engine.
- 28-Nov-2026: Promoter is Vineet Jain family (not Jindal). PICUP (UP state corporation) 5.03% is classed as promoter.
- 28-Nov-2026: Standalone basis (no subsidiaries). FY17 = Ind AS comparative in AR FY18. Revenue shown net of excise for FY17-FY18.
- 28-Nov-2026: ACN per kg is derived: ACN consumed / fibre produced; implied ACN price uses 0.889 kg ACN per kg fibre, calibrated to the two CARE ACN prices (FY21 Rs.97.47, FY22 Rs.171.57) - matches to 0.1 Rs/kg.
- 28-Nov-2026: Segment EBITDA = segment result + segment depreciation - other income allocated on revenue (segment results include other income).
- 28-Nov-2026: No management numeric guidance exists (no calls/presentations). Bull = stated capacities at target utilisation (fibre/CPP 95%, ethanol 180 KLPD, 240 KLPD from FY29 per CARE "envisaged") with today's spreads held.
- 28-Nov-2026: Floor = FY26 volumes at mid-cycle per-kg margins + only the allocated ethanol (ESY27 50,745 KL; nothing after Oct-2027).
- 28-Nov-2026: P/E 7.5x FY28E for all scenarios (Vardhman Acrylics 7.1x, Gulshan Polyols 5.8x, Cosmo First 15.5x; PAL own median 7.6x). Peer P/E from Screener - to be checked on Bloomberg.
- 28-Nov-2026: Anti-dumping duty: DGTR final findings 18-Aug-2025 recommended duty (PAL co-applicant); NOT notified by the Finance Ministry (Indian Acrylics AR FY26, Sep-2026). Treated as NOT in force in base; bull assumes today's spreads hold (duty or tight supply); bear = imports rise.
- 28-Nov-2026: Base FY28E sits 38% of the way from floor to bull on EBITDA (FY27E 33%, FY29-30E ~17-21% because bull adds an unapproved 240 KLPD). Kept: we do not price capacity no one has approved.

## Result (base, 28-Nov-2026)
CMP Rs.67.95 (27-Nov close) | Mcap Rs.606 cr | FY28E EPS Rs.10.26 | TP Rs.77 at 7.5x | +13.3% | HOLD (borderline, 1.7 pts from BUY) | Bear Rs.15 | Bull Rs.115 | Floor Rs.54 | Chance in price -23%.

## First questions the numbers raise
1. Fibre PBIT margin 18.3% in H1FY27 vs 8.9% 10-yr average: why?
2. Inventory Rs.103 cr (Mar-26) -> Rs.195 cr (Sep-26).
3. Distillery revenue H1FY27 Rs.133 cr vs Rs.171 cr H1FY26 despite 180 KLPD consents.
4. MD pay Rs.4.76 cr (+90%), commission up to 5% of profit, postal ballot to exceed Rs.5 cr; zero dividends.

## Open questions / gaps
- No investor presentations or call transcripts exist (company does not hold them).
- NSE API blocked from container (301 redirect); BSE api blocked; used company website + BSE AnnPdfOpen + Screener.
- Daily prices only for the last 12 months (Screener); weekly before that.
- CPP volumes FY18-FY19 not disclosed; fibre exports FY23-FY24 tonnes not disclosed; quarterly volumes never disclosed.
- ESY 2025-26 ethanol allocation not found; 240 KLPD plan has no board disclosure.
- Anti-dumping status after Aug-2025 to be checked on CBIC.
- Peer volumes (films) and peer multiples: to be checked on Bloomberg.

## 29-Nov-2026: model restructure (investor request, _briefs/MODEL_RESTRUCTURE_BRIEF.md)
- Edited PASUPTAC_Model_v2.xlsx in place (same file name; backup of the file as received in scratchpad pal_rs/bak/). Note NOT edited.
- New tabs right after the engine sheet: Drivers_Bear, Drivers_Base, Drivers_Bull, Drivers_Floor. Columns FY22A-FY26A, H1FY27A, FY27E-FY30E, 10-yr average FY17-FY26A (memo), basis/source. Scenario drivers blue on each tab; common drivers blue on Drivers_Base only (green links elsewhere); history = green links to P&L/BS/CF/Ratios/Segments/Quarterly (FY26 bank charges Rs.2.19 cr the only blue history input). Derived rows (volume, realisation, spread, EBITDA per kg/litre, segment revenue/EBITDA/margins, employee cost, power and fuel, depreciation, net fixed assets) are calculated on each tab. Bottom: "What this scenario produces" snapshot (run 29-Nov-2026) + FY29E target + a CHECK that the tab's EBITDA equals the snapshot.
- Engine 'Drivers' (not renamed): bear/base/bull/floor sub-rows are green links to the tabs, grouped and hidden; common inputs link to Drivers_Base; CHOOSE rows unchanged; note in A2; selector Drivers!C3.
- Proof: before vs after rewiring, all four scenarios, every cell of the original sheets: 3,053 numeric cells per scenario, 0 differences (max |diff| 0.0); only Drivers!A1 text changed. After the valuation changes, every non-valuation sheet still identical (2,924 numeric cells per scenario, 0 differences).
- Valuation basis: FY29E EPS x plain peer-average trailing P/E, no discount, same in every scenario. Peers in the average = the three the model already used for its multiple: Vardhman Acrylics (fibre) 7.07x, Gulshan Polyols (grain ethanol) 5.78x, Cosmo First (films) 15.5x. Screener standalone pages, 27-Nov-2026 close, read 29-Nov-2026. Average 9.45x -> M = 9x (L 7x, H 11x); median 7.07x (memo). EV/EBITDA (derived from Screener: mcap + borrowings - cash - liquid investments, Sep-26, / TTM operating profit): 3.8x, 3.8x, 10.0x (Cosmo investments = subsidiaries, not netted) -> avg 5.9x -> M = 6.0x. P/BV 1.21x, 1.22x, 1.51x -> avg 1.31x -> M = 1.3x. Out of the average (memo only): Indian Acrylics and Jindal Poly (n.m.), Polyplex, Uflex, Globus (reference only in v2, unlike businesses). All to be checked on Bloomberg.
- New sheet Valuation_Matrix (JSW layout, FY24A-FY30E, P/E, EV/EBITDA, P/BV; FY29E at M in yellow; live off the selector) + mid-cycle memo + peer table + pasted scenario table. Valuations points to FY29E at the peer-average P/E (linked to the matrix); EV/EBITDA cross-check on FY29E EBITDA less FY28E net debt; tables re-pasted; new CHECK row live vs pasted target.
- CMP Rs.67.95 (27-Nov-2026 close) kept; Screener close Rs.68.0 (27-Nov-2026) as memo.
- New targets (FY29E EPS x 9x): Floor (memo) Rs.70 (EPS 7.74, +2.5%) | Bear Rs.15 (EPS 1.65, -78.2%) | Base Rs.89 (EPS 9.85, +30.5%) | Bull Rs.160 (EPS 17.82, +136.0%). Rating BUY on base, 15.5 pts above the BUY line (was HOLD at 7.5x FY28E, Rs.77). Chance of management's plan in the price = (67.95 - 88.67) / (160.39 - 88.67) = -29%. Cross-checks on base: EV/EBITDA 6.0x Rs.106; P/BV 1.3x Rs.104; mid-cycle memo (10-yr avg EBITDA margin 8.0%) Rs.65.
- The move from HOLD to BUY is mechanical: higher multiple (9x vs 7.5x, Cosmo First's 15.5x lifts the average; median is 7.07x) and one more year of earnings in the basis (FY29E EPS 9.85 vs FY28E 10.26 - base EPS actually falls). At the median 7x the base target is Rs.69 (+1.5%, HOLD).
- Checks: recalc 0 errors (4,380 formulas). Selector run at 1 bear, 2 base, 3 bull, 4 floor: 195 CHECK cells each, all exactly 0 (Drivers rows 97-98 are sign tests, not zero tests). Selector left at 2.
- Scripts (scripts/): rs_peers_screener.py (peer multiples -> peers_screener_29Nov2026.json), rs_scen_dump.py (run all scenarios, dump cells and checks), rs_build_tabs.py (tabs + engine rewiring), rs_compare.py (before/after proof), rs_valuation.py (Valuation_Matrix + Valuations), rs_run.py (runner and pastes -> run_results_29Nov2026.json). Order: rs_build_tabs -> rs_scen_dump + rs_compare -> rs_valuation -> rs_run -> rs_scen_dump.
- Still open for the lead: floor memo (Rs.70) sits above bear (Rs.15) and now above CMP (final-check L1); peer multiples to be checked on Bloomberg; note to be updated after the investor finalises the multiple.
