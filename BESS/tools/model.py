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
# commissioned tranche -> award row (master row #). Judgement calls flagged: Sun/Surya Power (press: SJVN Rs 4.38), Serentica Bikaner (earliest award)
LINKS = [('Sun Power', 'ACME', 1210), ('Surya Power', 'ACME', 1210), ('Greentech Seventh', 'ACME', 883), ('Sigma Urja, Neemri', 'ACME', 1016),
         ('Sigma Urja, Kharnai', 'ACME', 1160), ('Hybrid Urja', 'ACME', 1160), ('Not disclosed (FY26 addition)', 'ReNew', 687),
         ('Balance to 100 MW', 'ReNew', 114), ('Bikaner – Ph 1', 'Serentica', 46), ('Gujarat BESS (GUVNL', 'IndiGrid', 1134),
         ('Rajasthan BESS (NVVN', 'IndiGrid', 1033), ('Mulleria', 'Opera', 899), ('Kalasar', 'Tata Power', 1212)]
JUDGEMENT = {1210: 'Link is a judgement call: press puts Sun Power and Surya Power at SJVN Rs 4.38; part may belong to NHPC 680 MW award',
             46: 'Link is a judgement call: no source ties Serentica Bikaner to a specific award; linked to its earliest award'}
wo = wb.create_sheet('Operational'); std(wo, {'B': 12, 'C': 22, 'D': 46, 'E': 13, 'F': 16, 'G': 14, 'H': 13, 'I': 9, 'M': 10, 'P': 8, 'Q': 52})
title(wo, 2, 'Commissioned BESS in India – project / phase-wise from open sources (company filings, releases, trade press) – as of 01-Dec-26')
put(wo, 3, 2, 'CEA operational figure is NOT used. MWh and hours entered, MW = MWh / hours (hours from filed MW, 2 dp). Blue = judgement (hours where MW not disclosed; include flag). MWh on discharge basis.', FI)
OC = ['Player', 'Owner / group', 'Project / phase', 'State', 'Type', 'Model group', 'Route', 'Award (master row #)', 'MWh', 'Hours', 'MW', 'COD', 'COD FY', 'Include (1/0)', 'Confidence', 'Source']
header(wo, 4, 2, OC); OCc = {n: 2 + i for i, n in enumerate(OC)}
o0 = 5
for i, rw in enumerate(OPS):
    rr = o0 + i
    pl, own, prj, st, ty, mg, route, indb, mw, hrs, mwh, cod, inc, conf, src = rw
    grp = OWN2GRP.get(own, pl)
    link = next((v for k, ow, v in LINKS if k in prj and own.startswith(ow)), None) if indb == 'Y' else None
    assert indb != 'Y' or link, ('unlinked tender row', prj)
    pl = grp if grp in TOP else ('Adani Green' if own == 'Adani Green' else 'Others')
    for n, v in (('Player', pl), ('Owner / group', own), ('Project / phase', prj), ('State', st), ('Type', ty), ('Model group', mg), ('Route', route), ('Award (master row #)', link), ('Confidence', conf), ('Source', src)):
        put(wo, rr, OCc[n], v)
    # enter MWh and hours; MW = MWh / hours (hours from filed MW/MWh, rounded to 2 dp; blue where MW not disclosed; blank for energy-only add-ons)
    if mw: hval, hfont = round(mwh / mw, 2), F
    elif mw == 0: hval, hfont = None, F
    else: hval, hfont = hrs, FBLUE
    put(wo, rr, OCc['MWh'], mwh, fmt=NUM)
    put(wo, rr, OCc['Hours'], hval, hfont, DEC1)
    m_, h_ = f"{L(OCc['MWh'])}{rr}", f"{L(OCc['Hours'])}{rr}"
    put(wo, rr, OCc['MW'], f'=IF(N({h_})>0,{m_}/{h_},0)', fmt=NUM)
    if mw == 0: wo.cell(row=rr, column=OCc['Hours']).comment = Comment('Energy-only add-on (MWh added to existing MW) – no MW added', 'Spark')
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

