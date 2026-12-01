# ================================================================ 3. Operational (open sources)  +  4. Model (MW & MWh, player-wise)
D_ = datetime.datetime
OPS = [  # player (as first researched), owner, project, state, type, model group, route, in tender DB, MW stated, hrs if MW n/a, MWh, COD, include, conf, source
 ('Acme','ACME Solar','Suryodaya, Pokhran – Ph I','Rajasthan','Standalone','Standalone BESS','Merchant','N',19,None,38,D_(2026,2,25),1,'High','ACME Reg.30 25-Feb-26'),
 ('Acme','ACME Solar','Suryodaya – Ph II-IV','Rajasthan','Standalone','Standalone BESS','Merchant','N',152,None,323.14,D_(2026,3,23),1,'High','ACME Reg.30 03/11/23-Mar-26'),
 ('Acme','ACME Solar','Suryodaya – Ph V-VI','Rajasthan','Standalone','Standalone BESS','Merchant','N',114,None,240.76,D_(2026,4,13),1,'High','ACME Reg.30 06/13-Apr-26'),
 ('Acme','ACME Solar','Suryodaya – energy add-on','Rajasthan','Standalone','Standalone BESS','Merchant','N',0,None,240.72,D_(2026,6,30),1,'High','ACME Reg.30 01-Jul-26'),
 ('Acme','ACME Solar','Suryodaya – energy add-on','Rajasthan','Standalone','Standalone BESS','Merchant','N',0,None,160.512,D_(2026,7,20),1,'High','ACME Reg.30 20-Jul-26'),
 ('Acme','ACME Solar','Suryodaya – add-on (300 MW / 1,354 MWh complete)','Rajasthan','Standalone','Standalone BESS','Merchant','N',15,None,240.752,D_(2026,8,27),1,'High','ACME Reg.30 27-Aug-26'),
 ('Acme','ACME Solar','Sun Power, Badi Sid – Ph I-III','Rajasthan','FDRE-linked','RE + storage','Tender-linked','Y',100,None,481.50,D_(2026,3,31),1,'High','ACME Reg.30 06/31-Mar-26'),
 ('Acme','ACME Solar','Sun Power – Ph IV-V','Rajasthan','FDRE-linked','RE + storage','Tender-linked','Y',66.67,None,320.96,D_(2026,4,6),1,'High','ACME Reg.30 01/06-Apr-26'),
 ('Acme','ACME Solar','Sun Power – 2 tranches','Rajasthan','FDRE-linked','RE + storage','Tender-linked','Y',66.67,None,320.96,D_(2026,5,11),1,'High','ACME Reg.30 11-May-26'),
 ('Acme','ACME Solar','Sun Power – final (300 MW / 1,404 MWh)','Rajasthan','FDRE-linked','RE + storage','Tender-linked','Y',66.66,None,280.90,D_(2026,6,12),1,'High','ACME Reg.30 01/12-Jun-26'),
 ('Acme','ACME Solar','Surya Power, Jaimalsar – Ph I-III','Rajasthan','FDRE-linked','RE + storage','Tender-linked','Y',107.14,None,481.44,D_(2026,3,29),1,'High','ACME Reg.30 23/24/29-Mar-26'),
 ('Acme','ACME Solar','Surya Power – Ph IV-V','Rajasthan','FDRE-linked','RE + storage','Tender-linked','Y',68.08,None,305.95,D_(2026,4,29),1,'High','ACME Reg.30 13/29-Apr-26'),
 ('Acme','ACME Solar','Surya Power – final (245.5 MW / 1,103 MWh)','Rajasthan','FDRE-linked','RE + storage','Tender-linked','Y',70.31,None,316.01,D_(2026,5,28),1,'High','ACME Reg.30 11-May-26; SolarQuarter 28-May-26'),
 ('Acme','ACME Solar','Greentech Seventh, Kelan – Ph I-III (SJVN FDRE)','Rajasthan','FDRE','RE + storage','Tender-linked','Y',159.58,None,638.32,D_(2026,9,30),1,'High','ACME Reg.30 14/17/30-Sep-26 (discharge MWh)'),
 ('Acme','ACME Solar','Greentech Seventh, Kelan','Rajasthan','FDRE','RE + storage','Tender-linked','Y',35.77,None,143.08,D_(2026,10,27),1,'High','ACME Reg.30 27-Oct-26'),
 ('Acme','ACME Solar','Sigma Urja, Neemri – Ph I (FDRE)','Rajasthan','FDRE','RE + storage','Tender-linked','Y',53.73,None,222.969,D_(2026,9,30),1,'High','ACME Reg.30 30-Sep-26'),
 ('Acme','ACME Solar','Sigma Urja – 2 tranches','Rajasthan','FDRE','RE + storage','Tender-linked','Y',105.93,None,441.29,D_(2026,10,31),1,'High','ACME Reg.30 23/31-Oct-26'),
 ('ReNew','ReNew','Not disclosed (FY26 addition)','Not stated','RE + storage','RE + storage','Tender-linked','Y',25,None,100,D_(2026,3,31),1,'High','ReNew 6-K 15-Apr-26'),
 ('ReNew','ReNew','Balance to 100 MW / 250 MWh at 30-Sep-26 (Koppal peak?)','Karnataka','RE + storage','RE + storage','Tender-linked','Y',75,None,150,D_(2026,9,30),1,'Med','ReNew 6-K 2-Nov-26 (date of balance not disclosed)'),
 ('Serentica','Serentica','Bikaner – Ph 1','Rajasthan','FDRE / C&I RTC','RE + storage','Tender-linked','Y',50,None,200,D_(2026,8,5),1,'Med','Saur Energy 5-Aug-26; Energy-Storage.news 10-Aug-26'),
 ('NLC','NLC India','South Andaman 20 MW solar + BESS','Andaman & Nicobar','Solar + ESS','RE + storage','Utility-owned','N',None,4,8,D_(2020,6,30),1,'Med','Mercom; ANI'),
 ('Adani Green','Adani Green','Khavda – tranche 1','Gujarat','Co-located merchant','Standalone BESS','Merchant','N',None,3,1376,D_(2026,3,31),1,'High','AGEL; Mercom 26-May-26 (dispatchable basis; 1.58 GWh installed)'),
 ('Adani Green','Adani Green','Khavda – ARE36/37/43','Gujarat','Co-located merchant','Standalone BESS','Merchant','N',None,3,1990,D_(2026,5,26),1,'High','Mercom 26-May-26'),
 ('Adani Green','Adani Green','Khavda – ARE43','Gujarat','Co-located merchant','Standalone BESS','Merchant','N',None,3,185,D_(2026,6,30),1,'High','JMK/IEEFA Jun-26; AGEL Q1FY27 3,551 MWh'),
 ('Adani Green','Adani Green','Khavda – ARE35/AGE27B/AGE27C','Gujarat','Co-located merchant','Standalone BESS','Merchant','N',None,3,3081,D_(2026,9,30),1,'High','AGEL Q2FY27 (6,632 MWh at 30-Sep-26); psuconnect 1-Oct-26'),
 ('Others','IndiGrid','Kilokari BESS (BRPL), Delhi','Delhi','Standalone','Standalone BESS','Discom contract','N',20,None,40,D_(2025,3,31),1,'High','powerline 8-Apr-25'),
 ('Others','IndiGrid','Gujarat BESS (GUVNL, 12-yr BESPA)','Gujarat','Standalone','Standalone BESS','Tender-linked','Y',180,None,360,D_(2026,5,7),1,'High','pv magazine India 11-May-26 (partial COD Mar-26, size n.a.)'),
 ('Others','IndiGrid','Rajasthan BESS (NVVN VGF)','Rajasthan','Standalone','Standalone BESS','Tender-linked','Y',250,None,500,D_(2026,10,27),1,'High','NTPC/IndiGrid filings 29-Oct / 5-Nov-26'),
 ('Others','Opera Green Yana','Mulleria, Kasaragod (NHPC VGF, KSEB)','Kerala','Standalone','Standalone BESS','Tender-linked','Y',15,None,60,D_(2026,10,16),1,'Med','Onmanorama 22-Oct / 8-Nov-26 (formal COD pending)'),
 ('Others','Tata Power','Kalasar, Bikaner FDRE (SJVN FDRE-I)','Rajasthan','FDRE','RE + storage','Tender-linked','Y',None,4,115,D_(2026,8,24),1,'High','Tata Power 24-Aug-26'),
 ('Others','Tata Power (Mumbai discom)','Mahalaxmi / Saki / Mankhurd','Maharashtra','Discom-owned','Standalone BESS','Discom-owned','N',None,2,60,D_(2026,11,6),1,'High','Tata Power 6-Nov-26'),
 ('Others','SECI (Tata Power EPC)','Rajnandgaon 100 MW solar + BESS','Chhattisgarh','Solar + ESS','RE + storage','Utility-owned','N',40,None,120,D_(2024,3,12),1,'High','Tata Power 12-Mar-24'),
 ('Others','AES / TPDDL','Rohini substation pilot','Delhi','Standalone','Standalone BESS','Discom-owned','N',10,None,10,D_(2019,2,28),1,'High','Energy-Storage.news 2019'),
 ('Others','Juniper Green','Bikaner-I merchant','Rajasthan','Merchant','Standalone BESS','Merchant','N',50,None,60,D_(2025,12,26),1,'Med','powerline 26-Dec-25'),
 ('Others','Juniper Green','Bikaner-I balance','Rajasthan','Merchant','Standalone BESS','Merchant','N',0,None,40,D_(2026,1,23),1,'Med','Mercom Jan-26'),
 ('Others','Juniper Green','Fatehgarh (implied by 503 MWh operational at Jun-26)','Rajasthan','Merchant','Standalone BESS','Merchant','N',None,4,400,D_(2026,6,30),1,'Low','Juniper IPO disclosure; no commissioning release'),
 ('Others','Juniper Green','Bikaner-II merchant','Rajasthan','Merchant','Standalone BESS','Merchant','N',50,None,100.64,D_(2026,9,30),1,'Med','JMK/IEEFA Oct-26'),
 ('Others','Pace Digitek','MSEDCL substation BESS pilot – first site','Maharashtra','Standalone (distributed)','Standalone BESS','Discom contract','N',10,None,20,D_(2025,9,26),1,'Med','Pace disclosure; JMK'),
 ('Others','Pace Digitek','MSEDCL pilot – to 220 MW / 440 MWh','Maharashtra','Standalone (distributed)','Standalone BESS','Discom contract','N',210,None,420,D_(2026,7,31),1,'Med','JMK/IEEFA Aug-26'),
 ('Others','BSPGCL (L&T EPC)','Kajra Ph-I, Lakhisarai','Bihar','Solar + ESS','RE + storage','Utility-owned','N',None,4,254,D_(2026,1,7),1,'High','pv magazine India 7-Jan-26'),
 ('Others','Not disclosed (GEON EPC)','Phalodi C&I open access','Rajasthan','C&I','Standalone BESS','C&I','N',10,None,20,D_(2026,9,30),1,'Med','JMK/IEEFA Oct-26'),
 ('Others','TPREL (EPC for third parties)','Unnamed customers – excluded (owner unknown / double count risk)','Not stated','C&I','Standalone BESS','C&I','N',None,2,60,D_(2026,9,30),0,'Low','Tata Power Q2FY27 release'),
]
# owner -> database group, so a player moves in/out of the named list with the Projects top 10
OWN2GRP = {'ACME Solar': 'Acme', 'ReNew': 'ReNew', 'Serentica': 'Serentica', 'NLC India': 'NLC', 'Juniper Green': 'Juniper',
           'Tata Power': 'Tata Power', 'Tata Power (Mumbai discom)': 'Tata Power', 'IndiGrid': 'IndiGrid', 'Pace Digitek': 'Pace Digitek'}
