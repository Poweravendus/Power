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
 ('Acme','ACME Solar','Greentech Seventh, Kelan','Rajasthan','FDRE','RE + storage','Tender-linked','Y',35.77,None,143.08,D_(2026,10,29),1,'High','ACME Reg.30 27-Oct-26 (COD 29-Oct)'),
 ('Acme','ACME Solar','Sigma Urja, Neemri – Ph I (FDRE)','Rajasthan','FDRE','RE + storage','Tender-linked','Y',53.73,None,222.969,D_(2026,9,30),1,'High','ACME Reg.30 30-Sep-26'),
 ('Acme','ACME Solar','Sigma Urja, Neemri – tranche','Rajasthan','FDRE','RE + storage','Tender-linked','Y',17.91,None,74.323,D_(2026,10,23),1,'High','ACME Reg.30 23-Oct-26'),
 ('Acme','ACME Solar','Sigma Urja, Neemri – tranche','Rajasthan','FDRE','RE + storage','Tender-linked','Y',88.02,None,366.969,D_(2026,11,1),1,'High','ACME Reg.30 31-Oct-26 (COD 1-Nov)'),
 ('Acme','ACME Solar','Greentech Seventh, Kelan – block (cum. 247.67 / 990.68)','Rajasthan','FDRE','RE + storage','Tender-linked','Y',52.32,None,209.28,D_(2026,11,19),1,'Med','Renewable Watch 20-Nov-26; PowerPeakDigest 18-Nov-26'),
 ('Acme','ACME Solar','Greentech Seventh, Kelan – tranche','Rajasthan','FDRE','RE + storage','Tender-linked','Y',17.23,None,68.92,D_(2026,11,29),1,'Med','SAHI 28-Nov-26 (ACME Reg.30)'),
 ('Acme','ACME Solar','Greentech Seventh, Sanawara (Pokhran) – Ph 1 of 150 / 600 (SJVN FDRE)','Rajasthan','FDRE','RE + storage','Tender-linked','Y',52.96,None,211.84,D_(2026,11,29),1,'Med','SAHI 28-Nov-26; vyqon.in'),
 ('Acme','ACME Solar','Sigma Urja, Kharnai (Chittorgarh) – Ph 1 of 250 MW (NHPC FDRE)','Rajasthan','FDRE','RE + storage','Tender-linked','Y',57.69,None,265.38,D_(2026,11,21),1,'Med','SolarQuarter 20-Nov-26'),
 ('Acme','ACME Solar','Sigma Urja, Neemri – Tata Power FDRE tranche 1','Rajasthan','FDRE (bilateral)','RE + storage','Bilateral','N',35.81,None,148.645,D_(2026,11,22),1,'Med','SolarQuarter 21-Nov-26 (bilateral PPA with Tata Power – not in tender DB)'),
 ('Acme','ACME Solar','Sigma Urja, Neemri – Tata Power FDRE tranche 2 (50 / 209 complete)','Rajasthan','FDRE (bilateral)','RE + storage','Bilateral','N',14.55,None,60.387,D_(2026,11,26),1,'Med','SolarQuarter 26-Nov-26'),
 ('Acme','ACME Solar','Sigma Urja, Neemri – tranche','Rajasthan','FDRE','RE + storage','Tender-linked','Y',16.06,None,69.678,D_(2026,11,22),1,'Med','SolarQuarter 21-Nov-26'),
 ('Acme','ACME Solar','Sigma Urja, Neemri – tranche','Rajasthan','FDRE','RE + storage','Tender-linked','Y',17.91,None,74.323,D_(2026,11,26),1,'Med','SolarQuarter 26-Nov-26'),
 ('Acme','ACME Solar','Sigma Urja, Neemri – tranche (cum. 211.03 / 882.6)','Rajasthan','FDRE','RE + storage','Tender-linked','Y',17.40,None,74.323,D_(2026,12,2),1,'Med','ACME announcement 30-Nov-26 (COD 2-Dec – after as-of date)'),
 ('Acme','ACME Solar','Hybrid Urja, Mehar Nagar (Pokaran) – Ph 1 of 280 / 1,120 (NHPC FDRE)','Rajasthan','FDRE','RE + storage','Tender-linked','Y',63.78,None,255.12,D_(2026,11,27),1,'Med','BusinessToday 26-Nov-26'),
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
 ('Others','Juniper Green','Green Stellar merchant (site n.d.; portfolio 698 MWh)','Rajasthan','Merchant','Standalone BESS','Merchant','N',None,2,94.77,D_(2026,11,19),1,'Med','SolarQuarter 20-Nov-26 (NSE filing)'),
 ('Others','Pace Digitek','MSEDCL substation BESS pilot – first site','Maharashtra','Standalone (distributed)','Standalone BESS','Discom contract','N',10,None,20,D_(2025,9,26),1,'Med','Pace disclosure; JMK'),
 ('Others','Pace Digitek','MSEDCL pilot – to 220 MW / 440 MWh','Maharashtra','Standalone (distributed)','Standalone BESS','Discom contract','N',210,None,420,D_(2026,7,31),1,'Med','JMK/IEEFA Aug-26'),
 ('Others','Pace Digitek','MSEDCL BOO sites – balance to ~975 MWh per company','Maharashtra','Standalone (distributed)','Standalone BESS','Discom contract','N',None,2,535,D_(2026,9,30),1,'Med','Pace Q1FY27 filing (~975 MWh own BOO sites); Q2FY27 call 6-Nov-26 (>1 GWh)'),
 ('Others','BSPGCL (L&T EPC)','Kajra Ph-I, Lakhisarai','Bihar','Solar + ESS','RE + storage','Utility-owned','N',None,4,254,D_(2026,1,7),1,'High','pv magazine India 7-Jan-26'),
 ('Others','Not disclosed (GEON EPC)','Phalodi C&I open access','Rajasthan','C&I','Standalone BESS','C&I','N',10,None,20,D_(2026,9,30),1,'Med','JMK/IEEFA Oct-26'),
 ('Others','TPREL (EPC for third parties)','Unnamed customers – excluded (owner unknown / double count risk)','Not stated','C&I','Standalone BESS','C&I','N',None,2,60,D_(2026,9,30),0,'Low','Tata Power Q2FY27 release'),
]
# owner -> database group, so a player moves in/out of the named list with the Projects top 10
OWN2GRP = {'ACME Solar': 'Acme', 'ReNew': 'ReNew', 'Serentica': 'Serentica', 'NLC India': 'NLC', 'Juniper Green': 'Juniper',
           'Tata Power': 'Tata Power', 'Tata Power (Mumbai discom)': 'Tata Power', 'IndiGrid': 'IndiGrid', 'Pace Digitek': 'Pace Digitek'}