# ---------------------------------------------------------------- project sheets: already built / still to build (needs Operational)
for key in ('SB', 'RS'):
    ws = wb[SH[key]]; C = CMAP[key]
    for i, x in enumerate(PROWS[key]):
        r = r0 + i
        mr, sh, hh = (f"{L(C[n])}{r}" for n in ('Master row #', 'Storage MWh', 'Duration (h)'))
        b_, u_ = f"{L(C['Already built MWh'])}{r}", f"{L(C['Still to build MWh'])}{r}"
        put(ws, r, C['Already built MWh'], f'=SUMIFS({OR("MWh")},{OR("Award (master row #)")},{mr},{OR("Include (1/0)")},1,{OR("COD")},"<="&{IN["asof"]})', FG, NUM)
        put(ws, r, C['Still to build MWh'], f'=MAX(0,{sh}-{b_})', fmt=NUM)
        put(ws, r, C['Still to build MW'], f'=IF(N({hh})>0,{u_}/{hh},0)', fmt=NUM)
        if x['src_row'] in JUDGEMENT: ws.cell(row=r, column=C['Already built MWh']).comment = Comment(JUDGEMENT[x['src_row']], 'Spark')
    ws.auto_filter.ref = f'B4:{L(1 + len(COLS[key]))}{LAST[key]}'
    ws.column_dimensions[L(C['Already built MWh'])].width = 9; ws.column_dimensions[L(C['Still to build MWh'])].width = 9

# ---------------------------------------------------------------- layout constants shared by Future Awards and Model
FYS = list(range(2024, 2033)); YC0 = 4; NY = len(FYS)
def ycol(j): return L(YC0 + j)
NYA = 'Not yet awarded'
MP = PLAYERS[:-1] + ['Adani Green', 'Others']       # Adani Green = Khavda own build (its tender awards sit in Others)
NP = len(MP)
r_aw, r_mw, r_mwh = 5, 11, 17                        # 1 awarding (GWh, GW), 2 India MW, 3 India MWh
AW_GWH_ROW, AW_GW_ROW = r_aw + 2, r_aw + 3
r_add = {'MWh': r_mwh + 7}; r_cap = {'MWh': r_add['MWh'] + NP + 4}
r_add['MW'] = r_cap['MWh'] + NP + 4; r_cap['MW'] = r_add['MW'] + NP + 4
AW_EST = {2027: (42.5, 'FY27 total: 28.5 GWh awarded to date + ~14 GWh in Dec-Mar (~69.5 GWh still in tender x 80% x ~25%). Future part = this total less awards to date.'),
          2028: (42.0, 'FY28: balance of the tender pipeline (69.5 GWh x 80% x 75%)'),
          2029: (40.0, 'Run-rate: awards ran ~50 GWh/yr FY25-27; 40 GWh/yr assumes a slower pace once VGF tranche-2 and the PPA backlog clear'),
          2030: (40.0, 'Run-rate'), 2031: (40.0, 'Run-rate'), 2032: (40.0, 'Run-rate')}   # GWh, total awarded in the year

# ---------------------------------------------------------------- Future Awards: estimated awards as project-like rows (feed Model via the same lookup)
SH['FA'] = 'Future Awards'
wf_ = wb.create_sheet(SH['FA']); std(wf_, {'B': 9, 'C': 12, 'D': 11, 'E': 16, 'J': 11})
title(wf_, 2, 'Future awards (not yet awarded) – estimated awards from Model section 3, laid out like the project sheets')
put(wf_, 3, 2, 'MWh = future awards (table at right: Model total less already awarded), split H1 / H2; SCOD = award month + signing lag + average construction period (Inputs); Expected COD FY as in project sheets.', FI)
FAC = ['Award FY', 'Tranche', 'Award month', 'Developer', 'Storage MWh', 'Duration (h)', 'Storage MW', 'SCOD (derived)', 'SCOD FY', 'Expected COD FY', 'Still to build MWh', 'Still to build MW']
header(wf_, 4, 2, FAC); CMAP['FA'] = {n: 2 + i for i, n in enumerate(FAC)}; C = CMAP['FA']
# split of each year's total award estimate: future = total (Model) - already awarded (project sheets)
SPC = 15; header(wf_, 4, SPC, ['Award FY', 'Total awarded (MWh, Model)', 'Already awarded (MWh)', 'Future awards (MWh)'])
for c_, w_ in ((SPC, 9), (SPC + 1, 13), (SPC + 2, 13), (SPC + 3, 13)): wf_.column_dimensions[L(c_)].width = w_
SPLIT = {}
for k, y in enumerate(sorted(AW_EST)):
    rr = r0 + k; SPLIT[y] = rr
    put(wf_, rr, SPC, y, fmt='0')
    put(wf_, rr, SPC + 1, f'=Model!{ycol(FYS.index(y))}${AW_GWH_ROW}*1000', FG, NUM)
    put(wf_, rr, SPC + 2, '=' + S2('Storage MWh', ('Award FY', f'{L(SPC)}{rr}')), fmt=NUM)
    put(wf_, rr, SPC + 3, f'=MAX(0,{L(SPC+1)}{rr}-{L(SPC+2)}{rr})', FB, NUM)