wo = wb.create_sheet('Operational'); std(wo, {'B': 12, 'C': 22, 'D': 46, 'E': 13, 'F': 16, 'G': 14, 'H': 13, 'I': 8, 'N': 10, 'Q': 8, 'R': 52})
title(wo, 2, 'Commissioned BESS in India – project / phase-wise from open sources (company filings, releases, trade press) – to 12-Nov-26')
put(wo, 3, 2, 'CEA operational figure is NOT used. Blue = judgement (hours where MW not disclosed; include flag). MWh on discharge basis.', FI)
OC = ['Player', 'Owner / group', 'Project / phase', 'State', 'Type', 'Model group', 'Route', 'In tender DB?', 'MW (stated)', 'Hours if MW n.a.', 'MW', 'MWh', 'COD', 'COD FY', 'Include (1/0)', 'Confidence', 'Source']
header(wo, 4, 2, OC); OCc = {n: 2 + i for i, n in enumerate(OC)}
o0 = 5
for i, rw in enumerate(OPS):
    rr = o0 + i
    pl, own, prj, st, ty, mg, route, indb, mw, hrs, mwh, cod, inc, conf, src = rw
    grp = OWN2GRP.get(own, pl)
    pl = grp if grp in TOP else ('Adani Green' if own == 'Adani Green' else 'Others')
    for n, v in (('Player', pl), ('Owner / group', own), ('Project / phase', prj), ('State', st), ('Type', ty), ('Model group', mg), ('Route', route), ('In tender DB?', indb), ('Confidence', conf), ('Source', src)):
        put(wo, rr, OCc[n], v)
    put(wo, rr, OCc['MW (stated)'], mw, fmt=NUM)
    put(wo, rr, OCc['Hours if MW n.a.'], hrs, FBLUE, DEC1)
    put(wo, rr, OCc['MWh'], mwh, fmt=NUM)
    j_, k_, m_ = (f"{L(OCc[n])}{rr}" for n in ('MW (stated)', 'Hours if MW n.a.', 'MWh'))
    put(wo, rr, OCc['MW'], f'=IF(ISNUMBER({j_}),{j_},IF(N({k_})>0,{m_}/{k_},0))', fmt=NUM)
    put(wo, rr, OCc['COD'], cod, fmt='dd-mmm-yy')
    put(wo, rr, OCc['COD FY'], f'=YEAR({L(OCc["COD"])}{rr})+IF(MONTH({L(OCc["COD"])}{rr})>3,1,0)', fmt='0')
    put(wo, rr, OCc['Include (1/0)'], inc, FBLUE, '0')
