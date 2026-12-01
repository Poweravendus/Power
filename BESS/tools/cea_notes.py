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
put(wc, 26, 2, 'Database – awarded storage MWh (Projects)'); put(wc, 26, 5, f'=SUM({RNG("Storage MWh")})', fmt=NUM)
put(wc, 27, 2, 'CEA – in operation + under construction + awarded'); put(wc, 27, 5, '=E5+E6+E7', fmt=NUM)
put(wc, 28, 2, 'Gap (CEA less database)', FB); put(wc, 28, 5, '=E27-E26', FB, NUM)
put(wc, 29, 2, 'Gap: merchant / C&I BESS outside tenders, FDRE storage above the tender minimum, and tenders missing from the master.', FI)

# ================================================================ 6. Notes
wn = wb.create_sheet('Notes'); std(wn, {'B': 140})
title(wn, 2, 'Notes – how the database and model are built')
FILL_NOTE = [('Awards with no storage in the tender (11 FDRE/RTC/peak tenders): (1) disclosed planned/built size – IPO prospectus, 20-F, CERC LoA extracts, company releases (cell comment gives source); (2) else contracted MW x ratio (FDRE 2.46, RTC FY26-27 4.0 MWh/MW, Model!P14:P15, blue); (3) zero where supply is not BESS (ReNew SJVN FDRE-3 RE-only; Adani MSEDCL RTC inferred thermal-bundled). Bid configurations in CERC orders are tender floors (0.25 MWh/MW) and are not used. Greenko ISTS-VII peak (pumped hydro) and ACME NTPC FDRE-II 54 MW (declined) removed.', False)] if FILLED else []
lines = [('Projects', True),
 ('One row per winning bid in storage-linked tenders (standalone BESS, Solar/Hybrid + ESS, FDRE, peak power, RTC) from Renewable_All_Bids_Master. Pumped hydro excluded.', False),
 ('Developer: top 10 by storage MWh awarded are named; all others grouped as "Others". Contracted MW = RE / delivery capacity won (standalone: = storage MW).', False),
 ('Storage MWh: standalone = MW won x tender duration; RE + storage = MW won x (tender MWh / tender MW). Where the tender states no storage, MW from the master x assumed hours (blue, Model!D7).', False),
 ] + FILL_NOTE + [
 ('Tariff: standalone in Rs lakh/MW/month (normalised from mixed formats in the master); RE + storage in Rs/kWh as bid.', False),
 ('Standalone Rs/unit: converted with the BESS_PSP_Master method (sheet BESS rows 56-70) – storage cost and incl.-charging cost; inputs at Model!N6:P11.', False),
 ('', False), ('Operational', True),
 ('Commissioned BESS project / phase-wise from company exchange filings (ACME Reg.30), results releases, 6-K (ReNew) and trade press (Mercom, JMK/IEEFA, pv magazine). CEA operational figure not used.', False),
 ('"In tender DB? = Y" rows are tender-linked and knock off that player\'s awarded pipeline; merchant, utility-owned and discom pilots do not. Include flag (blue) lets you drop low-confidence rows.', False),
 ('', False), ('Model', True),
 ('Installed base = commissioned to 12-Nov-26 + forecast. Forecast = remaining awarded storage (FIFO by SCOD) x completion % x delay profile (blue), separately for standalone and RE + storage.', False),
 ('Outside tenders: Adani Khavda merchant build (guidance-based, blue) and other merchant / C&I / discom-owned (blue). Unawarded tenders use CEA tender-stage volumes by CEA expected year; winners unknown.', False),
 ('MW: stated storage MW; where only MWh is known, MW = MWh / assumed hours (blue). ACME pipeline uses the company-stated ~17 GWh contracted (database has FDRE tender minimum).', False),
 ('', False), ('Caveats', True),
 ('FDRE storage in tenders is a minimum; developers often install more (ACME: ~17 GWh contracted vs ~9 GWh in this database).', False),
 ('No project-level status (PPA/BESPA, commissioning) exists in the master or the CEA report; the delay profiles stand in for it until status is researched.', False),
 ('House format: Arial 9, 12pt rows, width 8, gridlines off, #,##0; text columns widened and tariffs at 2 decimals by design. Black = data, blue = assumptions, green = links to CEA_Status.', False)]
for i, (t_, b) in enumerate(lines): put(wn, 4 + i, 2, t_, FB if b else F)