put(wf_, r0 + len(AW_EST), SPC, 'Future = total less awards already in the project sheets, so new awards reduce it and the year total stays.', FI)
fa_rows = [(2027, 'Dec-Mar', datetime.datetime(2027, 2, 1), 1.0)]
for y in range(2028, 2033): fa_rows += [(y, 'H1', datetime.datetime(y - 1, 7, 1), 0.5), (y, 'H2', datetime.datetime(y, 1, 1), 0.5)]
for i, (y, tr_, am, share) in enumerate(fa_rows):
    r = r0 + i
    put(wf_, r, C['Award FY'], f'={fy(L(C["Award month"]) + str(r))}', fmt='0'); put(wf_, r, C['Tranche'], tr_)
    put(wf_, r, C['Award month'], am, fmt=MON); put(wf_, r, C['Developer'], NYA)
    put(wf_, r, C['Storage MWh'], f'={L(SPC+3)}${SPLIT[y]}*{share}', fmt=NUM)
    put(wf_, r, C['Duration (h)'], f'={IN["nh"]}', FBLUE, DEC1)
    sh_, hh_, a_, s_ = (f'{L(C[n])}{r}' for n in ('Storage MWh', 'Duration (h)', 'Award month', 'SCOD (derived)'))
    put(wf_, r, C['Storage MW'], f'=IF(N({hh_})>0,{sh_}/{hh_},0)', fmt=NUM)
    put(wf_, r, C['SCOD (derived)'], f'=EDATE({a_},{IN["lag"]}+ROUND(({IN["m_sa"]}+{IN["m_re"]})/2,0))', fmt=MON)
    put(wf_, r, C['SCOD FY'], '=' + fy(s_), fmt='0')
    ex = f"IF({s_}<{IN['asof']},EDATE({IN['asof']},{IN['m_late']}),{s_})"
    put(wf_, r, C['Expected COD FY'], '=' + fy(ex), fmt='0')
    put(wf_, r, C['Still to build MWh'], f'={sh_}', fmt=NUM)
    put(wf_, r, C['Still to build MW'], f'={L(C["Storage MW"])}{r}', fmt=NUM)
LAST['FA'] = r0 + len(fa_rows) - 1
tr2 = LAST['FA'] + 1; put(wf_, tr2, 2, 'Total', FB)
for n in ('Storage MWh', 'Storage MW'): c = L(C[n]); put(wf_, tr2, C[n], f'=SUM({c}{r0}:{c}{LAST["FA"]})', FB, NUM)
wf_.freeze_panes = 'B5'
# ---- market share used to allocate future awards (formula: share of storage MWh awarded FY25 to date; overwrite to change)
SH0 = r0 + len(AW_EST) + 3
header(wf_, SH0 - 1, SPC, ['Player', 'Awarded FY25-FY27 YTD (MWh)', 'Share of future awards', ''])
for k, p in enumerate(PLAYERS):
    rr = SH0 + k
    put(wf_, rr, SPC, p); put(wf_, rr, SPC + 1, '=' + S2('Storage MWh', ('Developer', f'{L(SPC)}{rr}'), ('Award FY', '">=2025"')), fmt=NUM)
    put(wf_, rr, SPC + 2, f'={L(SPC+1)}{rr}/{L(SPC+1)}${SH0 + len(PLAYERS)}', fmt='0.0%')