o1 = o0 + len(OPS) - 1
tr = o1 + 1
put(wo, tr, 2, 'Total (included rows)', FB)
for n in ('MW', 'MWh'):
    c = L(OCc[n]); put(wo, tr, OCc[n], f'=SUMIFS({c}{o0}:{c}{o1},${L(OCc["Include (1/0)"])}${o0}:${L(OCc["Include (1/0)"])}${o1},1)', FB, NUM)
wo.freeze_panes = 'E5'; wo.auto_filter.ref = f'B4:{L(OCc["Source"])}{o1}'
def OR(n): return f"Operational!${L(OCc[n])}${o0}:${L(OCc[n])}${o1}"
def ops_sum(metric, extra='', upto=None):
    s = f'SUMIFS({OR(metric)},{OR("Include (1/0)")},1{extra}'
    if upto: s += f',{OR("COD")},"<="&DATE({upto[0]},{upto[1]},{upto[2]})'
    return s + ')'
CUT = (2026, 11, 12)

# ---------------------------------------------------------------- Model
wm = wb.create_sheet('Model'); std(wm, {'B': 50, 'C': 14})
title(wm, 2, 'India BESS – installed base (open-source actuals) and forecast to FY32E, player-wise, MWh and MW')
put(wm, 3, 2, 'Blue = assumption; green = link. Actuals = Operational sheet (bottom-up, not CEA). Forecast = each player\'s remaining awarded pipeline (Projects) x completion x delay, + merchant build + tenders not yet awarded.', FI)
section(wm, 5, 'A. Assumptions')
header(wm, 6, 2, ['Item', 'Unit', 'Value', 'Comment'])
put(wm, 7, 2, 'Storage hours where tender does not state MWh (FDRE/RTC/Hybrid)'); put(wm, 7, 3, 'hours'); put(wm, 7, 4, 4, FBLUE, DEC1); put(wm, 7, 5, 'Projects blue MWh; also MW where only MWh known', FI)
put(wm, 8, 2, 'Storage hours, GUVNL 250 MW BESS (FY24), duration not stated'); put(wm, 8, 3, 'hours'); put(wm, 8, 4, 2, FBLUE, DEC1); put(wm, 8, 5, 'All stated GUVNL phases are 2-hour', FI)
put(wm, 9, 2, 'Adani Khavda – hours (MW not disclosed)'); put(wm, 9, 3, 'hours'); put(wm, 9, 4, 3, FBLUE, DEC1); put(wm, 9, 5, 'JMK basis', FI)
header(wm, 10, 2, ['Completion and delay vs SCOD year', 'Completion %', 'On time', '+1 year', '+2 years', '+3 years', 'Check'])
PROF = {'Standalone BESS': 11, 'RE + storage': 12, 'TN': 13, 'Acme': 14}
for rr, lab, vals in ((11, 'Awarded – standalone BESS', (0.95, 0.45, 0.40, 0.15, 0.00)),
                      (12, 'Awarded – RE + storage (FDRE / solar+ESS / RTC / peak)', (0.85, 0.05, 0.30, 0.40, 0.25)),
                      (13, 'Tenders not yet awarded (CEA tender stage, CEA expected year)', (0.60, 0.00, 0.40, 0.40, 0.20)),
                      (14, 'ACME – all awarded (builds ahead of SCOD: 5.2 GWh in Feb–Nov-26)', (1.00, 0.70, 0.30, 0.00, 0.00))):
    put(wm, rr, 2, lab)
    for k, v in enumerate(vals): put(wm, rr, 3 + k, v, FBLUE, PCT)
    put(wm, rr, 8, f'=SUM(D{rr}:G{rr})', FI, PCT)
