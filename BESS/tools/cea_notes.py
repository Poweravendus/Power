# ================================================================ 5. CEA status (reference / cross-check)
wc = wb.create_sheet('CEA_Status'); std(wc, {'B': 46})
title(wc, 2, 'CEA – Status of BESS in India (>= 1 MWh) as on 30.09.2026 (data: India Energy Storage Alliance)')
header(wc, 4, 2, ['Category', 'Projects', 'MW', 'MWh'])
CEA1 = [('In operation (incl. grid-connected merchant)', 19, 5317.85, 14543.20), ('Under construction (PPA/BESPA signed)', 63, 27730.24, 78963.92),
        ('Awarded (PPA not yet signed)', 28, 9696.50, 28913.70), ('In tender stage (incl. FDRE storage not finalised)', 85, 20380.31, 76020.84)]
for i, (a, b, c_, d_) in enumerate(CEA1):
    put(wc, 5 + i, 2, a); put(wc, 5 + i, 3, b, fmt=NUM); put(wc, 5 + i, 4, c_, fmt=NUM); put(wc, 5 + i, 5, d_, fmt=NUM)
put(wc, 9, 2, 'Total', FB)
for c in (3, 4, 5): put(wc, 9, c, f'=SUM({L(c)}5:{L(c)}8)', FB, NUM)
put(wc, 12, 2, 'Year-wise present and expected BESS installed capacity – additions by year (CEA estimate on MoP timelines)', FB)
header(wc, 13, 2, ['Year', 'Operational MW', 'Operational MWh', 'Under constr. MW', 'Under constr. MWh', 'Awarded MW', 'Awarded MWh', 'Tender MW', 'Tender MWh', 'Total MW', 'Total MWh'])
CEA2 = [('Up to Mar-25', 84.50, 215.60, 0, 0, 0, 0, 0, 0), ('FY26', 193.35, 574.60, 0, 0, 0, 0, 0, 0),
        ('FY27', 5040.00, 13753.00, 7117.80, 17511.00, 0, 0, 0.90, 3.00), ('FY28', 0, 0, 17487.44, 49877.92, 3052.00, 10993.70, 2741.00, 12839.00),
        ('FY29', 0, 0, 3125.00, 11575.00, 5144.50, 11920.00, 14388.41, 50178.84), ('FY30', 0, 0, 0, 0, 1500.00, 6000.00, 3250.00, 13000.00)]
for i, row in enumerate(CEA2):
    rr = 14 + i; put(wc, rr, 2, row[0])
    for j, v in enumerate(row[1:]): put(wc, rr, 3 + j, v, fmt=NUM)
    put(wc, rr, 11, f'=C{rr}+E{rr}+G{rr}+I{rr}', fmt=NUM); put(wc, rr, 12, f'=D{rr}+F{rr}+H{rr}+J{rr}', fmt=NUM)
put(wc, 20, 2, 'Total', FB)
for c in range(3, 13): put(wc, 20, c, f'=SUM({L(c)}14:{L(c)}19)', FB, NUM)
put(wc, 21, 2, 'Check: total MWh ties to table 1 (should be 0)', FI); put(wc, 21, 12, '=L20-E9', FI, NUM)
put(wc, 23, 2, 'Source: CEA, "Status of development and deployment of BESS in India as on 30.09.2026" (cea.nic.in dashboard report). Aggregate only – no project list.', FI)
put(wc, 25, 2, 'Reconciliation with the tender database (MWh)', FB)
put(wc, 26, 2, 'Database – awarded storage MWh (Projects)'); put(wc, 26, 5, f'=SUM({RNG("SB", "Storage MWh")})+SUM({RNG("RS", "Storage MWh")})', fmt=NUM)
put(wc, 27, 2, 'CEA – in operation + under construction + awarded'); put(wc, 27, 5, '=E5+E6+E7', fmt=NUM)
put(wc, 28, 2, 'Gap (CEA less database)', FB); put(wc, 28, 5, '=E27-E26', FB, NUM)
put(wc, 29, 2, 'Gap: merchant / C&I BESS outside tenders, FDRE storage above the tender minimum, and tenders missing from the master.', FI)