SH1 = SH0 + len(PLAYERS) - 1
put(wf_, SH1 + 1, SPC, 'Total', FB); put(wf_, SH1 + 1, SPC + 1, f'=SUM({L(SPC+1)}{SH0}:{L(SPC+1)}{SH1})', FB, NUM); put(wf_, SH1 + 1, SPC + 2, f'=SUM({L(SPC+2)}{SH0}:{L(SPC+2)}{SH1})', FB, '0%')
put(wf_, SH1 + 2, SPC, 'Future awards (left table) are allocated to players by these shares in the Model. Overwrite a share to test a view.', FI)
SHR = (f"'{SH['FA']}'!${L(SPC)}${SH0}:${L(SPC)}${SH1}", f"'{SH['FA']}'!${L(SPC+2)}${SH0}:${L(SPC+2)}${SH1}")
# ---- own build outside tenders (merchant / captive / group offtake / bilateral) – company-guided, punched
OWN = [('Adani Green', 'Khavda own build (group offtake AESL) – to >10 GWh by FY27 guidance', 2027, 3368, 3, 'AGEL Q2FY27 call 22-Oct-26: ">10 GWh" FY27; 6,632 MWh at 30-Sep-26'),
       ('Adani Green', 'Khavda own build – FY28 (guidance 15+ GWh/yr, haircut to 10 for transmission delays)', 2028, 10000, 3, 'AGEL Q1/Q2FY27 calls: "15 or higher" GWh/yr; Phase-3 transmission slipped to Mar-27'),
       ('Adani Green', 'Khavda own build – FY29', 2029, 10000, 3, 'AGEL: "40-50 GWh" by FY29-30'),
       ('Adani Green', 'Khavda own build – FY30', 2030, 10000, 3, 'AGEL: "50 GWh of batteries till FY30" (Q1); "nearer to 40, 50" (Q2)'),
       ('Adani Green', 'Khavda / Rajasthan own build – FY31', 2031, 10000, 3, 'No guidance beyond FY30 – held at 10 GWh/yr'),
       ('Adani Green', 'Khavda / Rajasthan own build – FY32', 2032, 10000, 3, 'No guidance beyond FY30 – held at 10 GWh/yr'),
       ('Serentica', 'Bikaner C&I RTC – balance of 1 GWh (phase 1 200 MWh built)', 2028, 800, 4, 'Saur Energy / pv magazine Aug-26; C&I, outside tenders'),
      ] + OWN_PLUGS
OB0 = tr2 + 4
section(wf_, OB0 - 2, 'Own build outside tenders (merchant / captive / group offtake) – company-guided, blue = punched')
header(wf_, OB0 - 1, 2, ['Player', 'Description', 'COD FY', 'MWh', 'Hours', 'MW', 'Source'])
for k, (p, d, y, mwh, h, src) in enumerate(OWN):
    rr = OB0 + k
    put(wf_, rr, 2, p); put(wf_, rr, 3, d); put(wf_, rr, 4, y, fmt='0'); put(wf_, rr, 5, mwh, FBLUE, NUM); put(wf_, rr, 6, h, FBLUE, DEC1)
    put(wf_, rr, 7, f'=IF(N(F{rr})>0,E{rr}/F{rr},0)', fmt=NUM); put(wf_, rr, 8, src, FI)
OB1 = OB0 + len(OWN) - 1
put(wf_, OB1 + 1, 2, 'Total', FB); put(wf_, OB1 + 1, 5, f'=SUM(E{OB0}:E{OB1})', FB, NUM); put(wf_, OB1 + 1, 7, f'=SUM(G{OB0}:G{OB1})', FB, NUM)
wf_.column_dimensions['C'].width = 16
OWNR = {'player': f"'{SH['FA']}'!$B${OB0}:$B${OB1}", 'fy': f"'{SH['FA']}'!$D${OB0}:$D${OB1}", 'MWh': f"'{SH['FA']}'!$E${OB0}:$E${OB1}", 'MW': f"'{SH['FA']}'!$G${OB0}:$G${OB1}"}
def S3(col, *crit):
    """SUMIFS over the two project sheets + Future Awards."""
    return '+'.join('SUMIFS(' + ','.join([RNG(k, col)] + [f'{RNG(k, c)},{v}' for c, v in crit]) + ')' for k in ('SB', 'RS', 'FA'))

# ---------------------------------------------------------------- Model: base (Operational) + additions (built + still to build, incl. future awards)
wm = wb.create_sheet('Model'); std(wm, {'B': 34, 'C': 12})
title(wm, 2, 'India BESS installed capacity – historical and future (MW, MWh, player-wise)')
put(wm, 3, 2, 'Additions = commissioned in the year (Operational) + still-to-build storage by Expected COD FY (project sheets; future awards on the Future Awards sheet, fed by section 3). '
             'Capacity = previous year + additions.', FI)