put(wm, 17, 2, 'FY27E – share of on-time FY27 volume still deliverable after 12-Nov-26 (rest to FY28E)'); put(wm, 17, 3, '%'); put(wm, 17, 4, 0.38, FBLUE, PCT); put(wm, 17, 5, '140 of 365 days left; overdue awards (SCOD by FY27) are treated as due FY27E', FI)
header(wm, 15, 2, ['Company-stated contracted storage (overrides database)', 'Player', 'MWh', 'Comment'])
put(wm, 16, 2, 'ACME – contracted storage (signed PPAs)'); put(wm, 16, 3, 'Acme'); put(wm, 16, 4, 17000, FBLUE, NUM)
put(wm, 16, 5, 'Q2FY27 pres. ~17 GWh signed; database holds FDRE tender minimum. Applied to RE + storage as an uplift.', FI)
YL = ['FY25A', 'FY26A', 'FY27E', 'FY28E', 'FY29E', 'FY30E', 'FY31E', 'FY32E']; YC0 = 4
def ycol(j): return L(YC0 + j)
header(wm, 18, 2, ['Build outside tenders (MWh added in year)', 'Unit'] + YL)
put(wm, 19, 2, 'Adani Green – cumulative target FY27E (guidance >10 GWh)'); put(wm, 19, 3, 'MWh'); put(wm, 19, 6, 10000, FBLUE, NUM)
put(wm, 20, 2, 'Adani Green – additions FY28E onwards'); put(wm, 20, 3, 'MWh')
for j in range(3, 8): put(wm, 20, YC0 + j, 3000, FBLUE, NUM)
put(wm, 21, 2, 'Other merchant / C&I / discom-owned additions'); put(wm, 21, 3, 'MWh')
put(wm, 21, 6, 540, FBLUE, NUM)
for j in range(3, 8): put(wm, 21, YC0 + j, 1000, FBLUE, NUM)
put(wm, 22, 2, 'FY27E others: Bihar Kajra Ph-II 241 + Tata Mumbai balance 140 + MSEDCL pilot balance 160. Adani\'s tender awards sit in "Others" pipeline.', FI)
wm.column_dimensions['N'].width = 34; wm.column_dimensions['O'].width = 9; wm.column_dimensions['P'].width = 9
header(wm, 6, 14, ['Standalone tariff -> Rs/unit (BESS_PSP_Master method)', 'Unit', 'Value'])
for rr, lab, unit, v, fmt in ((7, 'Days per year (360 to match tender table col J)', 'days', 365, '0'), (8, 'Availability', '%', 1.0, PCT),
                              (9, 'Cycles per day', 'cycles', 1, DEC1), (10, 'Charging (variable) cost', 'Rs/unit', 2.5, DEC),
                              (11, 'Efficiency losses on charging', '%', 0.10, PCT)):
    put(wm, rr, 14, lab); put(wm, rr, 15, unit); put(wm, rr, 16, v, FBLUE, fmt)