wo = wb.create_sheet('Operational'); std(wo, {'B': 12, 'C': 22, 'D': 46, 'E': 13, 'F': 16, 'G': 14, 'H': 13, 'I': 8, 'N': 10, 'Q': 8, 'R': 52})
title(wo, 2, 'Commissioned BESS in India – project / phase-wise from open sources (company filings, releases, trade press) – as of 01-Dec-26')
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
    if upto == 'ASOF': s += f',{OR("COD")},"<="&{IN["asof"]}'
    elif upto: s += f',{OR("COD")},"<="&DATE({upto[0]},{upto[1]},{upto[2]})'
    return s + ')'

# ---------------------------------------------------------------- Model: simple – historical (commissioned) + future (awarded, not yet built)
wm = wb.create_sheet('Model'); std(wm, {'B': 34, 'C': 12})
title(wm, 2, 'India BESS installed capacity – historical and future (MW, MWh, player-wise)')
put(wm, 3, 2, 'Historical = commissioned projects (Operational). Future = awarded storage not yet built, added in its expected COD year (award + signing lag + standard construction period; '
             'overdue = as-of + 6 months – Inputs). Only awarded projects: no new tenders, no further merchant build.', FI)
YL = ['FY24A', 'FY25A', 'FY26A', 'FY27E', 'FY28E', 'FY29E', 'FY30E']; YC0 = 4; NY = len(YL)
HIST = [(2024, 3, 31), (2025, 3, 31), (2026, 3, 31)]
FUT = [2027, 2028, 2029, 2030]                        # FY30E bucket also takes anything later
def ycol(j): return L(YC0 + j)
MP = PLAYERS[:-1] + ['Adani Green', 'Others']          # Adani Green = Khavda merchant (its tender awards sit in Others)
# fixed layout so the output tables (top) can point at the workings (below)
r_mw, r_mwh = 5, 11
r_pmwh = 18; r_pmw = r_pmwh + len(MP) + 4
r_work = r_pmw + len(MP) + 4
# ---------------- workings: pipeline by expected COD FY, less tender-linked capacity already built (FIFO)
r = r_work; section(wm, r, '5. Workings – awarded storage not yet built, by expected COD FY'); r += 1
put(wm, r, 2, 'Built to date = Operational rows flagged "In tender DB? = Y" (merchant / utility-owned assets do not reduce the pipeline); it is knocked off the earliest expected year first.', FI); r += 1
rem = {}
for unit, col in (('MWh', 'Storage MWh'), ('MW', 'Storage MW')):
    header(wm, r, 2, [f'Developer ({unit})', 'Built to date'] + [f'Awarded {y}' for y in ('FY27', 'FY28', 'FY29', 'FY30+')] + ['Awarded total']
           + [f'To build {y}' for y in ('FY27', 'FY28', 'FY29', 'FY30+')] + ['To build total']); r += 1
    for p in PLAYERS:
        put(wm, r, 2, p, FB if p == 'Acme' else F)
        put(wm, r, 3, '=' + ops_sum(col.split()[1], f',{OR("Player")},"{p}",{OR("In tender DB?")},"Y"', 'ASOF'), FG, NUM)
        for k, crit in enumerate(('"<=2027"', 2028, 2029, '">=2030"')):
            put(wm, r, 4 + k, '=' + S2(col, ('Developer', f'"{p}"'), ('Expected COD FY', crit)), fmt=NUM)
        put(wm, r, 8, f'=SUM(D{r}:G{r})', FB, NUM)
        cum = lambda k: '(' + '+'.join(f'{L(4+q)}{r}' for q in range(k + 1)) + ')'
        for k in range(4):
            put(wm, r, 9 + k, f'=MAX(0,{cum(k)}-C{r})' + (f'-MAX(0,{cum(k-1)}-C{r})' if k else ''), fmt=NUM)
        put(wm, r, 13, f'=SUM(I{r}:L{r})', FB, NUM)
        rem[(unit, p)] = r; r += 1
    put(wm, r, 2, 'Total', FB)
    for c in range(3, 14): put(wm, r, c, f'=SUM({L(c)}{r-len(PLAYERS)}:{L(c)}{r-1})', FB, NUM)
    r += 2