TOT = {}
put(wm, 4, 2, 'Fiscal year (formulas read this row)', FI)
for j, y in enumerate(FYS): put(wm, 4, YC0 + j, y, FI, '0')
ASOF_FY = f'(YEAR({IN["asof"]})+IF(MONTH({IN["asof"]})>3,1,0))'
def yhead(r, first='Player'):
    header(wm, r, 2, [first, ''] + [''] * NY)
    for j in range(NY):
        c = ycol(j); wm.cell(row=r, column=YC0 + j).value = f'="FY"&RIGHT({c}$4,2)&IF({c}$4<{ASOF_FY},"A","E")'
FUT0 = FYS.index(2027)                               # first column that adds still-to-build
for unit, opscol, uccol, n_add, n_cap in (('MWh', 'MWh', 'Still to build MWh', 4, 5), ('MW', 'MW', 'Still to build MW', 6, 7)):
    r = r_add[unit]; section(wm, r, f'{n_add}. Additions by player, {unit} (A = commissioned; E = commissioned to date + still to build by expected COD)'); r += 1
    yhead(r); r += 1; ra = r
    for p in MP:
        put(wm, r, 2, p, FB if p == 'Acme' else F)
        for j in range(NY):
            c = ycol(j)
            built = f'SUMIFS({OR(opscol)},{OR("Include (1/0)")},1,{OR("Player")},$B{r},{OR("COD FY")},{c}$4,{OR("COD")},"<="&{IN["asof"]})'
            fa_ = f'SUMIFS({RNG("FA", uccol)},{RNG("FA", "Expected COD FY")},{c}$4)*SUMIFS({SHR[1]},{SHR[0]},$B{r})'
            own_ = f'SUMIFS({OWNR[unit]},{OWNR["player"]},$B{r},{OWNR["fy"]},{c}$4)'
            ucf = ('+' + S2(uccol, ('Developer', f'$B{r}'), ('Expected COD FY', f'{c}$4')) + '+' + fa_ + '+' + own_) if j >= FUT0 else ''
            put(wm, r, YC0 + j, f'={built}{ucf}', FB if p == 'Acme' else F, NUM)
        r += 1
    put(wm, r, 2, 'India', FB)
    for j in range(NY): c = ycol(j); put(wm, r, YC0 + j, f'=SUM({c}{ra}:{c}{r-1})', FB, NUM)
    TOT[('add', unit)] = r
    r = r_cap[unit]; section(wm, r, f'{n_cap}. Installed capacity by player, {unit} (end of year) = previous year + additions'); r += 1
    yhead(r); r += 1; rc = r
    for k, p in enumerate(MP):
        put(wm, r, 2, p, FB if p == 'Acme' else F)
        base = f'SUMIFS({OR(opscol)},{OR("Include (1/0)")},1,{OR("Player")},$B{r},{OR("COD FY")},"<"&$D$4)'
        for j in range(NY):
            prev = base if j == 0 else f'{ycol(j-1)}{r}'
            put(wm, r, YC0 + j, f'={prev}+{ycol(j)}{ra + k}', FB if p == 'Acme' else F, NUM)
        r += 1
    put(wm, r, 2, 'India', FB)
    for j in range(NY): c = ycol(j); put(wm, r, YC0 + j, f'=SUM({c}{rc}:{c}{r-1})', FB, NUM)
    TOT[('cap', unit)] = r
# ---------------- 1. awarding: total awarded per year (actual for past years; punched total for current / future years)
r = r_aw; section(wm, r, '1. India – storage awarded (actual to FY26; FY27 onwards = punched total incl. awards to date)'); r += 1
yhead(r, ''); r += 1
put(wm, AW_GWH_ROW, 2, 'Total awarded, GWh', FB); put(wm, AW_GW_ROW, 2, 'Total awarded, GW', FB)
for j, y in enumerate(FYS):
    c = ycol(j)
    act_mwh = S2('Storage MWh', ('Award FY', f'{c}$4')); act_mw = S2('Storage MW', ('Award FY', f'{c}$4'))
    if y in AW_EST:
        cell = put(wm, AW_GWH_ROW, YC0 + j, AW_EST[y][0], FBLUEB, DEC1); cell.comment = Comment(AW_EST[y][1], 'Spark')
        fut = f"'{SH['FA']}'!{L(SPC+3)}{SPLIT[y]}"
        put(wm, AW_GW_ROW, YC0 + j, f'=({act_mw}+{fut}/{IN["nh"]})/1000', FB, DEC1)
    else:
        put(wm, AW_GWH_ROW, YC0 + j, f'=({act_mwh})/1000', FB, DEC1)
        put(wm, AW_GW_ROW, YC0 + j, f'=({act_mw})/1000', FB, DEC1)