if FILLED:
    header(wm, 13, 14, ['Storage where award discloses none', 'Unit', 'Value'])
    put(wm, 14, 14, 'FDRE – MWh per contracted MW'); put(wm, 14, 15, 'MWh/MW'); put(wm, 14, 16, 2.46, FBLUE, DEC)
    put(wm, 15, 14, 'RTC (FY26-27 awards) – MWh per contracted MW'); put(wm, 15, 15, 'MWh/MW'); put(wm, 15, 16, 4.0, FBLUE, DEC)
    put(wm, 16, 14, 'FDRE: awards stating storage in tender; RTC: 6h night peak at 90% less wind, cf. disclosed 2.5-9.6', FI)

MP = PLAYERS[:-1] + ['Adani Green', 'Others']          # installed-base rows
MET = (('MWh', 'MWh', 'Storage MWh'), ('MW', 'MW', 'Storage MW'))
# ---------------- B. existing capacity
r = 24; section(wm, r, 'B. Existing capacity – commissioned, from open sources (Operational sheet)'); r += 1
CUTS = [((2025, 3, 31), 'Mar-25'), ((2026, 3, 31), 'Mar-26'), ((2026, 9, 30), 'Sep-26'), (CUT, '12-Nov-26')]
exist = {}
for unit, opsm, _ in MET:
    header(wm, r, 2, [f'Player ({unit})', 'Source'] + [c[1] for c in CUTS]); r += 1
    r1 = r
    for p in MP:
        put(wm, r, 2, p, FB if p == 'Acme' else F); put(wm, r, 3, 'Operational', FI)
        for k, (d, _) in enumerate(CUTS): put(wm, r, 4 + k, '=' + ops_sum(opsm, f',{OR("Player")},"{p}"', d), FG, NUM)
        exist[(unit, p)] = r; r += 1
    exist[(unit, 'tot')] = r; put(wm, r, 2, f'India – bottom-up ({unit})', FB)
    for k in range(4): c = L(4 + k); put(wm, r, 4 + k, f'=SUM({c}{r1}:{c}{r-1})', FB, NUM)
    r += 2