# ---------------- player tables
def player_table(r, unit, col):
    section(wm, r, f'{3 if unit == "MWh" else 4}. Player-wise installed capacity, {unit} (end of year)'); r += 1
    header(wm, r, 2, ['Player', ''] + YL); r += 1; r1 = r
    for p in MP:
        put(wm, r, 2, p, FB if p == 'Acme' else F)
        for j, d in enumerate(HIST): put(wm, r, YC0 + j, '=' + ops_sum(col, f',{OR("Player")},"{p}"', d), FG, NUM)
        for k, y in enumerate(FUT):
            j = 3 + k
            prev = ops_sum(col, f',{OR("Player")},"{p}"', 'ASOF') if k == 0 else f'{ycol(j-1)}{r}'
            add = f'+{L(9+k)}{rem[(unit, p)]}' if p in PLAYERS else ''
            put(wm, r, YC0 + j, f'={prev}{add}', FB if p == 'Acme' else F, NUM)
        r += 1
    put(wm, r, 2, 'India', FB)
    for j in range(NY): c = ycol(j); put(wm, r, YC0 + j, f'=SUM({c}{r1}:{c}{r-1})', FB, NUM)
    return r
tot_mwh = player_table(r_pmwh, 'MWh', 'MWh')
tot_mw = player_table(r_pmw, 'MW', 'MW')
# ---------------- India tables
for r, unit, tot in ((r_mw, 'MW', tot_mw), (r_mwh, 'MWh', tot_mwh)):
    section(wm, r, f'{1 if unit == "MW" else 2}. India – installed BESS capacity, {unit}'); r += 1
    header(wm, r, 2, ['', ''] + YL); r += 1
    put(wm, r, 2, f'Installed, end of year ({unit})', FB)
    for j in range(NY): put(wm, r, YC0 + j, f'={ycol(j)}{tot}', FB, NUM)
    r += 1; put(wm, r, 2, 'Additions in year')
    for j in range(NY): put(wm, r, YC0 + j, f'={ycol(j)}{r-1}' + (f'-{ycol(j-1)}{r-1}' if j else f'-{ops_sum(unit, "", (2023, 3, 31))}'), fmt=NUM)
    r += 1; put(wm, r, 2, 'of which commissioned to as-of date', FI)
    put(wm, r, YC0 + 3, f'={ops_sum(unit, "", "ASOF")}-{ycol(2)}{r-2}', FI, NUM)
    if unit == 'MWh':
        r += 1; put(wm, r, 2, 'Average duration (h)', FI)
        for j in range(NY): put(wm, r, YC0 + j, f'=IF({ycol(j)}{r_mw+2}>0,{ycol(j)}{r-3}/{ycol(j)}{r_mw+2},"")', FI, DEC1)