put(wm, AW_GW_ROW + 1, 2, 'Blue = punched total for the year. The not-yet-awarded part (total less awards already in the project sheets) feeds the Future Awards sheet; GW = awarded MW + future MWh / 4h.', FI)
# ---------------- India summary
for r, unit in ((r_mw, 'MW'), (r_mwh, 'MWh')):
    section(wm, r, f'{2 if unit == "MW" else 3}. India – installed BESS capacity, {unit}'); r += 1
    yhead(r, ''); r += 1
    put(wm, r, 2, f'Installed, end of year ({unit})', FB)
    for j in range(NY): put(wm, r, YC0 + j, f'={ycol(j)}{TOT[("cap", unit)]}', FB, NUM)
    r += 1; put(wm, r, 2, 'Additions in year')
    for j in range(NY): put(wm, r, YC0 + j, f'={ycol(j)}{TOT[("add", unit)]}', fmt=NUM)
    r += 1; put(wm, r, 2, '  of which commissioned to as-of date', FI)
    put(wm, r, YC0 + FUT0, '=' + ops_sum(unit, f',{OR("COD FY")},{ycol(FUT0)}$4', 'ASOF'), FI, NUM)
    if unit == 'MWh':
        r += 1; put(wm, r, 2, 'Average duration (h)', FI)
        for j in range(NY): put(wm, r, YC0 + j, f'=IF({ycol(j)}{r_mw+2}>0,{ycol(j)}{r_mwh+2}/{ycol(j)}{r_mw+2},"")', FI, DEC1)
wm.freeze_panes = 'D5'

# ---------------------------------------------------------------- Inputs
wi = wb.create_sheet('Inputs'); std(wi, {'B': 62, 'C': 10, 'D': 11, 'E': 70})
title(wi, 2, 'Inputs – every assumption in the workbook (blue)')
def ihead(r, t): header(wi, r, 2, [t, 'Unit', 'Value', 'Comment'])
ihead(4, 'Storage sizing')
for r, lab, unit, v, fmt, cm in ((5, 'Hours where storage duration is not stated or disclosed', 'hours', 4, DEC1, 'Blue hours in the project sheets (MW = MWh / hours)'),
                                  (6, 'FDRE – MWh per contracted MW where nothing disclosed', 'MWh/MW', 2.46, DEC, 'Average of FDRE awards that state storage in the tender'),
                                  (7, 'RTC (FY26-27 awards) – MWh per contracted MW where nothing disclosed', 'MWh/MW', 4.0, DEC, '6h night peak at 90% less wind; disclosed RTC awards 2.5-9.6')):
    put(wi, r, 2, lab); put(wi, r, 3, unit); put(wi, r, 4, v, FBLUE, fmt); put(wi, r, 5, cm, FI)
ihead(9, 'Timing')
for r, lab, unit, v, fmt, cm in ((10, 'As-of date (Operational cut-off)', 'date', ASOF, 'dd-mmm-yy', ''),
                                  (11, 'Construction period – standalone BESS', 'months', 18, '0', 'MoP BESS guidelines / VGF: 18 months from BESPA signing'),
                                  (12, 'Construction period – RE + storage (FDRE, RTC, solar/hybrid + ESS, peak)', 'months', 24, '0', 'MoP FDRE / RTC guidelines: 24 months from PPA signing'),
                                  (13, 'Award to PPA / BESPA signing (incl. typical slippage)', 'months', 18, '0', 'Companies report 6-13 month PPA / PSA and transmission slippage (NTPC, NLC, Juniper, Reliance, CRISIL); 0 = count construction from award'),
                                  (14, 'Overdue awards not yet built – expected COD = as-of date + ', 'months', 6, '0', 'Applies where derived SCOD is before the as-of date')):
    put(wi, r, 2, lab); put(wi, r, 3, unit); put(wi, r, 4, v, FBLUE, fmt); put(wi, r, 5, cm, FI)
ihead(16, 'Future awards (not yet awarded)')
put(wi, 17, 2, 'Duration of new awards'); put(wi, 17, 3, 'hours'); put(wi, 17, 4, 4, FBLUE, DEC1); put(wi, 17, 5, 'Recent tenders mostly 4h; MW = MWh / hours. Award estimates are punched in Model section 3.', FI)