put(wm, r, 2, 'Cross-check (not used in model)', FB); r += 1
put(wm, r, 2, 'CEA – in operation, MWh (30-Sep-26)'); put(wm, r, 3, 'CEA', FI); put(wm, r, 6, '=CEA_Status!E5', FG, NUM); r += 1
put(wm, r, 2, 'CEA – in operation, MW (30-Sep-26)'); put(wm, r, 3, 'CEA', FI); put(wm, r, 6, '=CEA_Status!D5', FG, NUM); r += 1
put(wm, r, 2, '  Bottom-up as % of CEA (MWh)', FI); put(wm, r, 6, f'=F{exist[("MWh","tot")]}/F{r-2}', FI, PCT); r += 1
put(wm, r, 2, 'JMK/IEEFA – operational MWh, end-Sep-26 (excludes Adani 3,081 MWh added Sep)'); put(wm, r, 3, 'JMK', FI); put(wm, r, 6, 10200, fmt=NUM); r += 1
put(wm, r, 2, 'Mercom – operational MWh, Mar-26 / Jun-26'); put(wm, r, 3, 'Mercom', FI); put(wm, r, 5, 5900, fmt=NUM); put(wm, r, 6, 9300, fmt=NUM); put(wm, r, 7, 'Jun-26 in Sep-26 column', FI); r += 1
put(wm, r, 2, 'CEA Mar-26 (0.8 GWh) books most FY26 builds into FY27 – bottom-up Mar-26 used instead.', FI); r += 2

# ---------------- C. pipeline FIFO
section(wm, r, 'C. Awarded tender pipeline by SCOD year (Projects) less tender-linked capacity already built (FIFO) – remaining to build'); r += 1
BK = ['Due by FY27', 'FY28', 'FY29', 'FY30+']
SCR = RNG('SCOD FY')
rem = {}
for unit, opsm, pcol in MET:
    header(wm, r, 2, [f'Developer ({unit})', 'Group'] + BK + ['Awarded', 'Uplift x', 'Built to date'] + [f'Rem. {b}' for b in BK] + ['Remaining']); r += 1
    for p in PLAYERS:
        for g, crit in (('Standalone BESS', '"Standalone BESS"'), ('RE + storage', '"<>Standalone BESS"')):
            put(wm, r, 2, p); put(wm, r, 3, g, FI)
            def aw(extra):
                b = f'{RNG(pcol)},{RNG("Developer")},"{p}",{RNG("Segment")},{crit}'
                s = f'SUMIFS({b}{extra})'
                if unit == 'MW':
                    s += f'+SUMIFS({RNG("Storage MWh")},{RNG("Developer")},"{p}",{RNG("Segment")},{crit},{RNG("Storage MW")},"="{extra})/$D$7'
                return s
            put(wm, r, 4, f'=({aw("")})-({aw(f",{SCR},\">2027\"")})', fmt=NUM)
            put(wm, r, 5, f'={aw(f",{SCR},2028")}', fmt=NUM)
            put(wm, r, 6, f'={aw(f",{SCR},2029")}', fmt=NUM)
            put(wm, r, 7, f'={aw(f",{SCR},\">2029\"")}', fmt=NUM)
            put(wm, r, 8, f'=SUM(D{r}:G{r})', FB, NUM)
            if p == 'Acme' and g == 'RE + storage':
                if unit == 'MWh': put(wm, r, 9, f'=IF(H{r}>0,MAX(1,($D$16-H{r-1})/H{r}),1)', fmt='0.00"x"')
                else: put(wm, r, 9, f'=I{rem[("MWh", p, g)]}', FG, '0.00"x"')
            else: put(wm, r, 9, 1, fmt='0.00"x"')
            put(wm, r, 10, '=' + ops_sum(opsm, f',{OR("Player")},"{p}",{OR("Model group")},"{g}",{OR("In tender DB?")},"Y"', CUT), FG, NUM)
            cum = lambda k: '(' + '+'.join(f'{L(4+q)}{r}' for q in range(k + 1)) + f')*I{r}'
            for k in range(4):
                f_ = f'MAX(0,{cum(k)}-J{r})' + (f'-MAX(0,{cum(k-1)}-J{r})' if k else '')
                put(wm, r, 11 + k, '=' + f_, fmt=NUM)
            put(wm, r, 15, f'=SUM(K{r}:N{r})', FB, NUM)
            rem[(unit, p, g)] = r; r += 1
    r += 1
put(wm, r, 2, 'Built to date = Operational rows flagged "In tender DB? = Y" (merchant / utility-owned assets do not reduce the tender pipeline). FIFO: built capacity knocks off the earliest SCOD first.', FI); r += 2