wm.freeze_panes = 'D5'

# ---------------------------------------------------------------- Inputs
wi = wb.create_sheet('Inputs'); std(wi, {'B': 62, 'C': 10, 'D': 11, 'E': 70})
title(wi, 2, 'Inputs – every assumption in the workbook (blue)')
def ihead(r, t): header(wi, r, 2, [t, 'Unit', 'Value', 'Comment'])
ihead(4, 'Storage sizing')
for r, lab, unit, v, fmt, cm in ((5, 'Hours where the tender gives storage MW but no MWh (FDRE / RTC / hybrid)', 'hours', 4, DEC1, 'Blue MWh in project sheets; MW where only MWh known'),
                                  (6, 'GUVNL 250 MW BESS (FY24) – duration not stated', 'hours', 2, DEC1, 'All stated GUVNL phases are 2-hour'),
                                  (7, 'FDRE – MWh per contracted MW where nothing disclosed', 'MWh/MW', 2.46, DEC, 'Average of FDRE awards that state storage in the tender'),
                                  (8, 'RTC (FY26-27 awards) – MWh per contracted MW where nothing disclosed', 'MWh/MW', 4.0, DEC, '6h night peak at 90% less wind; disclosed RTC awards 2.5-9.6')):
    put(wi, r, 2, lab); put(wi, r, 3, unit); put(wi, r, 4, v, FBLUE, fmt); put(wi, r, 5, cm, FI)
ihead(10, 'Standalone tariff -> Rs/unit (BESS_PSP_Master method)')
for r, lab, unit, v, fmt, cm in ((11, 'Days per year', 'days', 365, '0', 'Your BESS_PSP_Master tender table uses 360'), (12, 'Availability', '%', 1.0, PCT, ''),
                                  (13, 'Cycles per day', 'cycles', 1, DEC1, ''), (14, 'Charging (variable) cost', 'Rs/unit', 2.5, DEC, ''),
                                  (15, 'Efficiency losses on charging', '%', 0.10, PCT, '')):
    put(wi, r, 2, lab); put(wi, r, 3, unit); put(wi, r, 4, v, FBLUE, fmt); put(wi, r, 5, cm, FI)
ihead(17, 'Timing')
for r, lab, unit, v, fmt, cm in ((18, 'As-of date (Operational cut-off)', 'date', ASOF, 'dd-mmm-yy', ''),
                                  (19, 'Construction period – standalone BESS', 'months', 18, '0', 'MoP BESS guidelines / VGF: 18 months – counted from BESPA, here from award'),
                                  (20, 'Construction period – RE + storage (FDRE, RTC, solar/hybrid + ESS, peak)', 'months', 24, '0', 'MoP FDRE / RTC guidelines: 24 months – counted from PPA, here from award'),
                                  (21, 'Overdue awards not yet built – expected COD = as-of date + ', 'months', 6, '0', 'Applies where derived SCOD is before the as-of date'),
                                  (22, 'Award to PPA / BESPA signing (construction periods run from signing)', 'months', 6, '0', 'Typical 3-12 months; 0 = count construction from award')):
    put(wi, r, 2, lab); put(wi, r, 3, unit); put(wi, r, 4, v, FBLUE, fmt); put(wi, r, 5, cm, FI)