# ================================================================ 6. Notes
wn = wb.create_sheet('Notes'); std(wn, {'B': 140})
title(wn, 2, 'Notes – how the database and model are built')
lines = [('Project sheets', True),
 ('Standalone BESS and RE + Storage (solar/hybrid + ESS, FDRE, peak, RTC): one row per winning bid from Renewable_All_Bids_Master. Pumped hydro excluded (Greenko ISTS-VII peak removed); ACME NTPC FDRE-II 54 MW removed (declined).', False),
 ('Developer: top 10 groups by storage MWh across both sheets are named; all others are "Others".', False),
 ('Storage: MWh and duration (hours) are entered; MW = MWh / hours. Standalone = MW won x tender duration; RE + storage = MW won x (tender MWh / tender MW), rounded to whole MWh. Tender gives storage MW only: MWh = MW x 4h (Inputs D5, blue).', False),
 ('No storage in tender (11 FDRE/RTC/peak tenders): disclosed planned/built size (cell comment gives source) > contracted MW x ratio (Inputs D6:D7, blue) > zero where supply is not BESS (ReNew SJVN FDRE-3 RE-only; Adani MSEDCL RTC inferred thermal-bundled).', False),
 ('Award month from the master (NTPC FDRE-II, SJVN FDRE-3 corrected to LoA date; RTC-1 approximated). Award FY, SCOD and SCOD FY are formulas: SCOD = award month + 18-month PPA/BESPA signing lag (incl. typical slippage; calibrated towards the CRISIL FY27-28 view) + 18 months (standalone) / 24 months (RE + storage), Inputs D11:D13.', False),
 ('', False), ('Operational', True),
 ('Commissioned BESS project / phase-wise from company exchange filings, results releases, 6-K (ReNew) and trade press (Mercom, JMK/IEEFA, pv magazine). CEA operational figure not used.', False),
 ('"In tender DB? = Y" rows are tender-linked and reduce that player\'s awarded pipeline in Model; merchant, utility-owned and discom pilots do not.', False),
 ('', False), ('Model', True),
 ('Historical = Operational by COD. Future = awarded storage not yet built, added in its Expected COD FY (SCOD; if SCOD has passed, as-of + 6 months). No delay or completion haircuts; no further merchant build.', False),
 ('Data fixes (Dec-26): O2 Power SECI FDRE-VI corrected to 200 MW / 800 MWh (master had full 2,000 MW / 8,000 MWh tender); duplicate SECI ISTS-XVII entry, cancelled Reliance SECI BESS-2 award and Greenko NTPC 3 GWh pumped hydro removed. Company-guided COD overrides in blue with comments (ReNew FY27 -> FY28; Reliance ISTS-XVII -> FY30 on grid date).', False),
 ('ACME reconciled to its Q2FY27 presentation: 2 awards added (Sun Power 320 MW SJVN FDRE; Urja One 250 MW NHPC FDRE), built sizes from filings (SJVN FDRE-I, NHPC Neemri, TPDDL), RUMSL 300 -> 220 MW, REMCL 100 MW removed; undisclosed FDRE storage scaled (Inputs D21) so ACME ties to ~20 GWh.', False),
 ('Future awards are allocated to players by their share of FY25-FY27 awards (Future Awards sheet, overwritable). Own build outside tenders: Adani Khavda only (punched, sources on Future Awards sheet).', False),
 ('Future awards: total awards per year punched in Model section 1 (FY27 42.5 GWh incl. 28.5 awarded to date; FY28 42 GWh from the remaining CEA tender pipeline x 80%; 40 GWh/yr from FY29). Future part = total less awards already in the project sheets, so new awards reduce it. The Future Awards sheet lays them out as H1/H2 rows with derived COD, read by the same lookup as awarded projects (Developer = Not yet awarded). Adani Green stays at its built merchant capacity.', False),
 ('', False), ('Caveats', True),
 ('FDRE storage in tenders is a minimum; developers often install more (ACME: ~17 GWh contracted vs ~10.5 GWh in this database).', False),
 ('Tariffs are out of scope for now (capacity only); tariff data stays in data/projects_base.json for later.', False),
 ('House format: Arial 9, 12pt rows, gridlines off. Black = data, blue = assumptions / estimates, green = links.', False)]
for i, (t_, b) in enumerate(lines): put(wn, 4 + i, 2, t_, FB if b else F)