# ---------------- D. forecast additions from awarded pipeline
section(wm, r, 'D. Forecast commissioning from awarded pipeline (remaining x completion x delay profile)'); r += 1
adds = {}
for unit, _, _ in MET:
    header(wm, r, 2, [f'Developer ({unit})', ''] + YL); r += 1
    r1 = r
    for p in PLAYERS:
        put(wm, r, 2, p)
        for j in range(2, 8):
            jj = j - 2; parts = []
            for g in ('Standalone BESS', 'RE + storage'):
                rr_, pr = rem[(unit, p, g)], PROF['Acme' if p == 'Acme' else g]
                for k in range(4):
                    d = jj - k
                    if not 0 <= d <= 3: continue
                    if k == 0 and d == 0: sh = f'$D${pr}*$D$17'                       # FY27E: only the part of the year left
                    elif k == 0 and d == 1: sh = f'($D${pr}*(1-$D$17)+$E${pr})'      # spill-over into FY28E
                    else: sh = f'${L(4+d)}${pr}'
                    parts.append(f'$C${pr}*{sh}*{L(11+k)}{rr_}')
            put(wm, r, YC0 + j, '=' + ('+'.join(parts) if parts else '0'), fmt=NUM)
        adds[(unit, p)] = r; r += 1
    adds[(unit, 'tot')] = r; put(wm, r, 2, f'Total awarded pipeline additions ({unit})', FB)
    for j in range(2, 8): c = ycol(j); put(wm, r, YC0 + j, f'=SUM({c}{r1}:{c}{r-1})', FB, NUM)
    r += 2

# ---------------- E. installed base
section(wm, r, 'E. Installed base, end of year – player-wise (FY25A/FY26A actual from Operational; FY27E = 12-Nov-26 actual + rest-of-year additions)'); r += 1
inst = {}
for unit, opsm, _ in MET:
    header(wm, r, 2, [f'Player ({unit})', 'Basis'] + YL); r += 1
    r1 = r
    for p in MP + ['Not yet awarded (winners unknown)']:
        put(wm, r, 2, p, FB if p == 'Acme' else F)
        if p == 'Not yet awarded (winners unknown)':
            put(wm, r, 3, 'CEA tender stage', FI)
            put(wm, r, YC0, 0, fmt=NUM); put(wm, r, YC0 + 1, 0, fmt=NUM)
            cea_c = 'J' if unit == 'MWh' else 'I'; CR = {2027: 16, 2028: 17, 2029: 18, 2030: 19}
            for j in range(2, 8):
                terms = []
                for k in range(4):
                    yy = 2027 + (j - 2) - k
                    if yy in CR: terms.append(f'$C$13*${L(4+k)}$13*CEA_Status!{cea_c}{CR[yy]}')
                put(wm, r, YC0 + j, f'={ycol(j-1)}{r}+' + ('+'.join(terms) if terms else '0'), fmt=NUM)
        else:
            put(wm, r, 3, 'Ops + pipeline', FI)
            put(wm, r, YC0, '=' + ops_sum(opsm, f',{OR("Player")},"{p}"', (2025, 3, 31)), FG, NUM)
            put(wm, r, YC0 + 1, '=' + ops_sum(opsm, f',{OR("Player")},"{p}"', (2026, 3, 31)), FG, NUM)
            for j in range(2, 8):
                prev = f'G{exist[(unit, p)]}' if j == 2 else f'{ycol(j-1)}{r}'      # FY27E starts from 12-Nov-26 actual
                a = f'{ycol(j)}{adds[(unit, p)]}' if p in PLAYERS else '0'
                if p == 'Adani Green':
                    if unit == 'MWh': mer = f'MAX(0,$F$19-G{exist[("MWh", p)]})' if j == 2 else f'{ycol(j)}$20'
                    else: mer = (f'MAX(0,$F$19-G{exist[("MWh", p)]})' if j == 2 else f'{ycol(j)}$20') + '/$D$9'
                    a = mer
                elif p == 'Others':
                    a += f'+{ycol(j)}$21' + ('' if unit == 'MWh' else '/$D$7')
                put(wm, r, YC0 + j, f'={prev}+{a}', FB if p == 'Acme' else F, NUM)
        inst[(unit, p)] = r; r += 1
    inst[(unit, 'tot')] = r; put(wm, r, 2, f'India – installed BESS ({unit})', FB)
    for j in range(8): c = ycol(j); put(wm, r, YC0 + j, f'=SUM({c}{r1}:{c}{r-1})', FB, NUM)
    r += 1
    put(wm, r, 2, '  Additions in year', FI)
    for j in range(1, 8): put(wm, r, YC0 + j, f'={ycol(j)}{r-1}-{ycol(j-1)}{r-1}', FI, NUM)
    r += 1
    if unit == 'MWh':
        put(wm, r, 2, '  Installed GWh', FI)
        for j in range(8): put(wm, r, YC0 + j, f'={ycol(j)}{inst[(unit,"tot")]}/1000', FI, DEC1)
        r += 1
        put(wm, r, 2, 'Benchmark: CEA NEP 2022-32 BESS requirement by FY32 (236,220 MWh) – verify before publishing', FI); put(wm, r, YC0 + 7, 236220, FBLUE, NUM); nep = r; r += 1
        put(wm, r, 2, '  Model FY32E vs NEP requirement', FI); put(wm, r, YC0 + 7, f'={ycol(7)}{inst[(unit,"tot")]}/{ycol(7)}{nep}', FI, PCT); r += 1
        put(wm, r, 2, 'CEA – installed if all of today\'s pipeline meets CEA\'s expected year (cross-check)', FI)
        cea_add = {2027: 'L16', 2028: 'L17', 2029: 'L18', 2030: 'L19'}
        put(wm, r, YC0 + 1, '=CEA_Status!L14+CEA_Status!L15', FG, NUM)
        for j in range(2, 8):
            y = 2025 + j; put(wm, r, YC0 + j, f'={ycol(j-1)}{r}' + (f'+CEA_Status!{cea_add[y]}' if y in cea_add else ''), FG, NUM)
        r += 1
    put(wm, r, 2, f'  Duration of installed base (h)' if unit == 'MW' else '', FI)
    if unit == 'MW':
        for j in range(8): put(wm, r, YC0 + j, f'=IF({ycol(j)}{inst[("MW","tot")]}>0,{ycol(j)}{inst[("MWh","tot")]}/{ycol(j)}{inst[("MW","tot")]},"")', FI, DEC1)
    r += 2

# ---------------- F. market share
section(wm, r, 'F. Market share of installed base (share of India total)'); r += 1
for unit, _, _ in MET:
    header(wm, r, 2, [f'Player – share of {unit}', ''] + YL[1:]); r += 1
    r1 = r
    for p in MP + ['Not yet awarded (winners unknown)']:
        put(wm, r, 2, p, FB if p == 'Acme' else F)
        for j in range(1, 8): c = ycol(j); put(wm, r, YC0 + j - 1, f'=IF(N({c}${inst[(unit,"tot")]})>0,{c}{inst[(unit,p)]}/{c}${inst[(unit,"tot")]},"")', FB if p == 'Acme' else F, '0.0%_);(0.0%);"–"_)')
        r += 1
    put(wm, r, 2, 'Total', FB)
    for j in range(1, 8): c = L(YC0 + j - 1); put(wm, r, YC0 + j - 1, f'=SUM({c}{r1}:{c}{r-1})', FB, '0%')
    r += 2

# ---------------- G. checks
section(wm, r, 'G. Checks'); r += 1
header(wm, r, 2, ['Line', 'Source', 'Value', 'Comment']); r += 1
put(wm, r, 2, 'ACME – commissioned to 12-Nov-26 (filings, MWh)'); put(wm, r, 3, 'Operational', FI); put(wm, r, 4, f'=G{exist[("MWh","Acme")]}', FG, NUM); put(wm, r, 5, 'Company: ~5.24 GWh (Q2FY27, quarter to date)', FI); r += 1
put(wm, r, 2, 'ACME – model FY27E (MWh)'); put(wm, r, 4, f'=F{inst[("MWh","Acme")]}', fmt=NUM); r += 1
put(wm, r, 2, 'ACME – company guidance FY27 cumulative (MWh)'); put(wm, r, 3, 'Q2FY27 pres.', FI); put(wm, r, 4, 12000, FBLUE, NUM); put(wm, r, 5, '"10 GWh -> 12+ GWh"', FI); r += 1
put(wm, r, 2, '  Model less guidance', FB); put(wm, r, 4, f'=D{r-2}-D{r-1}', FB, NUM); r += 1
put(wm, r, 2, 'India FY26A installed = Operational sum to Mar-26 (should be 0)', FI); put(wm, r, 4, f'=E{inst[("MWh","tot")]}-E{exist[("MWh","tot")]}', FI, NUM); r += 1
put(wm, r, 2, 'Operational total (included) less bottom-up 12-Nov-26 (should be 0)', FI); put(wm, r, 4, f'=Operational!{L(OCc["MWh"])}{tr}-G{exist[("MWh","tot")]}', FI, NUM); r += 1
wm.freeze_panes = 'D5'
