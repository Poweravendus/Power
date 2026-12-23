"""Technology outlook slides and Part 3 (demand-supply outlook).
All forecast numbers come from the frozen demand-supply model (21-Dec-2026),
extracted to outlook/data.json by the extraction step; history from the same model."""
import json, datetime as dt, collections
D = json.load(open('/tmp/claude-0/s/825975579187/scratchpad/outlook/data.json'))
MOD = D['model']
SRC_M = 'Source: Central Electricity Authority, MNRE, Avendus Spark Research'
SRC_CEA = 'Source: Central Electricity Authority, Avendus Spark Research'
SRC_BIDS_OL = 'Source: SECI, NTPC, NHPC, SJVN, State agencies, Ministry of Power, Avendus Spark Research'
import sys as _sys; _sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad')
import rebids as RB
from mdb import row
NAVY, LB, AMB, GRY, GRN, RED, PUR, ORG = '336699', '0EAFE2', 'FFC000', 'A5A5A5', '92D050', 'C00000', '4D4D4D', 'ED7D31'


def pct(x, d=0): return f"{x*100:.{d}f}%"
def lab(f): return f + 'E' if int(f[2:]) >= 27 else f
def fys(a, b): return [f'FY{y:02d}' for y in range(a, b + 1)]
def mv(r, f):
    v = MOD[str(r)].get(f)
    return v if isinstance(v, (int, float)) else None
def ser(r, fl, k=1000): return [(mv(r, f) or 0) / k for f in fl]
def avg2(r, f):
    p = f'FY{int(f[2:]) - 1:02d}'
    return ((mv(r, f) or 0) + (mv(r, p) or 0)) / 2
HIST = fys(16, 26); FC = fys(27, 30); ALL = HIST + FC
C = [lab(f) for f in ALL]


# ------------------------------------------------------------------ Thermal
def coal_outlook(B):
    sec = [('Central', 113, NAVY), ('State', 114, LB), ('Private', 115, AMB)]
    add = D['coal_add']
    addv = {s: [float(add[s].get(f) or 0) for f in FC] for s in ('Central', 'State', 'Private')}
    tot = [sum(addv[s][i] for s in addv) for i in range(len(FC))]
    c26, c31 = mv(116, 'FY26') / 1000, mv(116, 'FY30') / 1000
    eve = [mv(40, f) / 1000 for f in FC]
    early, late = sum(tot[:3]), sum(tot[3:])
    sh26 = mv(259, 'FY26') / mv(270, 'FY26'); sh31 = mv(259, 'FY30') / mv(270, 'FY30')
    after30 = sum(float(D['coal_add'][s_].get(f) or 0) for s_ in ('Central', 'State', 'Private') for f in ('FY31', 'FY32', 'FY33', 'FY34'))
    B.slide('Thermal', 'Capacity',
        f"Coal Outlook – capacity rises from {c26:.0f}GW (FY26) to {c31:.0f}GW by FY30E; only ~{early/3:.1f}GW a year arrives in FY27E–FY29E before {late:.0f}GW lands in FY30E",
        [{'kind': 'stacked', 'title': 'Coal & Lignite Capacity by Sector, GW (year end)', 'cats': C,
          'series': [(s, ser(r, ALL)) for s, r, _ in sec], 'colors': [c for *_, c in sec], 'fmt': '0', 'totals': True, 'label_series': [],
          'highlight': {'from': 'FY27E', 'to': 'FY30E', 'label': f"+{c31-c26:.0f}GW in FY27E–FY30E"}},
         {'kind': 'stacked', 'title': 'Coal & Lignite Capacity Additions by Sector, GW (expected year of commissioning)', 'cats': [lab(f) for f in FC],
          'series': [(s, addv[s]) for s, *_ in sec], 'colors': [c for *_, c in sec], 'fmt': '0.0;-0.0;;', 'totals': True, 'label_series': [],
          'highlight': {'from': 'FY27E', 'to': 'FY29E', 'label': f"~{early/3:.1f}GW a year"}}],
        [f"By FY30E, central PSUs add {sum(addv['Central']):.1f}GW, state gencos {sum(addv['State']):.1f}GW and private developers {sum(addv['Private']):.1f}GW, including 3.7GW of stalled plants revived through insolvency",
         f"FY27E–FY29E add {early:.1f}GW in all, while the evening peak grows ~{sum(eve[:3])/3:.0f}GW a year – new coal covers less than a third of the rise",
         f"FY30E brings {late:.0f}GW, mostly NTPC and Adani units, and a further ~{after30:.0f}GW of under-construction and announced coal is due after FY30; on India's record (52% of target delivered since FY18), some of it will slip",
         "Coal runs at ~70% in FY27E–FY28E while new capacity lags demand; as solar takes more of the daytime, coal's main job becomes being available at the evening peak"],
        SRC_CEA, note="Demand-supply model (21-Dec-2026), 'Model with Storage' rows 113-116 and UC sheet rows 196-199. Our date = CEA Broad Status (Oct-26) anticipated date + 3 months; NCLT revivals and company-announced units on company timelines. Capacity net of retirements.")


def gas_slide(B, OUT, fy_plf, M, MON, idx):
    import csv
    fys_ = list(range(17, 28)); cats = [f"FY{y}" for y in fys_[:-1]] + ['8MFY27']
    gp = fy_plf('PLFs', 17, fys_)
    gc = [OUT['cap']['Gas'][i] for i in range(1, 11)] + [19.144]          # 8MFY27: CEA Nov-26 (19.1GW)
    G = [r for r in csv.DictReader(open('/tmp/claude-0/s/825975579187/scratchpad/gasdata/gas_prices_bbg.csv')) if r['month'] >= '2019-04' and r['JKM_spot']]
    f_ = lambda r, k: float(r[k]) if r[k] else None
    mcat = [dt.date(int(r['month'][:4]), int(r['month'][5:]), 1) for r in G]
    jkm = [f_(r, 'JKM_spot') for r in G]; ttf = [f_(r, 'TTF') for r in G]; hh = [f_(r, 'HenryHub') for r in G]; jlc = [f_(r, 'Japan_LNG_contract_WB') for r in G]
    i25 = [r['month'] for r in G].index('2025-11')
    fx, hr = 93.63, 7.0   # Nov-26 Rs/USD, US Federal Reserve H.10 (FRED EXINUS)
    spot_cost = jkm[-1] * hr * fx / 1000; term_cost = jlc[-1] * hr * fx / 1000
    B.slide('Thermal', 'Capacity',
        f"Gas – ~19GW running at ~{pct(gp[-1],0)} PLF; spot LNG has jumped to ${jkm[-1]:.0f}/MMBtu (JKM, Nov'26), so gas fuel cost alone is Rs{term_cost:.0f}–{spot_cost:.0f}/kWh and stays a peak-month backstop",
        [{'kind': 'barline', 'title': 'Gas Capacity (GW) and PLF (%)', 'cats': cats,
          'series': [('Gas capacity, GW', gc), ('PLF, %', gp, 'line')], 'fmt': '0.0', 'line_min': -0.5, 'line_max': 0.3},
         {'kind': 'line', 'title': 'Gas and LNG Prices, USD/MMBtu (monthly average)', 'cats': mcat,
          'series': [('Asia spot LNG (JKM)', jkm), ('Japan LNG import (term contracts)', jlc), ('Europe (Dutch TTF)', ttf), ('US (Henry Hub)', hh)],
          'fmt': '0', 'colors': [NAVY, LB, AMB, GRY], 'clean': True, 'show_vaxis': True, 'vmin': 0, 'vmax': 70, 'date_major': 12,
          'highlight': {'from': str(mcat[i25]), 'to': str(mcat[-1]), 'label': f"JKM ${jkm[i25]:.0f} to ${jkm[-1]:.0f} in a year"}}],
        [f"Gas PLF fell from ~23% in FY17–FY21 to 11–15% in FY23–FY26; it is ~{pct(gp[-1],0)} in 8MFY27 as plants were run for the summer and evening peaks",
         f"Asian spot LNG (JKM) rose from ${jkm[i25]:.0f} to ${jkm[-1]:.0f}/MMBtu between Nov'25 and Nov'26, in line with Europe (TTF ${ttf[-1]:.0f}); term LNG on oil-linked contracts is ~${jlc[-1]:.0f}/MMBtu",
         f"Fuel alone costs a gas plant ~Rs{term_cost:.0f}/kWh on term LNG and ~Rs{spot_cost:.0f}/kWh on spot cargoes – above the ~Rs7/kWh average evening price on IEX and the Rs10/kWh price cap, so gas runs only when directed",
         "MoP kept ~10GW of gas on standby for summer 2026 evenings; with no new gas plants being built, gas remains a ~10GW evening backstop, not a growing source"],
        'Source: Bloomberg, World Bank, CEA, Ministry of Power, IEX, Avendus Spark Research',
        note="Gas PLF: CEA (PLFs row 17), FY = average of monthly values. Prices: Bloomberg (AJKMM1 OECM Index JKM M1 swap, TTFUM1 Index Dutch TTF in USD/MMBtu, NGUSHHUB Index Henry Hub), monthly averages to Nov-26; Japan LNG import price from World Bank Pink Sheet (Dec-2026). Fuel cost = price x 7,000 Btu/kWh x Rs93.63/USD (Nov-26, US Fed H.10) (excl. regas and transport). MoP summer 2026 directions (PIB, Mar-26).")


# ------------------------------------------------------------------ Hydro & PSP
def _ffy(f): return f'FY{int(f[2:]):02d}' if f else None

def hydro_uc(B):
    H = [x for x in D['hydro'] if x['mw']]
    tot = sum(x['mw'] for x in H) / 1000
    yrs = fys(27, 30)
    add = {s: [sum(x['mw'] for x in H if x['sector'] == s and x['fy'] == f) / 1000 for f in yrs] + [sum(x['mw'] for x in H if x['sector'] == s and x['fy'] and int(x['fy'][2:]) > 30) / 1000] for s in ('Central', 'State', 'Private')}
    by31 = sum(x['mw'] for x in H if x['fy'] and int(x['fy'][2:]) <= 30) / 1000
    plant = collections.defaultdict(lambda: [0, ''])
    for x in H:
        n = x['plant'].split('(')[0].strip().replace('Multipurpose Project', '').strip()
        plant[n][0] += x['mw']; plant[n][1] = max(plant[n][1], x['fy'] or '')
    yl = lambda f: f + 'E' if int(f[2:]) <= 30 else 'after FY30'
    top = sorted(plant.items(), key=lambda kv: kv[1][0])[-12:]
    sl = []
    for x in H:
        if x['cea'] and x['our']:
            a, b = dt.date.fromisoformat(x['cea'][:10]), dt.date.fromisoformat(x['our'][:10])
            sl.append((b - a).days / 30.4)
    cen = sum(x['mw'] for x in H if x['sector'] == 'Central') / 1000
    sub = sum(x['mw'] for x in H if 'Subansiri' in x['plant']) / 1000
    B.slide('Hydro', 'Renewables',
        f"Hydro Pipeline – {tot:.1f}GW under construction, but only {by31:.1f}GW arrives by FY30E; the big Himalayan projects (Dibang, Teesta VI, Tato-II) come later",
        [{'kind': 'stacked', 'title': 'Hydro Capacity Additions by Sector, GW (expected year of commissioning)', 'cats': [lab(f) for f in yrs] + ['After FY30'],
          'series': [(s, add[s]) for s in add], 'colors': [NAVY, LB, AMB], 'fmt': '0.0;-0.0;;', 'totals': True, 'label_series': [],
          'highlight': {'from': 'FY27E', 'to': 'FY30E', 'label': f"{by31:.1f}GW by FY30E"}},
         {'kind': 'hbar', 'title': 'Largest Hydro Projects Under Construction, GW (expected year of completion)', 'cats': [f"{k.replace('Tato - II', 'Tato-II').replace('Teesta St. VI NHPC', 'Teesta VI (NHPC)').replace('Teesta St. VI', 'Teesta VI')} ({yl(v[1])})" for k, v in top],
          'series': [('Capacity, GW', [v[0] / 1000 for _, v in top])], 'fmt': '0.00', 'gap': 40}],
        [f"Central PSUs (NHPC, NEEPCO, SJVN, THDC, NTPC) build {cen:.1f}GW of the {tot:.1f}GW",
         "Subansiri Lower has 5 of 8 units running (NHPC, Oct'26; CEA's Nov'26 list still shows 1.25GW to come), the rest due by Mar'27; Kiru, Pakal Dul and Polavaram follow; NHPC targets Dibang (2.9GW) by Feb'32",
         "Large hydro slips: Subansiri Lower was halted by protests in 2011–19 and its cost rose from Rs62.9bn to ~Rs300bn; four J&K Chenab projects run ~3.5 years late (slope failure, land, agitation)",
         "At ~1.5–2GW a year, hydro cannot carry the evening peak – pumped storage is the faster-growing part"],
        'Source: CEA, NHPC, Parliament replies, media reports, Avendus Spark Research',
        note="CEA hydro projects under execution (30-Nov-2026) and expected years in the demand-supply model. Subansiri: NHPC (Q2FY27 disclosure, Oct-26; annual report FY26), halt Dec-2011 to Oct-2019 (Deccan Herald), original cost Rs6,285cr (Parliament reply, Feb-2025). Chenab projects (Pakal Dul, Kiru, Kwar, Ratle): Rajya Sabha reply via PSU Watch. Lakhwar (300MW) included in 'After FY30'.")


def psp(B):
    P = [x for x in D['psp'] if x['mw']]
    tot = sum(x['mw'] for x in P) / 1000
    yrs = fys(27, 30)
    add = {s: [sum(x['mw'] for x in P if x['sector'] == s and x['fy'] == f) / 1000 for f in yrs] + [sum(x['mw'] for x in P if x['sector'] == s and x['fy'] and int(x['fy'][2:]) > 30) / 1000] for s in ('Central', 'State', 'Private')}
    priv = sum(x['mw'] for x in P if x['sector'] == 'Private') / 1000
    by31 = sum(x['mw'] for x in P if x['fy'] and int(x['fy'][2:]) <= 30) / 1000
    f3031 = sum(x['mw'] for x in P if x['fy'] == 'FY30') / 1000
    B.slide('Hydro', 'Renewables',
        f"Pumped Storage – {tot:.1f}GW in the pipeline vs 7.4GW installed today (only ~3.3GW of it pumps; the rest runs as hydro); {by31:.1f}GW of it arrives by FY30E ({f3031+1e-6:.1f}GW in FY30E alone), led by private developers",
        [{'kind': 'bar', 'title': "Pumped Storage Projects by CEA Stage, GW (Nov'26)", 'cats': ['In operation', 'Under construction', 'DPR concurred', 'Survey & investigation'],
          'series': [('Capacity, GW', [7.43, 16.82, 10.40, 84.0])], 'fmt': '0.0', 'colors': [NAVY], 'gap': 60},
         {'kind': 'stacked', 'title': 'Pumped Storage Capacity Additions by Sector, GW (expected year of commissioning)', 'cats': [lab(f) for f in yrs] + ['After FY30'],
          'series': [(s, add[s]) for s in add], 'colors': [NAVY, LB, AMB], 'fmt': '0.0;-0.0;;', 'totals': True, 'label_series': [],
          'highlight': {'from': 'FY30E', 'to': 'FY30E', 'label': f"{f3031+1e-6:.1f}GW in FY30E"}}],
        ["CEA counts 12 projects (16.8GW) under construction; the pipeline adds Tehri's last unit, Shirawta (1.8GW) and Kandhaura (1.5GW)",
         f"Private developers hold {priv:.1f}GW: Greenko 3.5GW, Torrent 3GW, JSW 3GW, Tata Power 2.8GW, Adani Green 2GW",
         f"Only {by31 - f3031:.1f}GW comes before FY30E (Chitravathi, Gandhi Sagar); Tata targets Bhivpuri in H1 CY29; Torrent's 3GW Karjat is at an early stage and faces local opposition over tree felling",
         "MoP guidelines size pumped storage for 6+ hours of discharge vs up to 4 hours for batteries; CEA lists another 94GW at early stages"],
        'Source: CEA, Ministry of Power, company filings, media reports, Avendus Spark Research',
        note="CEA Status of Pumped Storage Development (Nov-2026); expected years from the demand-supply model. Company timelines: Tata Power (Q2FY27), Adani Green (Q2FY27), Torrent Power (Nov-26) disclosures; Gandhi Sagar Dec'26 target (PIB/CEA, Jul-26). Karjat opposition: Newslaundry (28-Oct-26), Construction World. MoP Guidelines to Promote Development of Pump Storage Projects (Apr-2023).")


def hydro_outlook(B):
    hy = ser(119, ALL); ps = ser(125, ALL)
    hist_ps = [p if f >= 'FY27' else p for p, f in zip(ps, ALL)]
    eh = [avg2(119, f) * mv(229, f) / 1000 for f in fys(26, 30)]
    ep = [avg2(125, f) / 1000 for f in fys(26, 30)]
    t26, t31 = hy[ALL.index('FY26')] + ps[ALL.index('FY26')], hy[-1] + ps[-1]
    padd_tot = sum(float(D['psp_add'][s_].get(f) or 0) for s_ in ('Central', 'State', 'Private') for f in ('FY27', 'FY28', 'FY29', 'FY30')) / 1000
    B.slide('Hydro', 'Renewables',
        f"Hydro & Pumped Storage Outlook – {t26:.0f}GW (FY26) to {t31:.0f}GW by FY30E; pumped storage adds ~{padd_tot:.1f}GW, mostly in FY30E",
        [{'kind': 'stacked', 'title': 'Hydro and Pumped Storage Capacity, GW (year end)', 'cats': C,
          'series': [('Hydro', hy), ('Pumped storage', hist_ps)], 'colors': [NAVY, LB], 'fmt': '0;-0;;', 'totals': True, 'label_series': [],
          'highlight': {'from': 'FY27E', 'to': 'FY30E', 'label': f"+{t31-t26:.0f}GW by FY30E"}},
         {'kind': 'stacked', 'title': 'Hydro and Pumped Storage Available at the Evening Peak, GW', 'cats': [lab(f) for f in fys(26, 30)],
          'series': [('Hydro (57% of capacity)', eh), ('Pumped storage (100%)', ep)], 'colors': [NAVY, LB], 'fmt': '0', 'totals': True, 'label_series': []}],
        [f"Hydro capacity rises ~{(hy[-1]-hy[ALL.index('FY27')])/3:.1f}GW a year to FY30E; the FY27 step reflects 3.8GW of older pumped storage plants that run as conventional hydro, counted in hydro",
         f"Pumped storage adds {padd_tot:.1f}GW in FY27E–FY30E, reaching {ps[-1]:.1f}GW; FY30E alone adds {ps[ALL.index('FY30')]-ps[ALL.index('FY29')]:.1f}GW",
         f"At the evening peak, hydro and pumped storage together provide ~{eh[0]+ep[0]:.0f}GW today and ~{eh[-1]+ep[-1]:.0f}GW by FY30E",
         f"Hydro energy output depends on the monsoon: FY27E output is {pct(1-mv(262,'FY27')/mv(262,'FY26'),0)} below FY26 after the weak 2026 monsoon and should recover in FY28E with a normal monsoon"],
        SRC_CEA, note="Demand-supply model rows 119 (hydro), 125 (pumped storage), 229 (hydro evening factor 56.9%), 262 (hydro generation). Evening availability uses the average of opening and closing capacity.")


# ------------------------------------------------------------------ Nuclear
def nuclear_outlook(B):
    N = [x for x in D['nuclear'] if x.get('unit')]
    fl = fys(16, 30); cats = [lab(f) for f in fl]
    rows = []
    for x in sorted(N, key=lambda x: x['our']):
        if int(x['fy'][2:]) > 34: continue
        a = dt.date.fromisoformat(x['cea'][:10])
        rows.append([f"{x['plant'].split(' NPP')[0].split(' Atomic')[0]} – {x['unit']}", f"{x['mw']:,.0f}", a.strftime("%b'%y"), x['fy'] + 'E' if int(x['fy'][2:]) <= 30 else 'After FY30'])
    late = [x for x in N if int(x['fy'][2:]) > 34]
    rows.append([f"Gorakhpur, Kaiga, Mahi Banswara – {len(late)} x 700MW", f"{sum(x['mw'] for x in late):,.0f}", "Mar'33–Mar'34", "After FY30"])
    by31 = sum(x['mw'] for x in N if int(x['fy'][2:]) <= 30) / 1000
    tot = sum(x['mw'] for x in N) / 1000
    B.slide('Nuclear', 'Capacity',
        f"Nuclear Outlook – RAPP-8 and the fast breeder (FY28E) and Kudankulam 3–4 (FY29E–FY30E) take capacity from {mv(120,'FY26')/1000:.1f}GW to {mv(120,'FY30')/1000:.1f}GW by FY30E",
        [{'kind': 'bar', 'title': 'Nuclear Installed Capacity, GW (year end)', 'cats': cats, 'series': [('Nuclear capacity, GW', ser(120, fl))], 'fmt': '0.0', 'gap': 50,
          'highlight': {'from': 'FY27E', 'to': 'FY30E', 'label': f"+{(mv(120,'FY30')-mv(120,'FY26'))/1000:.1f}GW in four years"}}],
        [f"FY27E–FY30E adds {(mv(120,'FY30')-mv(120,'FY26'))/1000:.1f}GW (~{(mv(120,'FY30')-mv(120,'FY26'))/4000:.1f}GW a year), against ~0.3GW a year over FY16–FY26: RAPP-8 (0.7GW) and the fast breeder (0.5GW) in FY28E, Kudankulam-3 in FY29E and Kudankulam-4 in FY30E",
         "Kudankulam 3–4 come in FY29E–FY30E, later than the official 2026-27 target, given Russian supply problems; Kudankulam 5–6, Gorakhpur and Mahi Banswara come after FY30",
         f"Generation rises to ~{mv(263,'FY30')/1000:.0f}bn units by FY30E (FY26: {mv(263,'FY26')/1000:.0f}bn units), still ~{pct(mv(263,'FY30')/mv(270,'FY30'),0)} of India's power",
         f"At the evening peak nuclear provides ~{avg2(120,'FY30')*mv(230,'FY30')/1000:.0f}GW by FY30E (~{pct(mv(230,'FY30'),0)} of capacity available, after refuelling outages) – steady, but small next to coal and storage"],
        'Source: CEA, NPCIL, Parliament Standing Committee on Energy, media, Avendus Spark Research', layout='1',
        note="Kudankulam 3-4: Parliamentary Committee report via The Federal (2026). Demand-supply model row 120 and nuclear unit list ('Under Construction Power Plants' rows 173-183). Official dates from CEA/NPCIL.")


# ------------------------------------------------------------------ Solar
def solar_plf(B):
    fl = fys(17, 26)
    gen = ser(265, fl); plf = [mv(202, f) for f in fl]
    capsh = [mv(165, f) for f in fl]
    gensh = [mv(265, f) / mv(270, f) for f in fl]
    B.slide('Solar', 'Renewables',
        f"Solar Generation – in FY26 solar was {pct(capsh[-1],0)} of India's capacity but only {pct(gensh[-1],0)} of generation; the fleet runs at ~{pct(plf[-1],0)} PLF, below what large utility plants achieve",
        [{'kind': 'barline', 'title': 'Solar Generation (bn units) and Fleet PLF (%)', 'cats': fl,
          'series': [('Solar generation, bn units', gen), ('Fleet PLF, %', plf, 'line')], 'fmt': '0', 'line_min': -0.3, 'line_max': 0.25},
         {'kind': 'line', 'title': 'Solar Share of Installed Capacity vs Share of Generation, %', 'cats': fl,
          'series': [('Share of capacity', capsh), ('Share of generation', gensh)], 'fmt': '0%', 'colors': [AMB, NAVY], 'vmin': 0, 'vmax': 0.35, 'show_vaxis': True}],
        [f"Solar generation rose from {gen[0]:.0f}bn units in FY17 to {gen[-1]:.0f}bn units in FY26; it now covers {pct(gensh[-1],0)} of India's generation",
         f"Fleet PLF (generation / average capacity) is ~{pct(plf[-1],1)}; part of the gap to new utility plants is curtailment – Rajasthan held back output from >4GW of commissioned plants in 2026",
         "Large utility plants run higher than the fleet average – e.g. JSW Energy's solar portfolio at 19% PLF in Q2FY27 (company filings), in the monsoon quarter",
         "Solar produces nothing after sunset, so each GW of solar adds energy but no evening-peak capacity – that is the job of storage"],
        SRC_M, note="Demand-supply model history: solar generation row 265, fleet PLF row 202, capacity share row 165; generation share = solar / gross generation (row 270).")


# ------------------------------------------------------------------ RE pipeline and outlook
def re_pipeline(B, RB=None):
    U = D['re_uc']; bt = U['by_type_fy']; ty = U['by_type']
    yrs = fys(27, 30) + ['After FY30']
    v = {t: [bt.get(f'{t}|{f}', 0) / 1000 for f in yrs[:-1]] + [sum(bt.get(f'{t}|FY{y}', 0) for y in range(31, 40)) / 1000] for t in ('Solar', 'Hybrid', 'Wind')}
    tot_uc = sum(t[2] for t in ty.values()) / 1000; tot_aw = sum(t[0] for t in ty.values()) / 1000; tot_cm = sum(t[1] for t in ty.values()) / 1000
    due2 = sum(v[t][0] + v[t][1] for t in v)
    rm = D['re_model']
    built27 = (rm['29']['FY27'] + rm['68']['FY27']) / 1000; due27s = rm['16']['FY27'] / 1000 + rm['56']['FY27'] / 1000; due27c = sum(v[t][0] for t in v)
    st = U['state']; top2 = st[0][1] + st[1][1]
    B.slide('Renewable Auctions', 'Auctions',
        f"RE Pipeline – {tot_uc:.0f}GW of utility RE is under construction (CEA, Sep'26); developers expect {due2:.0f}GW in FY27–FY28, we expect less than half of that",
        [{'kind': 'stacked', 'title': 'Under-construction Utility RE by CEA Anticipated Year, GW', 'cats': yrs,
          'series': [(t, v[t]) for t in v], 'colors': [AMB, GRN, LB], 'fmt': '0;-0;;', 'totals': True, 'label_series': [],
          'highlight': {'from': 'FY27', 'to': 'FY28', 'label': f"{due2:.0f}GW due in two years"}},
         {'kind': 'hstacked', 'title': 'CEA-tracked Utility RE Projects by Type: Commissioned vs Under Construction, GW', 'cats': [f"{t} ({(ty[t][1]+ty[t][2])/1000:.0f}GW)" for t in ('Wind', 'Hybrid', 'Solar')],
          'series': [('Commissioned', [ty[t][1] / 1000 for t in ('Wind', 'Hybrid', 'Solar')]), ('Under construction', [ty[t][2] / 1000 for t in ('Wind', 'Hybrid', 'Solar')])],
          'colors': [NAVY, AMB], 'fmt': '0.0', 'label_series': ['Commissioned', 'Under construction']}],
        [f"CEA tracks {U['n']} utility projects: {tot_aw:.0f}GW awarded, {tot_cm:.0f}GW already commissioned and {tot_uc:.0f}GW still being built (~{tot_aw-tot_cm-tot_uc:.0f}GW not yet started; solar {ty['Solar'][2]/1000:.0f}GW, hybrid {ty['Hybrid'][2]/1000:.0f}GW, wind {ty['Wind'][2]/1000:.0f}GW)",
         f"Rajasthan and Gujarat hold {top2/1000:.0f}GW ({pct(top2/(tot_uc*1000),0)}) of it – where transmission and land are the binding constraints",
         f"Developer dates are optimistic: we expect ~{built27:.0f}GW of utility solar and wind in FY27E against {due27s:.0f}GW due on developer dates (incl. overdue projects); ~44GW of awards lack signed power sale agreements and developers cite grid delays",
         "Most awards since FY25 are complex tenders (FDRE, RTC, solar+storage) built to deliver firm power"],
        'Source: CEA, MNRE, Ministry of Power, company filings, Avendus Spark Research',
        note="CEA list excludes C&I/open-access projects. Hybrid = solar-wind hybrid / FDRE / RTC (contracted MW). Build rates and oversizing: Power DB 'RE Model' sheet rows 13-30 and 53-69.")


def re_outlook(B):
    rm = D['re_model']
    yrs = fys(27, 30)
    seg = [('Utility ground-mounted', '38', AMB), ('C&I ground-mounted', '39', ORG), ('Rooftop – residential', '40', NAVY), ('Rooftop – C&I', '41', LB), ('KUSUM', '42', GRN)]
    sv = {n: [rm[k][f] / 1000 for f in yrs] for n, k, _ in seg}
    hist = {'FY24': 15.0, 'FY25': 23.8, 'FY26': 44.6}
    sol_add = [(mv(181, f) or 0) / 1000 for f in fys(17, 30)]
    win_add = [(mv(180, f) or 0) / 1000 for f in fys(17, 30)]
    s26, s31 = mv(122, 'FY26') / 1000, mv(122, 'FY30') / 1000; w26, w31 = mv(121, 'FY26') / 1000, mv(121, 'FY30') / 1000
    B.slide('Renewable Auctions', 'Auctions',
        f"RE Outlook – solar from {s26:.0f}GW (FY26) to {s31:.0f}GW and wind from {w26:.0f}GW to {w31:.0f}GW by FY30E; solar additions rise to ~{sol_add[-1]:.0f}GW a year and wind to ~{win_add[-1]:.0f}GW",
        [{'kind': 'stacked', 'title': 'Solar Capacity Additions by Segment, GW', 'cats': [lab(f) for f in yrs],
          'series': [(n, sv[n]) for n, *_ in seg], 'colors': [c for *_, c in seg], 'fmt': '0', 'totals': True, 'label_series': []},
         {'kind': 'bar', 'title': 'Solar and Wind Capacity Additions, GW', 'cats': [lab(f) for f in fys(17, 30)],
          'series': [('Solar', sol_add), ('Wind', win_add)], 'fmt': '0', 'colors': [AMB, LB], 'gap': 40}],
        [f"Utility solar additions rise from {sv['Utility ground-mounted'][0]:.0f}GW in FY27E to {sv['Utility ground-mounted'][-1]:.0f}GW in FY30E as the CEA pipeline and newer awards are built",
         f"Rooftop slows from {sv['Rooftop – residential'][0]:.1f}GW (FY27E, PM Surya Ghar peak) to 5GW a year; C&I ground-mounted holds at 10GW a year and KUSUM tapers",
         f"Wind additions rise from {win_add[-4]:.1f}GW (FY27E) to ~{win_add[-1]:.0f}GW a year as hybrid and FDRE projects are built",
         f"Fleet solar PLF should rise from {pct(mv(202,'FY27'),1)} (FY27E) to ~{pct(mv(202,'FY30'),0)} by FY30E as large utility plants make up most additions; each 1pt of fleet PLF is worth ~{avg2(122,'FY30')*0.01*8.76/1000:.0f}bn units in FY30E"],
        SRC_M, note="Power DB 'RE Model' (CEA pipeline + awards, build rate 29%-50% solar, 27%-35% wind) feeding the demand-supply model rows 121-122, 180-181, 202. FY24-FY26 actual additions from MNRE.")


# ------------------------------------------------------------------ BESS
def _hist(r):
    v = D['bess_hist'][str(r)]
    return [(x or 0) / 1000 for x in v[2:7]]   # FY23, FY24, FY25, FY26, FY27YTD (GWh or GW)


SRC_BESS = 'Source: SECI, NTPC, NHPC, SJVN, State agencies, Ministry of Power, company filings, Avendus Spark Research'


def bess_awards(B):
    cats = ['FY23', 'FY24', 'FY25', 'FY26', "FY27YTD (Dec'26)"]
    sa, sol, hyb, fd, pk, rtc, tot = (_hist(r) for r in (16, 17, 18, 19, 20, 21, 22))
    re_ = [a + b + c + d + e for a, b, c, d, e in zip(sol, hyb, fd, pk, rtc)]
    cen = _hist(100); stt = [t - c for t, c in zip(_hist(116), cen)]
    allt = D['bess_hist']['22'][7] / 1000
    pl = {D['bess_hist'][str(r)][0]: D['bess_hist'][str(r)] for r in range(39, 49)}
    cum = sorted(((k, v[7] / 1000) for k, v in pl.items()), key=lambda kv: -kv[1])[:5]
    y27 = sorted(((k, (v[6] or 0) / 1000) for k, v in pl.items()), key=lambda kv: -kv[1])[:2]
    stl = sorted(((D['bess_hist'][str(r)][0], (D['bess_hist'][str(r)][6] or 0) / 1000) for r in range(101, 116)), key=lambda kv: -kv[1])[:2]
    ops_t = sum(float(o[8] or 0) for o in D['bess_ops'] if o[0] != 'Total') / 1000
    B.slide('Storage', 'Renewables',
        f"BESS Awards – storage awards rose from {tot[1]:.0f}GWh (FY24) to {tot[3]:.0f}GWh in FY26 and {tot[4]:.0f}GWh in FY27 YTD; {allt:.0f}GWh awarded in all, and state tenders now lead",
        [{'kind': 'stacked', 'totals': True, 'title': 'Storage Awarded by Tender Type, GWh', 'cats': cats,
          'series': [('Standalone BESS', sa), ('Solar / hybrid + storage', [a + b for a, b in zip(sol, hyb)]), ('FDRE', fd), ('RTC and peak power', [a + b for a, b in zip(rtc, pk)])],
          'colors': [NAVY, AMB, LB, ORG], 'fmt': '0.0;-0.0;;', 'label_series': []},
         {'kind': 'stacked', 'totals': True, 'title': 'Storage Awarded: Central (Pan-India) vs State Tenders, GWh', 'cats': cats,
          'series': [('Central agencies (SECI, NTPC, NHPC, SJVN)', cen), ('State tenders', stt)], 'colors': [NAVY, LB], 'fmt': '0.0;-0.0;;'}],
        [f"Standalone BESS: {sa[3]:.1f}GWh in FY26 and {sa[4]:.1f}GWh in FY27 YTD; storage inside RE projects (solar+storage, FDRE, RTC, peak) adds {re_[3]:.1f}GWh and {re_[4]:.1f}GWh",
         f"State tenders took {stt[4]/tot[4]*100:.0f}% of FY27 YTD awards (from {stt[3]/tot[3]*100:.0f}% in FY26), led by {stl[0][0]} ({stl[0][1]:.1f}GWh) and {stl[1][0]} ({stl[1][1]:.1f}GWh); a new Rs145bn scheme (Nov-26) funds 30GWh of BESS and 60GWh of pumped storage",
         f"Since FY23, {cum[0][0].upper() if cum[0][0]=='Acme' else cum[0][0]} has won the most ({cum[0][1]:.1f}GWh), followed by {cum[1][0]} ({cum[1][1]:.1f}GWh), {cum[2][0]} ({cum[2][1]:.1f}GWh) and {cum[3][0]} ({cum[3][1]:.1f}GWh); in FY27 YTD, {y27[0][0]} ({y27[0][1]:.1f}GWh) and {y27[1][0]} ({y27[1][1]:.1f}GWh) lead",
         f"{allt:.0f}GWh awarded against {ops_t:.1f}GWh commissioned by Dec-26 – most of the build-out is still ahead"],
        SRC_BESS,
        note="India BESS Database (user file), 'Historical Analysis': MWh by category rows 16-22, player MWh rows 39-50, state MWh rows 100-116 (Pan India = central agencies). FDRE/RTC awards without storage in the tender use the database's ratio (FDRE 2.46 / RTC 4.0 MWh per MW). VGF: Ministry of Power 30GWh (Jun-25); Cabinet 4-Nov-26 Rs14,500cr for 92GWh (30GWh BESS, 60GWh PSP, 2GWh other; FY27-FY31).")


def bess_tariffs(B):
    mw2 = [0.450, 0.293, 0.200, 0.254]; mw4 = [None, 0.441, 0.382, 0.455]
    g2 = [x * 12 / 2 for x in mw2]; g4 = [x * 12 / 4 if x else None for x in mw4]
    lo, hi = min(g2[2:] + g4[2:]), max(g2[2:] + g4[2:])
    B.slide('Storage', 'Renewables',
        f"BESS Tariffs – per GWh of storage, tariffs fell from Rs{g2[0]:.1f}bn a year (FY24) to Rs{lo:.1f}–{hi:.1f}bn; 2-hour and 4-hour systems now cost about the same per GWh",
        [{'kind': 'bar', 'title': 'Standalone BESS Tariff per GWh of Storage, Rs bn/GWh/year (capacity-weighted)', 'cats': ['FY24', 'FY25', 'FY26', 'FY27YTD'],
          'series': [('2-hour systems', g2), ('4-hour systems', g4)], 'fmt': '0.0', 'colors': [NAVY, AMB]}],
        [f"2-hour systems: Rs{g2[0]:.1f}bn per GWh a year in FY24, Rs{g2[2]:.1f}bn in FY26 and Rs{g2[3]:.1f}bn in FY27 YTD",
         f"4-hour systems: Rs{g4[1]:.1f}bn in FY25, Rs{g4[2]:.1f}bn in FY26 and Rs{g4[3]:.1f}bn in FY27 YTD – about the same as 2-hour per GWh, so longer storage now costs little extra",
         f"At Rs{lo:.1f}–{hi:.1f}bn per GWh a year and one cycle a day for ~330 days, stored energy costs ~Rs{lo/0.33:.1f}–{hi/0.33:.1f}/kWh, below the FY27 YTD IEX spread of ~Rs4.9/kWh (non-solar Rs7.05 vs solar hours Rs2.12)",
         "Storage is also built at RE plants: Adani's Khavda BESS (25-year contract) eases curtailment; ACME's lets FDRE projects start supplying"],
        SRC_BESS, layout='1',
        note="Tariffs from Renewable Bids Master col U (capacity-weighted, Rs mn/MW/month: 2h 0.450/0.293/0.200/0.254, 4h -/0.441/0.382/0.455; bare numbers read as Rs lakh/MW/month - to be confirmed). Converted to Rs bn per GWh per year = Rs mn/MW/month x 12 / hours. Cost per kWh = Rs bn/GWh/yr / 330 cycles. IEX: DAM 8MFY27 average. Adani Khavda 25-yr PPA with private player: Adani Green Oct-26 filing.")


def bess_commissioned(B):
    ops = [o for o in D['bess_ops'] if o[0] != 'Total']
    fy = collections.defaultdict(float); dev = collections.defaultdict(float); mw = 0.0
    for o in ops:
        fy[int(o[12])] += float(o[8] or 0) / 1000; dev[o[1] or o[0]] += float(o[8] or 0) / 1000; mw += float(o[10] or 0)
    yrs = [y for y in sorted(fy) if y >= 2024]; cats = [f'FY{y % 100:02d}' if y < 2027 else 'FY27YTD' for y in yrs]
    devs = sorted(dev.items(), key=lambda kv: kv[1])[-10:]
    tot = sum(fy.values()); top2 = dev['Adani Green'] + dev['ACME Solar']
    B.slide('Storage', 'Renewables',
        f"BESS Commissioning – {fy[2027]:.1f}GWh commissioned in FY27 so far, five times FY26's {fy[2026]:.1f}GWh; India now has {tot:.1f}GWh, led by Adani Green and ACME",
        [{'kind': 'bar', 'title': 'BESS Commissioned by Year, GWh', 'cats': cats, 'series': [('Commissioned, GWh', [fy[y] for y in yrs])], 'fmt': '0.0;-0.0;;', 'colors': [NAVY], 'gap': 60},
         {'kind': 'hbar', 'title': 'BESS Commissioned by Developer, GWh (cumulative, Dec-26)', 'cats': [k for k, _ in devs],
          'series': [('Commissioned, GWh', [v for _, v in devs])], 'fmt': '0.0', 'gap': 40}],
        [f"{fy[2027]:.1f}GWh has been commissioned in FY27 to date, including Adani Green's 3.5GWh Khavda block (8-Dec-26), against {fy[2026]:.1f}GWh in FY26; India's total is {tot:.1f}GWh",
         f"Adani Green ({dev['Adani Green']:.1f}GWh, at its Khavda RE park) and ACME ({dev['ACME Solar']:.1f}GWh) hold {top2/tot*100:.0f}% of it; standalone tender projects (Pace Digitek, IndiGrid) are only starting",
         f"Systems average ~{tot*1000/mw:.1f} hours of storage – enough for the evening peak but not for overnight supply",
         "Adani Green targets 50GWh of battery storage in the next five years, more than twice India's total today"],
        'Source: CEA, company disclosures (Reg. 30 filings), Avendus Spark Research',
        note="India BESS Database (user file), 'Operational' sheet incl. Adani Khavda 3,510MWh (8-Dec-26). Adani 50GWh target: Adani Green Q2FY27 results release.")


def bess_outlook(B):
    v = lambda r: D['bess_est2'][str(r)]['vals']
    cols = ['FY24A', 'FY25A', 'FY26A', 'FY27E', 'FY28E', 'FY29E', 'FY30E']
    cats = ['FY24', 'FY25', 'FY26', 'FY27E', 'FY28E', 'FY29E', 'FY30E']
    ind = [v(35)[c] / 1000 for c in cols]; ad = [v(33)[c] / 1000 for c in cols]; oth = [a - b for a, b in zip(ind, ad)]
    add = [v(67)[c] / 1000 for c in cols]
    cea = {r[1][:4]: r for r in D['bess_cea2'] if r[1] and str(r[1]).startswith('FY')}
    c27, c30 = cea['FY27'][3], cea['FY30'][3]
    B.slide('Storage', 'Renewables',
        f"BESS Outlook – from {ind[2]:.1f}GWh (FY26) to {ind[3]:.0f}GWh by FY27E and {ind[6]:.0f}GWh by FY30E, ~{ind[6]/c30*100:.0f}% of CEA's {c30:.0f}GWh requirement for FY30",
        [{'kind': 'stacked', 'title': 'BESS Installed Energy Capacity, GWh (year end)', 'cats': cats,
          'series': [('Tender-linked and merchant', oth), ('Adani Green (own projects)', ad)], 'colors': [NAVY, AMB], 'fmt': '0;-0;;', 'totals': True, 'label_series': [],
          'highlight': {'from': 'FY28E', 'to': 'FY29E', 'label': 'Awards get built'}},
         {'kind': 'bar', 'title': 'BESS Energy Capacity vs CEA Requirement, GWh', 'cats': ['FY27', 'FY30'],
          'series': [('Avendus Spark', [ind[3], ind[6]]), ('CEA (NEP / optimal mix)', [c27, c30])], 'fmt': '0', 'colors': [NAVY, GRY], 'gap': 80}],
        [f"We expect ~{add[4]:.0f}GWh of additions in FY28E and ~{add[5]:.0f}–{add[6]:.0f}GWh a year in FY29E–FY30E as FY26–FY27 awards are built",
         f"Adani Green makes up {ad[6]:.0f}GWh of FY30E (~10GWh a year at Khavda); the other {oth[6]:.0f}GWh comes from awarded tenders and merchant projects",
         f"We are below CEA: {ind[3]/c27*100:.0f}% of the FY27 requirement and {ind[6]/c30*100:.0f}% of FY30 – most projects are 2–4 hour systems, while CEA plans for 4–5 hours",
         "Risk is to the downside: grid connectivity and unsigned agreements have already delayed RE projects, and Adani's future additions depend on its own plans rather than awarded tenders"],
        'Source: CEA (NEP 2022-32, Optimal Generation Mix 2029-30), company filings, Avendus Spark Research',
        note="India BESS Database (user file), 'BESS Estimates' rows 33-35 (installed MWh), 65-67 (additions MWh); CEA requirement from the 'CEA' sheet.")


# ------------------------------------------------------------------ Part 3
def p3_demand(B):
    fl = fys(16, 30); cats = [lab(f) for f in fl]
    en = [mv(6, f) / 1000 for f in fl]; g = [en[i] / en[i - 1] - 1 if i else (mv(15, fl[0]) or None) for i in range(len(en))]
    fl2 = fys(20, 30); c2 = [lab(f) for f in fl2]
    EVE = {'FY20': 182.591, 'FY21': 179.382, 'FY22': 190.417, 'FY23': 201.724, 'FY24': 221.037, 'FY25': 235.679}   # Grid-India day-wise, highest non-solar-hour demand
    sp = [mv(4, f) / 1000 for f in fl2]; ns = [mv(37, f) / 1000 if mv(37, f) else EVE[f] for f in fl2]
    B.slide('Outlook', 'Demand',
        f"Demand Outlook – energy demand grows {pct(mv(15,'FY27'),0)} in FY27E and 7% a year after, reaching {en[-1]:,.0f}bn units by FY30E; the evening peak rises ~{(ns[-1]-ns[c2.index('FY27E')])/3:.0f}GW a year to {ns[-1]:.0f}GW",
        [{'kind': 'barline', 'title': 'Energy Demand (bn units) and YoY Growth', 'cats': cats,
          'series': [('Energy demand, bn units', en), ('YoY growth, %', g, 'line')], 'fmt': '#,##0', 'line_min': -0.3, 'line_max': 0.15,
          'highlight': {'from': 'FY27E', 'to': 'FY30E', 'label': '7% a year'}},
         {'kind': 'line', 'title': 'Peak Demand: Solar Hours vs Non-solar (Evening) Hours, GW', 'cats': c2,
          'series': [('Solar-hour peak', sp), ('Evening peak', ns)], 'fmt': '0', 'colors': [AMB, NAVY], 'clean': True, 'show_vaxis': True, 'vmin': 150}],
        [f"FY27E energy demand of {en[fl.index('FY27')]:,.0f}bn units (+{pct(mv(15,'FY27'),0)}) reflects 8MFY27 actuals: a hot, dry year on a weak FY26 base",
         "Energy and peak demand grow ~7% a year from FY28E – above the 10-year average (~5%) on industry, cooling, data centres and EVs",
         f"The evening peak rises from {ns[c2.index('FY27E')]:.0f}GW (FY27E) to {ns[-1]:.0f}GW (FY30E): ~{ns[-1]-ns[c2.index('FY27E')]:.0f}GW of new demand after sunset",
         f"Every 1pp of extra growth a year from FY28E adds ~{ns[c2.index('FY27E')]*(1.08**3-1.07**3):.0f}GW to the FY30E evening peak – the single biggest swing factor in the balance"],
        'Source: Central Electricity Authority, Grid-India, Avendus Spark Research',
        note="Demand-supply model rows 4, 6, 15, 37. History: CEA energy requirement; non-solar peak from Grid-India day-wise data (from FY20).")


SRC_ORDER = [('Coal & lignite', 116, NAVY), ('Gas', 117, GRY), ('Hydro', 119, LB), ('Nuclear', 120, PUR), ('Wind', 121, GRN), ('Solar', 122, AMB),
             ('Other RE', 123, 'BFBFBF'), ('Pumped storage', 125, '1F4E79'), ('BESS', 126, ORG)]

def p3_capacity(B):
    fl = fys(16, 30); cats = [lab(f) for f in fl]
    tot = lambda f: sum(mv(r, f) or 0 for _, r, _ in SRC_ORDER)
    ad = {n: [((mv(r, f) or 0) - (mv(r, f'FY{int(f[2:])-1:02d}') or 0)) / 1000 for f in FC] for n, r, _ in SRC_ORDER}
    hadd = [sum(float(D['hydro_add'][s].get(f) or 0) for s in ('Central', 'State', 'Private')) for f in FC]
    padd = [sum(float(D['psp_add'][s].get(f) or 0) for s in ('Central', 'State', 'Private')) / 1000 for f in FC]
    ad['Hydro'] = hadd; ad['Pumped storage'] = padd
    nf26 = 1 - (mv(116, 'FY26') + mv(117, 'FY26') + (mv(118, 'FY26') or 0)) / tot('FY26')
    nf31 = 1 - (mv(116, 'FY30') + mv(117, 'FY30') + (mv(118, 'FY30') or 0)) / tot('FY30')
    B.slide('Outlook', 'Capacity',
        f"Capacity Outlook – India's capacity (incl. storage) rises from {tot('FY26')/1000:.0f}GW to {tot('FY30')/1000:.0f}GW by FY30E; solar is {pct(sum(ad['Solar'])/sum(sum(v) for v in ad.values()),0)} of additions and non-fossil reaches {pct(nf31,0)}",
        [{'kind': 'stacked', 'title': 'Installed Capacity by Source incl. Storage, GW (year end)', 'cats': cats,
          'series': [(n, ser(r, fl)) for n, r, _ in SRC_ORDER], 'colors': [c for *_, c in SRC_ORDER], 'fmt': '0', 'totals': True, 'labels': False},
         {'kind': 'stacked', 'title': 'Net Capacity Additions by Source, GW', 'cats': [lab(f) for f in FC],
          'series': [(n, ad[n]) for n, *_ in SRC_ORDER if any(abs(x) > 0.05 for x in ad[n])], 'colors': [c for n, r, c in SRC_ORDER if any(abs(x) > 0.05 for x in ad[n])],
          'fmt': '0;-0;;', 'totals': True, 'label_series': ['Solar', 'BESS', 'Coal & lignite', 'Wind']}],
        [f"Additions run at ~{sum(sum(v) for v in ad.values())/4:.0f}GW a year in FY27E–FY30E (FY26: {(tot('FY26')-tot('FY25'))/1000:.0f}GW, on the same basis incl. storage), led by solar (~{sum(ad['Solar'])/4:.0f}GW a year) and wind (~{sum(ad['Wind'])/4:.0f}GW)",
         f"Firm capacity grows far more slowly: coal +{sum(ad['Coal & lignite']):.0f}GW, hydro +{sum(ad['Hydro']):.0f}GW and nuclear +{sum(ad['Nuclear']):.1f}GW over four years",
         f"Storage is the fastest-growing source: BESS +{sum(ad['BESS']):.0f}GW and pumped storage +{sum(ad['Pumped storage']):.0f}GW, together {pct((sum(ad['BESS'])+sum(ad['Pumped storage']))/sum(sum(v) for v in ad.values()),0)} of additions",
         f"Non-fossil capacity rises from {pct(nf26,0)} (FY26) to {pct(nf31,0)} (FY30E), counting storage"],
        SRC_M, note="Demand-supply model rows 116-126 (pumped storage FY27 onward excludes 3.8GW of older plants counted in hydro). Net additions = change in year-end capacity.")


def p3_evening(B):
    fl = fys(26, 31); cats = [lab(f) for f in fl]
    comp = [('Coal & lignite', 116, 226), ('Gas', 117, 227), ('Hydro', 119, 229), ('Nuclear', 120, 230), ('Wind', 121, 231), ('Other RE', 123, 233)]
    S = {n: [avg2(r, f) * mv(k, f) / 1000 for f in fl] for n, r, k in comp}
    S['Pumped storage + BESS'] = [(avg2(125, f) + avg2(126, f)) / 1000 for f in fl]
    sup = [sum(S[n][i] for n in S) for i in range(len(fl))]
    chk = [mv(38, f) / 1000 for f in fl]
    assert all(abs(a - b) < 1.5 for a, b in zip(sup, chk)), (sup, chk)
    bal = [mv(42, f) / 1000 for f in fl]; dem = [mv(37, f) / 1000 for f in fl]
    cols = [NAVY, GRY, LB, PUR, GRN, 'BFBFBF', ORG]
    B.slide('Outlook', 'Capacity',
        f"Evening Peak Balance – {abs(bal[2]):.1f}GW and {abs(bal[3]):.1f}GW short in FY28E–FY29E as storage arrives late; balanced in FY30E and in surplus from FY31E",
        [{'kind': 'stacked', 'title': 'Supply Available at the Evening Peak by Source, GW', 'cats': cats,
          'series': [(n, S[n]) for n in S], 'colors': cols, 'fmt': '0', 'totals': True, 'label_series': ['Coal & lignite', 'Pumped storage + BESS', 'Wind', 'Hydro']},
         {'kind': 'bar', 'title': 'Evening Peak Balance: Supply less Demand, GW', 'cats': cats,
          'series': [('Surplus / (deficit), GW', bal)], 'fmt': '0.0', 'colors': [NAVY], 'gap': 60,
          'highlight': {'from': 'FY28E', 'to': 'FY29E', 'label': 'Deficit years'}}],
        [f"Evening peak demand rises from {dem[1]:.0f}GW (FY27E) to {dem[-1]:.0f}GW (FY31E); available supply rises from {sup[1]:.0f}GW to {sup[-1]:.0f}GW",
         f"FY28E–FY29E: coal adds only ~5.5GW a year and BESS is still small ({mv(126,'FY28')/1000:.0f}GW in FY28E), so we see a {abs(bal[3]):.0f}–{abs(bal[2]):.0f}GW shortfall – tighter than FY27E ({abs(bal[1]):.1f}GW short)",
         f"FY30E–FY31E: {sum(float(D['coal_add'][s].get(f) or 0) for s in ('Central','State','Private') for f in ('FY30','FY31')):.0f}GW of coal, ~{(mv(125,'FY31')-mv(125,'FY29'))/1000:.0f}GW of pumped storage and ~{(mv(126,'FY31')-mv(126,'FY29'))/1000:.0f}GW of BESS turn the balance to a {bal[-1]:.0f}GW surplus",
         "Assumptions: coal 66–74% available at the evening peak, hydro 57%, wind 47%, gas 50%, nuclear ~72%, storage at full MW; storage arriving a year late keeps FY30E short"],
        'Source: Central Electricity Authority, Grid-India, Avendus Spark Research',
        note="Demand-supply model rows 37, 38, 42 and evening availability factors rows 223-233; capacity = average of opening and closing. Storage counted at 100% of MW.")


def p3_daytime(B):
    fl = fys(26, 30); cats = [lab(f) for f in fl]
    day = [mv(21, f) / 1000 for f in fl]; eve = [mv(42, f) / 1000 for f in fl]
    dd = [mv(4, f) / 1000 for f in fl]; ds = [mv(5, f) / 1000 for f in fl]
    sto = [(mv(125, f) + mv(126, f)) / 1000 for f in fl]
    B.slide('Outlook', 'Capacity',
        f"Peak Balance – solar hours are in surplus every year, but evenings stay tight: {abs(eve[2]):.1f}GW short in FY28E and only {eve[3]:.1f}GW spare in FY29E, before storage brings a surplus from FY30E",
        [{'kind': 'bar', 'title': 'Peak Demand vs Supply Available in Solar Hours, GW', 'cats': cats,
          'series': [('Solar-hour peak demand', dd), ('Supply available', ds)], 'fmt': '0', 'colors': [GRY, AMB]},
         {'kind': 'bar', 'title': 'Peak Balance: Solar Hours vs Evening, GW', 'cats': cats,
          'series': [('Solar hours', day), ('Evening', eve)], 'fmt': '0.0', 'colors': [AMB, NAVY],
          'highlight': {'from': 'FY27E', 'to': 'FY29E', 'label': 'Thin evening margin'}}],
        [f"In solar hours, supply exceeds the peak by {day[1]:.0f}–{max(day):.0f}GW in every year – even after storage charging is taken out",
         f"Evenings swing from {abs(eve[2]):.1f}GW short (FY28E) to {eve[-1]:.0f}GW surplus (FY30E) only because storage grows from {(mv(125,'FY28')+mv(126,'FY28'))/1000:.0f}GW to {(mv(125,'FY30')+mv(126,'FY30'))/1000:.0f}GW (BESS {D['bess_est2']['35']['vals']['FY28E']/1000:.0f}GWh to {D['bess_est2']['35']['vals']['FY30E']/1000:.0f}GWh)",
         "IEX prices show the same gap: in 8MFY27 (DAM, simple average of hourly prices), non-solar hours averaged Rs7.05/kWh against Rs2.12/kWh in solar hours",
         "If storage slips by a year, the evening deficit runs into FY30E; if it comes faster, FY28E–FY29E tightness eases"],
        SRC_M, note="Demand-supply model rows 4, 5, 21 (solar hours) and 37, 38, 42 (evening); storage = rows 125 + 126. Solar-hour supply is net of storage charging.")


def p3_energy(B):
    fl = fys(16, 30); cats = [lab(f) for f in fl]
    G = [('Coal & lignite', 259, NAVY), ('Gas', 260, GRY), ('Hydro', 262, LB), ('Nuclear', 263, PUR), ('Wind', 264, GRN), ('Solar', 265, AMB), ('Other RE', 266, 'BFBFBF')]
    gser = {n: ser(r, fl) for n, r, _ in G}
    fl5 = fys(27, 30)
    bal = [mv(24, f) / 1000 for f in fl5]
    sh = lambda r, f: mv(r, f) / sum(mv(r_, f) for _, r_, _ in G)
    B.slide('Outlook', 'Capacity',
        f"Energy Balance – coal generation holds at ~{mv(259,'FY28')/1e3:,.0f}–{mv(259,'FY30')/1e3:,.0f}bn units while its share falls from {pct(sh(259,'FY26'),0)} (FY26) to {pct(sh(259,'FY30'),0)} (FY30E) as solar output triples; over the year energy is in surplus – the shortage is only at the evening peak",
        [{'kind': 'stacked', 'title': 'Generation by Source, bn units', 'cats': cats,
          'series': [(n, gser[n]) for n, *_ in G], 'colors': [c for *_, c in G], 'fmt': '0', 'totals': True, 'label_series': ['Coal & lignite', 'Solar']}],
        [f"Solar generation rises from {mv(265,'FY26')/1e3:.0f}bn units (FY26) to {mv(265,'FY30')/1e3:.0f}bn units (FY30E) – {pct(sh(265,'FY30'),0)} of India's power",
         f"FY27E–FY28E: coal plants run at ~70% PLF, partly because the weak 2026 monsoon cut hydro output {pct(1-mv(262,'FY27')/mv(262,'FY26'),0)}",
         f"Over the full year generation exceeds energy demand (model) by {bal[0]:.0f}, {bal[1]:.0f}, {bal[2]:.0f} and {bal[3]:.0f}bn units in FY27E–FY30E – solar floods the daytime",
         "In practice coal backs down at midday, so coal volumes in FY29E–FY30E could come in below these levels; what coal must do is be available at sunset"],
        SRC_M, layout='1', note="Demand-supply model rows 24 (energy balance), 196 (coal PLF) and 259-270 (generation).")


def nuclear_roadmap(B):
    N = [x for x in D['nuclear'] if x.get('unit')]
    ours32 = mv(120, 'FY30') / 1000
    yrs_needed = (100 - 22.48) / (2047 - 2032)
    hist_rate = (8.78 - 5.78) / 10
    rows = [['NPCIL', 'Kudankulam 3–6 (Russian VVER)', '4,000', 'Under construction; expected after FY30'],
            ['NPCIL', 'RAPP-8 (700MW PHWR)', '700', 'Under construction; FY28E'],
            ['NPCIL', 'Gorakhpur 1–2, Kaiga 5–6 (fleet-mode PHWR)', '2,800', 'Under construction; mid-2030s'],
            ['ASHVINI (NPCIL 51%, NTPC 49%)', 'Mahi Banswara 1–4 (700MW PHWR)', '2,800', 'Excavation consent for units 1–2; first concrete expected ~Aug-27'],
            ['NTPC (own)', 'Sites in Bihar (Banka), MP (Basai), Odisha (Nabarangpur)', '~30,000 by 2047', 'Feasibility studies done; global consultancy EoI for PWR technology (Aug-26)'],
            ['Private (captive)', '220MW Bharat Small Reactors', '–', 'NPCIL RFP (bids closed Mar-26); six industrial groups responded']]
    B.slide('Nuclear', 'Capacity',
        "Nuclear Roadmap – the government targets 22.5GW by FY32 and 100GW by 2047; NTPC is the new builder, but its plants come only after FY35",
        [{'kind': 'bar', 'title': 'Nuclear Capacity: Today and Plans, GW', 'cats': ['FY26 actual', 'FY30E', 'FY32 – govt plan', '2047 – govt target'],
          'series': [('Capacity, GW', [8.78, ours32, 22.48, 100])], 'fmt': '0.0', 'colors': [NAVY], 'gap': 60},
         {'kind': 'table', 'title': 'Who Is Building India\'s Nuclear Capacity', 'header': ['Builder', 'Projects', 'MW', 'Status'], 'rows': rows}],
        [f"DAE plans 22.5GW by 2031-32 (15.2GW of it PHWRs); we expect only {ours32:.1f}GW by FY30E, as Kudankulam 3–6 and the fleet-mode 700MW units run years behind official dates",
         f"Reaching 100GW by 2047 needs ~{yrs_needed:.0f}GW a year after FY32, against ~{hist_rate:.1f}GW a year added over FY16–FY26",
         "NTPC holds 49% of ASHVINI (Mahi Banswara, 4x700MW) and is planning ~30GW on its own; feasibility studies are done for sites in Bihar, Madhya Pradesh and Odisha",
         "The SHANTI Act (Dec-25) replaces the Atomic Energy Act and the nuclear liability law, allowing private and foreign participation (private equity capped at 49%); NPCIL's 220MW small-reactor RFP drew six industrial groups"],
        'Source: Department of Atomic Energy (PIB), NPCIL, NTPC, AERB, Avendus Spark Research', layout='2stack',
        note="DAE target: PIB (Parliament reply, Jul-2025). NTPC plans and ASHVINI status: company releases and press (Jun-Aug 2026). SHANTI Act 2025 and draft rules (Aug-2026). Our estimate: demand-supply model row 120.")


# ================================================================== Nuclear section (rebuilt 22-Dec-2026)
SRC_NUC = 'Source: DAE, NPCIL, NTPC, CEA, Parliament replies, company filings, media, Avendus Spark Research'

def nuclear_track(B):
    rows = [['Kakrapar-3 (700MW)', 'Dec-15', 'Jan-21', '5', 'Late supply of large domestic equipment (steam generators); suppliers wary of the 2010 liability law; post-Fukushima reviews'],
            ['Kakrapar-4 (700MW)', 'Dec-15', 'Feb-24', '8', 'Same causes; first units of the new 700MW design, built one after the other'],
            ['RAPP-7 (700MW)', 'Dec-16', 'Apr-25', '8', 'Same equipment and liability issues; late financial sanction'],
            ['PFBR (500MW)', '2010', 'Apr-26 (criticality)', '16', 'First-of-a-kind fast breeder: sodium circuit problems and design changes at each stage; post-tsunami redesign; weak procurement (CAG)'],
            ['Kudankulam 3–4 (2GW)', '~2023', 'FY29E–FY30E', '~6', 'Covid, then the Russia-Ukraine war: sanctions, payment and shipping problems for Russian equipment; cost up 73%'],
            ['Gorakhpur 1–2 (1.4GW)', '2025 (unit 1)', 'Beyond FY30E', '~8', 'Little site work in 2014–21 (land, approvals), Covid, and poor soil needing ground improvement before construction']]
    B.slide('Nuclear', 'Capacity',
        "Why Nuclear Runs Late – recent projects slipped 5–16 years on equipment supply, the liability law, new technology and geopolitics",
        [{'kind': 'table', 'title': 'Recent Nuclear Projects: Original vs Actual Date and Why They Slipped', 'header': ['Project', 'Original', 'Actual / latest (grid connection)', 'Years late', 'Why it slipped'],
          'rows': rows, 'widths': [1.5, 0.8, 0.9, 0.6, 4.6], 'font': 9, 'align': [1, 2, 2, 2, 1]},
         {'kind': 'hbar', 'title': 'Years Late vs Original Schedule (expected where not yet complete)', 'cats': ['Gorakhpur 1–2', 'Kudankulam 3–4', 'PFBR', 'RAPP-7', 'Kakrapar-4', 'Kakrapar-3'],
          'series': [('Years late', [8, 6, 16, 8, 8, 5])], 'fmt': '0', 'gap': 40, 'colors': [NAVY]}],
        ["Equipment: late Indian supply of steam generators and other large components held up Kakrapar 3–4 and RAPP-7 for years",
         "Liability: the 2010 liability law made suppliers wary and still leaves Jaitapur (EDF) and Kovvada (Westinghouse) without contracts",
         "New technology: the fast breeder's sodium systems needed repeated design changes; its cost rose from Rs34.9bn to ~Rs81.8bn",
         "Geopolitics and sites: sanctions on Russia disrupted Kudankulam 3–4 supplies and payments; Gorakhpur lost years to land, approvals and soil"],
        SRC_NUC, layout='2stack',
        note="*PFBR: first criticality only (6-Apr-26). Original dates: MoSPI project status report (Jan-Mar 2014). Actual: WNA, PIB. Causes: NPCIL statement (Jul-2016, via WNISR); CAG report on BHAVINI (2015); Parliament reply on PFBR design (2020); S&P Global (Aug-26) and Lok Sabha (Mar-2022) on Kudankulam; WNN and PIB on Gorakhpur. Kudankulam 3-4 original date approximate (construction start 2017, ~6-year build). Detail: Nuclear_Database.xlsx, sheet Nuc_Delays.")


def nuclear_plan(B):
    rows = [['Operating', '24 reactors', '8,780', 'Running (Nov-26)'],
            ['Under construction', 'RAPP-8', '700', "Officially Mar'27"],
            ['', 'PFBR Kalpakkam', '500', 'Criticality Apr-26; completion targeted Dec-26'],
            ['', 'Kudankulam 3–4', '2,000', 'Commissioning work under way; target 2026-27'],
            ['', 'Kudankulam 5–6', '2,000', 'Target 2030'],
            ['', 'Gorakhpur 1–2', '1,400', 'First pour Aug-26; ~6 years to complete'],
            ['Sanctioned', 'Mahi Banswara 1–4', '2,800', 'First unit Nov-32 (NTPC); others six months apart'],
            ['', 'Kaiga 5–6, Gorakhpur 3–4, Chutka 1–2', '4,200', 'Pre-project / early works']]
    B.slide('Nuclear', 'Capacity',
        "Government Nuclear Plan – 22.5GW by FY32 means ~13.7GW in five years: every unit under construction plus all ten sanctioned 700MW units",
        [{'kind': 'bar', 'title': 'Government Plan for 2031-32: Building Blocks, GW', 'cats': ['Operating (Nov-26)', '+ Under construction', '+ Sanctioned', 'Plan, FY32'],
          'series': [('GW', [8.78, 6.6, 7.0, 22.48])], 'fmt': '0.0', 'colors': [NAVY], 'gap': 60},
         {'kind': 'table', 'title': 'What the 22.5GW Plan Is Made Of', 'header': ['Status', 'Units', 'MW', 'Latest official status'], 'rows': rows,
          'widths': [1.3, 2.4, 0.7, 3.4], 'font': 9, 'align': [1, 1, 3, 1]}],
        ["The plan for 2031-32 is today's 8.8GW, plus ~6.6GW under construction (RAPP-8, the fast breeder, Kudankulam 3–6, Gorakhpur 1–2) and ~7GW of sanctioned 700MW fleet-mode units (the listed units add to 22.4GW; DAE's plan figure is 22.5GW)",
         "Delivering it means ~13.7GW in about five years, against ~3GW added in the past decade (FY16–FY26)",
         "The fleet-mode units are the stretch: Mahi Banswara's first unit is scheduled for Nov-32, Gorakhpur 1–2 need ~6 years from their Aug-26 first pour, and Kaiga 5–6, Gorakhpur 3–4 and Chutka 1–2 have yet to start",
         "Beyond FY32, the 100GW target for 2047 rests on NTPC, private players under the SHANTI Act and small reactors"],
        SRC_NUC, layout='2stack',
        note="Plan 22,480MW by 2031-32: PIB (Parliament reply, Jul-2025). Unit status: CEA, PIB/DAE replies (Feb-26 and Aug-26), NTPC Q4FY26 disclosure (Mahi Banswara), World Nuclear News (Gorakhpur). Detail: Nuclear_Database.xlsx, sheets Nuc_Plan and Nuc_Pipeline.")


def nuclear_ntpc(B):
    rows = [['Mahi Banswara (ASHVINI: NPCIL 51%, NTPC 49%)', '4 x 700MW PHWR; Rs420bn', "Excavation consent Mar-26; nuclear island EPC tender (~Rs280bn) Jul-26; first concrete ~Aug-27; first unit Nov-32"],
            ['NTPC Parmanu Urja Nigam (100% NTPC)', 'Own fleet; target 30GW by FY47', 'Feasibility studies done in Bihar, MP and Odisha; global consultancy EoI for PWR technology (Aug-26)'],
            ['Technology partners', 'Large PWRs and SMRs', 'NDAs with Rosatom and EDF (Jan-26) for large PWRs; talks with Holtec on SMRs; evaluating a stake in Clean Core Thorium'],
            ['Private sector', '220MW Bharat Small Reactors', "NPCIL RFP for captive reactors (bids closed Mar-26); SHANTI Act (Dec-25) lets private companies build, own and operate plants"]]
    B.slide('Nuclear', 'Capacity',
        "New Builders – NTPC is the first partner to build with NPCIL (ASHVINI JV, Mahi Banswara 2.8GW) and targets 30GW by FY47; the SHANTI Act opens the door to private players",
        [{'kind': 'table', 'title': "NTPC's Nuclear Plans and the Opening to Private Players", 'header': ['Initiative', 'Scale', 'Status (Dec-26)'], 'rows': rows,
          'widths': [2.2, 1.6, 4.0], 'font': 11, 'max_row': 0.09, 'align': [1, 1, 1]}],
        ["NTPC's first plant is Mahi Banswara (2.8GW, ~Rs420bn) through ASHVINI; power is already tied up with Rajasthan, Gujarat, Chhattisgarh and Andhra Pradesh",
         "The ~Rs280bn nuclear island tender (Jul-26) is the largest ever for India's 700MW reactors – a large order for heavy engineering and EPC firms",
         "NTPC targets 30GW of the national 100GW by FY47 and has set up a separate subsidiary, but its first unit comes in Nov-32: this is a 2030s story",
         "The SHANTI Act (passed Dec-25) ends NPCIL's monopoly on building and running plants; the government keeps the fuel cycle, waste and security"],
        SRC_NUC, layout='1',
        note="NTPC: annual report FY26, Q4FY26 and Aug-26 disclosures (Mahi Banswara milestones, Rs42,000cr cost, customer consents, 30GW by FY47, NPUNL). Tender: Business Standard / ET (15-Jul-26). Partners: Economic Times, Powerline, Outlook Business (Jan-26). BSR RFP: World Nuclear News. SHANTI Act: World Nuclear News, Deccan Herald (Dec-25).")


def nuclear_econ(B):
    data = [('Kakrapar 3–4 (sanctioned)', 16580 / 1400), ('Fleet-mode 10 x 700MW (2017 sanction)', 105000 / 7000),
            ('Mahi Banswara 1–4 (2025)', 42000 / 2800), ('PFBR Kalpakkam (revised)', 8181 / 500), ('Kudankulam 3–4 (sanctioned)', 39849 / 2000)]
    B.slide('Nuclear', 'Capacity',
        "Nuclear Economics – new 700MW reactors cost ~Rs150mn/MW (Russian units ~Rs200mn/MW sanctioned, ~73% higher on latest estimates) vs ~Rs120mn/MW for coal; build time is the bigger constraint",
        [{'kind': 'hbar', 'title': 'Capital Cost of Nuclear Projects, Rs mn per MW', 'cats': [k for k, _ in data][::-1],
          'series': [('Rs mn per MW', [v * 10 for _, v in data][::-1])], 'fmt': '0', 'gap': 50, 'colors': [NAVY]}],
        ["Indigenous 700MW reactors cost ~Rs120–150mn/MW: Kakrapar 3–4 were sanctioned at Rs166bn for 1.4GW and the ten fleet-mode units at Rs1,050bn for 7GW",
         "Mahi Banswara (~Rs420bn for 2.8GW) is in line with the fleet sanction at ~Rs150mn/MW; imported Russian units at Kudankulam cost ~Rs200mn/MW",
         "That is 1.2–1.7x a new coal plant (~Rs120mn/MW), but nuclear runs at 75–85% PLF with little exposure to imported fuel prices",
         "The bigger cost is time: at 10–15 years from approval to power, interest during construction and slippage drive the final tariff"],
        SRC_NUC, layout='1',
        note="Kakrapar 3-4 Rs16,580cr and Kudankulam 3-4 Rs39,849cr sanctioned costs: Parliament reply (Rajya Sabha). Fleet mode Rs1,05,000cr (PIB, Jun-2017). Mahi Banswara Rs42,000cr (NTPC annual report FY26). PFBR revised cost Rs8,181cr (The Wire, Apr-26). New coal Rs120mn/MW: CEA project costs (slide on new coal build). Converted at Rs1cr = Rs10mn.")


# ================================================================== Solar & wind additions (22-Dec-2026)
def re_developers(B):
    dev = [('Adani Green', 20.8, "Sep'26"), ('ReNew', 13.5, "Sep'26"), ('NTPC Green', 11.1, "Sep'26"), ('JSW Energy', 7.4, "Sep'26"),
           ('Tata Power', 7.2, "Sep'26"), ('ACME Solar', 4.9, "Oct'26"), ('Torrent Power', 2.3, "Sep'26")]
    tot = 180.5 + 59.8
    top = sum(v for _, v, _ in dev)
    rows = [[n, f"{v:.1f}", d] for n, v, d in dev] + [['Top 7 together', f"{top:.1f}", f"{top/tot*100:.0f}% of India's {tot:.0f}GW"]]
    B.slide('Solar', 'Renewables',
        f"Who Builds Solar and Wind – the top seven developers own ~{top:.0f}GW, about {top/tot*100:.0f}% of India's {tot:.0f}GW; Adani Green alone runs 20.8GW, mostly at Khavda",
        [{'kind': 'hbar', 'title': 'Operating Solar, Wind and Hybrid Capacity by Developer, GW', 'cats': [n for n, *_ in dev][::-1],
          'series': [('Operating capacity, GW', [v for _, v, _ in dev][::-1])], 'fmt': '0.0', 'gap': 40, 'colors': [AMB]},
         {'kind': 'table', 'title': 'Operating Capacity (latest disclosed)', 'header': ['Developer', 'GW', 'As of'], 'rows': rows,
          'widths': [2.2, 0.8, 1.6], 'font': 9, 'align': [1, 3, 2], 'bold_last': True}],
        ["Adani Green (20.8GW) is the largest by far; 10.8GW of it sits at Khavda in Gujarat, where it plans 30GW by 2029",
         "ReNew (13.5GW) and NTPC Green (11.1GW) follow; NTPC Green crossed 11GW in Sep'26",
         f"The rest of India's {tot:.0f}GW is spread across rooftop (~39GW), KUSUM, C&I/captive plants and many smaller IPPs (Avaada, Greenko, Juniper, Serentica and others)",
         "The large developers are also the large storage builders (Adani 10GWh, ACME 5.2GWh of BESS operating and under construction, Sep'26), as new tenders demand firm power"],
        'Source: Company filings, MNRE, Avendus Spark Research', layout='2side',
        note="Operating capacity: Adani Green Q2FY27 results (20.76GW, Khavda 10.75GW); ReNew Q2FY27 results, SEC Form 6-K 2-Nov-2026 (~5.7GW wind + ~7.8GW solar at 30-Sep-26, excl. 0.1GW BESS and hydro); NTPC Green Reg.30 disclosure 26-Sep-26 (11,059MW); JSW Energy Q2FY27 presentation (wind 3,125 + solar 2,426 + hybrid 1,857MW); Tata Power Q2FY27 presentation (solar 5,846 + wind 1,333MW); ACME Solar Q2FY27 (2,990MW operational + 1,920MW partly commissioned); Torrent Power Q2FY27 (solar 1,137 + wind 921 + hybrid 254MW). India solar 180.5GW + wind 59.8GW (MNRE, 30-Nov-26).")


def re_grid(B):
    rows = [['Rajasthan curtailment', ">4GW of renewable capacity facing curtailment, at up to 51.5%, with developer losses of ~Rs2.5bn", 'Business India (Mar-26)'],
            ['Temporary connectivity', '~33% of 54.8GW of recently commissioned RE runs on temporary grid access (May-26), curtailed 50-60% in solar hours; only 12% of TBCB transmission projects were on time (median delay >10 months)', 'ICRA (Jul-26)'],
            ['Adani Green', "5.1GW of SECI-contracted capacity selling in the open market pending long-term access to the ISTS", 'Adani Green Q2FY27 results'],
            ['NHPC', "700MW of its 1GW CPSU solar programme pushed to Jan-27 and Nov-27 on connectivity issues", 'NHPC Q2FY27 filings'],
            ['Unsigned PSAs', '~44GW of RE awarded by central agencies (Apr-23 to Sep-25) still without signed power sale agreements', 'Ministry of Power (Rajya Sabha reply)'],
            ['New lines', "Two new corridors (Khetri-Narela, Bhadla II-Sikar II) added only ~2GW of usable margin vs ~8GW design; a 765kV system for ~20GW of Rajasthan RE was completed in Sep-26", 'Business India (Mar-26); MVApulse (Oct-26)']]
    B.slide('Solar', 'Renewables',
        "Grid Is the Bottleneck – plants are being built faster than the lines to carry their power: over 4GW in Rajasthan faces curtailment and a third of new RE runs on temporary grid access",
        [{'kind': 'table', 'title': 'Evidence of the Transmission Constraint (2026)', 'header': ['Issue', 'What is happening', 'Source'], 'rows': rows,
          'widths': [1.5, 4.6, 1.9], 'font': 11, 'align': [1, 1, 1]}],
        ["Rajasthan has more commissioned solar than the grid can evacuate at midday, so plants are told to back down – lost output that never shows up in generation data",
         "A third of recently commissioned RE has only temporary grid access, and the transmission lines meant to serve it run a median 10+ months late (ICRA)",
         "Contracted capacity is not always deliverable: Adani Green sells 5.1GW of SECI-contracted power in the open market until long-term transmission access lets the PPAs start – a timing gap, not merchant capacity",
         "Batteries at the plant help: Adani Green says its Khavda BESS is easing curtailment by shifting midday output into the evening"],
        'Source: ICRA, Ministry of Power, company filings, Business India, Avendus Spark Research', layout='1',
        note="Business India 'When the grid chokes the green surge' 4-Mar-26 (>4GW facing curtailment, 51.5%, ~Rs250cr losses; Khetri-Narela + Bhadla II-Sikar II ~2,000MW usable vs ~8,000MW design); ICRA via PV magazine India 8-Jul-26 (33% of 54.8GW on T-GNA as of May-26; 12% of TBCB transmission projects on time, median delay >10 months); Adani Green Q2FY27 results note 3; NHPC Q2FY27 earnings call (CPSU 600MW Gujarat Nov-27, 100MW AP Jan-27, connectivity); Ministry of Power Rajya Sabha reply (43,922MW awaiting PSAs, via PSU Watch); MVApulse 12-Oct-26 (POWERGRID Rajasthan 765/400kV system for 20GW, completed 22-Sep-26, notified 11-Oct-26; single trade-press source).")


def wind_wtg(B):
    B.slide('Wind', 'Renewables',
        "Wind Turbine Supply – India can make ~24GW of turbines a year against ~6GW of installations; Suzlon (6GW) and Inox (4.4GW) hold order books of ~1.7 years of today's market",
        [{'kind': 'bar', 'title': 'Wind Turbine Manufacturing Capacity vs Installations, GW', 'cats': ['Domestic WTG manufacturing capacity (per year)', 'Wind added FY26', 'Wind added 8MFY27'],
          'series': [('GW', [24.0, 6.1, 3.7])], 'fmt': '0.0', 'colors': [NAVY], 'gap': 60},
         {'kind': 'bar', 'title': 'Order Book of the Two Largest Indian Turbine Makers, GW', 'cats': ['Suzlon (Q2FY27)', 'Inox Wind (Jul-26)'],
          'series': [('Order book, GW', [6.0, 4.4])], 'fmt': '0.0', 'colors': [LB], 'gap': 80}],
        ["India can make ~24GW of turbines a year (Suzlon ~4.5GW, Inox Wind ~2.5GW), about four times FY26's record ~6GW of installations – turbines are not the constraint",
         "Suzlon has a 6GW+ order book (78% from PSU and C&I customers) and delivered a record 710MW in Q2FY27; Inox Wind has ~4.4GW of orders",
         "Turbines are getting bigger – Suzlon's 5MW S175 and Inox's 4.45MW platform – lifting output per site and lowering cost per unit",
         "MNRE's ALMM for wind (Jul-25) requires blades, towers, gearboxes, generators and special bearings from listed makers after a grace period; Envision, Adani and Suzlon commissioned the most wind in FY26"],
        'Source: Company filings, PIB, MNRE, Avendus Spark Research',
        note="Domestic manufacturing capacity ~24GW/year: PIB (cited in Inox Wind annual report FY26). FY26 additions 6.05GW (MNRE). Suzlon: Q2FY27 results release (6+GW order book, 710MW deliveries, PSU+C&I 78%), Nov-26 Thoothukudi blade plant release (S175/5MW). Inox Wind: annual report FY26 (4.4GW order book Jul-26, 2.5GW capacity, 4.45MW platform). Binding constraints: Inox Wind annual report FY26 (grid connectivity, transmission, RoW, land). Suzlon capacity ~4.5GW: Suzlon annual report FY26 / Q1FY27 presentation. ALMM (Wind) and ALMM (Wind Turbine Components): MNRE amendment 31-Jul-25 (blades, towers, gearboxes, generators, special bearings; ~75-80% domestic sourcing) - Inox Wind Q3FY26 presentation; Energetica India. Top three OEMs by FY26 commissioning: JMK Research FY2026 report card (no shares published).")


# ================================================================== Wind deep-dive (22-Dec-2026, from Sep-2023 deck gap review; India only)
NIWE150 = [('Rajasthan', 284.25), ('Gujarat', 180.79), ('Maharashtra', 173.86), ('Karnataka', 169.25), ('Andhra Pradesh', 123.33),
           ('Tamil Nadu', 95.11), ('Madhya Pradesh', 55.37), ('Telangana', 54.75)]
NIWE150_TOT = 1163.86


def wind_potential(B):
    import csv
    st = {r['State']: float(r['Wind']) / 1000 for r in csv.DictReader(open('/home/user/Power/builder/statewise_RE_2026-11.csv'))}
    inst = [st.get(n, 0) for n, _ in NIWE150]; pot = [p for _, p in NIWE150]
    tap = [i / p for i, p in zip(inst, pot)]; tot_i = st['Total (MW)']
    order = sorted(range(len(NIWE150)), key=lambda i: -tap[i])
    B.slide('Wind', 'Renewables',
        f"Wind Potential – India has tapped only ~{tot_i/NIWE150_TOT*100:.0f}% of its {NIWE150_TOT:,.0f}GW onshore wind potential; Tamil Nadu and Gujarat are ~10–13% used, Rajasthan – the largest resource – only ~2%",
        [{'kind': 'bar', 'title': "Wind Potential at 150m Hub Height vs Installed Capacity (Nov'26), GW", 'cats': [n for n, _ in NIWE150],
          'series': [('Potential (NIWE, 150m)', pot), ('Installed', inst)], 'fmt': '0', 'colors': [GRY, LB]},
         {'kind': 'bar', 'title': 'Share of Wind Potential Already Installed, %', 'cats': [NIWE150[i][0] for i in order],
          'series': [('Installed / potential', [tap[i] for i in order])], 'fmt': '0.0%', 'colors': [NAVY], 'gap': 60}],
        [f"NIWE puts India's onshore wind potential at {NIWE150_TOT:,.0f}GW at 150m hub height (696GW at 120m); {tot_i:.1f}GW is installed, about {tot_i/NIWE150_TOT*100:.0f}%",
         f"Eight states hold ~98% of the potential; Tamil Nadu ({tap[5]*100:.0f}% used) and Gujarat ({tap[1]*100:.0f}%) are the most developed",
         f"Rajasthan has the largest potential ({pot[0]:.0f}GW) but only {inst[0]:.1f}GW installed ({tap[0]*100:.0f}%); Maharashtra, Andhra Pradesh and Telangana are also largely untapped",
         "Taller towers and bigger rotors raise the usable resource – potential rises ~70% from 120m to 150m hub height – so land and evacuation, not wind, limit growth"],
        'Source: NIWE, MNRE, Avendus Spark Research',
        note="Potential: NIWE 150m wind potential report (maps.niwe.res.in/media/150m-report.pdf), as stated in PIB factsheet 'Wind energy' (id 151197) and Inox Green annual report FY25: Rajasthan 284.25, Gujarat 180.79, Maharashtra 173.86, Karnataka 169.25, Andhra Pradesh 123.33, Tamil Nadu 95.11, Madhya Pradesh 55.37, Telangana 54.75GW; India 1,163.86GW (120m: 695.5GW). Installed: MNRE state-wise installed capacity as on 30.11.2026 (builder/statewise_RE_2026-11.csv).")


def wind_demand(B, RB):
    from collections import defaultdict
    yrs = list(range(2019, 2028)); cats = [RB.lab(y) for y in yrs]
    plain = defaultdict(float); cx = defaultdict(float)
    for r in RB.ROWS:
        if r['fy'] is None: continue
        if r['ctype'] == 'Wind': plain[r['fy']] += r['mw'] / 1000
        elif r['ctype'] in ('Hybrid', 'Hybrid + ESS', 'FDRE', 'RTC', 'Peak Power Supply'): cx[r['fy']] += r['mw'] / 1000
    pw = [plain[y] for y in yrs]; ew = [0.3 * cx[y] for y in yrs]; tw = [a + b for a, b in zip(pw, ew)]
    s, t = RB.share(lambda r: r['ctype'] == 'Wind', tuple(range(2021, 2028)))
    NM = {'Jsw Energy': 'JSW Energy', 'Sjvn': 'SJVN', 'Nlc': 'NLC', 'Kpi Green Energy': 'KPI Green', 'Renew': 'ReNew'}
    top = [(NM.get(k, k), v / 1000) for k, v in s if k not in ('Others', 'Unattributed')][:8]
    i24, i25, i26, i27 = (yrs.index(y) for y in (2024, 2025, 2026, 2027))
    B.slide('Wind', 'Renewables',
        f"Wind Demand – counting the wind inside hybrid, FDRE and RTC awards, we estimate ~{tw[i25]:.0f}GW of wind was awarded in FY25 and ~{tw[i27]:.0f}GW in 8MFY27, well above plain wind auctions",
        [{'kind': 'stacked', 'totals': True, 'title': 'Wind Awarded: Plain Wind Auctions + Estimated Wind inside Hybrid / FDRE / RTC Awards, GW', 'cats': cats,
          'series': [('Plain wind auctions', pw), ('Wind inside hybrid / FDRE / RTC (estimated)', ew)], 'colors': [LB, NAVY], 'fmt': '0.0;-0.0;;'},
         {'kind': 'hbar', 'title': f'Top Developers in Plain Wind Auctions, FY21–8MFY27, GW (total {t/1000:.1f}GW)', 'cats': [k for k, _ in top][::-1],
          'series': [('GW won', [v for _, v in top][::-1])], 'fmt': '0.0', 'gap': 40, 'colors': [LB]}],
        [f"Since FY20, plain wind auctions have stayed at ~1–4GW a year ({pw[i26]:.1f}GW in FY26, {pw[i27]:.1f}GW in 8MFY27)",
         f"Most new wind now comes inside hybrid, FDRE and RTC awards: we estimate ~{ew[i24]:.1f}GW in FY24 and ~{ew[i25]:.1f}GW in FY25, when those tenders peaked, and ~{ew[i27]:.1f}GW in 8MFY27",
         f"JSW Energy has won the most plain wind capacity since FY21 ({top[0][1]:.1f}GW, ~{top[0][1]*1000/t*100:.0f}%); the rest is spread across many developers",
         "These awards feed installations two to three years later – the FY24–FY25 awarding peak is what supports higher wind additions in FY28E–FY30E"],
        'Source: SECI, NTPC, NHPC, SJVN, State agencies, Avendus Spark Research',
        note="Renewable Bids Master (won bids, FY of LoA). Wind inside hybrid/FDRE/RTC/peak awards = 0.3 x contracted MW, the wind ratio used in the Power DB 'RE Model' (row 55); tenders do not state the wind share. Developer share: plain wind ('Wind' complex type) only.")


# ================================================================== Part 3 in the user's Dec-25 format (pages 15-17), 22-Dec-2026
def _nsp(f):
    """non-solar peak demand and available evening supply (GW); history before FY24 = all-day peak (CEA)."""
    if int(f[2:]) >= 24:
        return mv(37, f) / 1000, mv(38, f) / 1000
    return mv(4, f) / 1000, mv(5, f) / 1000


def _defpct(d, a): return (d - a) / d   # positive = shortage, negative = surplus


def p3_base(B):
    gl = fys(8, 30); dl = fys(6, 30)
    g = [mv(13, f) for f in gl]
    nd = [_nsp(f) for f in dl]
    dem = [d for d, _ in nd]; met = [min(d, a) for d, a in nd]; dfc = [_defpct(d, a) for d, a in nd]
    bl = fys(25, 30)
    e = {f: _defpct(*_nsp(f)) for f in FC}
    eg = {f: (mv(38, f) - mv(37, f)) / 1000 for f in FC}
    B.slide('Outlook', 'Demand Supply',
        f"India Power Demand Supply FY27–30E (base case) – after a ~10% jump in FY27E, we expect peak demand to grow ~7% a year; evenings stay short by ~1% in FY27E–FY28E before storage brings a surplus from FY29E",
        [{'kind': 'line', 'title': 'Peak Demand Growth, %', 'cats': [lab(f) for f in gl], 'series': [('Peak demand growth', g)], 'fmt': '0%', 'colors': [NAVY], 'labels': False, 'show_vaxis': True},
         {'kind': 'bar', 'title': 'India Peak Demand, GW', 'cats': [lab(f) for f in bl],
          'series': [('Solar hours', [mv(4, f) / 1000 for f in bl]), ('Non-solar hours', [mv(37, f) / 1000 for f in bl])], 'fmt': '0', 'colors': [NAVY, LB]},
         {'kind': 'barline', 'title': 'India – Peak Demand during Non-Solar Hours (all-day peak before FY24), GW; Deficit, %', 'cats': [lab(f) for f in dl],
          'series': [('Peak demand, GW', dem), ('Peak demand met, GW', met), ('Deficit (+) / surplus (–), % (RHS)', dfc, 'line')],
          'fmt': '0;-0;;', 'colors': [NAVY, LB, AMB], 'line_fmt': '0%', 'line_min': -0.6, 'line_max': 0.2, 'labels': False}],
        [f"Peak demand rose ~{mv(13,'FY27')*100:.0f}% in FY27E (271GW in May'26) in a hot, dry year; from FY28E we expect ~7% a year, above the 10-year average of ~{mv(17,'FY26')*100:.0f}%",
         f"The evening (non-solar) peak rises from {mv(37,'FY27')/1000:.0f}GW (FY27E) to {mv(37,'FY30')/1000:.0f}GW (FY30E), while evening supply grows from {mv(38,'FY27')/1000:.0f}GW to {mv(38,'FY30')/1000:.0f}GW",
         f"Evening shortfall of {abs(eg['FY27']):.1f}GW ({e['FY27']*100:.1f}%) in FY27E and {abs(eg['FY28']):.1f}GW ({e['FY28']*100:.1f}%) in FY28E; surplus of {eg['FY29']:.1f}GW in FY29E and {eg['FY30']:.0f}GW in FY30E as storage arrives",
         "Solar hours are in surplus every year – the constraint is only after sunset"],
        'Source: Central Electricity Authority, Grid-India, Avendus Spark Research', layout='top2b1',
        note="Demand-supply model (user file) rows 13 (peak growth), 4 (solar-hour peak), 37/38 (non-solar peak demand / evening supply available), 42 (balance). History before FY24 = all-day peak demand and peak met (CEA, rows 4-5). Peak demand met = lower of demand and evening supply; deficit % = (demand - supply) / demand, negative = surplus.")


def p3_table(B):
    cols = fys(25, 30)
    pc = lambda x: f"{x*100:.0f}%" if x is not None else ''
    gw = lambda x: f"{x/1000:,.0f}" if x is not None else ''
    rows, bold, fill = [], [], {}
    def sec(t): fill[len(rows)] = 'ADC1D6'; bold.append(len(rows)); rows.append([t] + [''] * len(cols))
    rows.append(['Peak demand – non-solar hours, GW'] + [gw(mv(37, f)) for f in cols]); bold.append(0)
    rows.append(['YoY growth, %'] + [pc((mv(37, f) / mv(37, f'FY{int(f[2:])-1:02d}') - 1)) if mv(37, f'FY{int(f[2:])-1:02d}') else '' for f in cols])
    sec('Installed capacity (year end), GW')
    cap = [('Coal + lignite', 116), ('Gas', 117), ('Hydro', 119), ('Wind', 121), ('Solar', 122), ('Nuclear', 120), ('Pumped storage', 125), ('BESS', 126)]
    for n, r in cap: rows.append([n] + [gw(mv(r, f)) for f in cols])
    sec('Capacity available at the evening peak, GW (availability, FY25–FY30E)')
    eff = [('Coal + lignite', 116, 226), ('Gas', 117, 227), ('Hydro', 119, 229), ('Wind', 121, 231), ('Nuclear', 120, 230)]
    rng = lambda k: (lambda v: f"{min(v)*100:.0f}%" if round(min(v)*100) == round(max(v)*100) else f"{min(v)*100:.0f}–{max(v)*100:.0f}%")([mv(k, f) for f in cols])
    effsum = {f: 0.0 for f in cols}
    for n, r, k in eff:
        rows.append([f"{n} ({rng(k)})"] + [f"{avg2(r, f)*mv(k, f)/1000:,.0f}" for f in cols])
        for f in cols: effsum[f] += avg2(r, f) * mv(k, f) / 1000
    rows.append(['Pumped storage + BESS'] + [f"{(avg2(125, f)+avg2(126, f))/1000:,.0f}" for f in cols])
    for f in cols: effsum[f] += (avg2(125, f) + avg2(126, f)) / 1000
    rows.append(['Others (small hydro, bio-power, imports)'] + [f"{mv(38, f)/1000 - effsum[f]:,.0f}" for f in cols])
    rows.append(['Evening supply available, GW'] + [gw(mv(38, f)) for f in cols]); bold.append(len(rows) - 1)
    rows.append(['Evening balance, GW (negative = shortfall)'] + [f"{mv(42, f)/1000:,.1f}" for f in cols]); bold.append(len(rows) - 1)
    rows.append(['Balance, % of demand'] + [f"{mv(42, f)/mv(37, f)*100:.1f}%" for f in cols])
    B.slide('Outlook', 'Demand Supply',
        "India Power Demand Supply Model – Base Case, Non-Solar Hours: coal must stay ~71–74% available at the evening peak, and storage decides whether evenings balance",
        [{'kind': 'table', 'title': '', 'header': ['GW / %'] + [lab(f) for f in cols], 'rows': rows, 'widths': [3.4] + [1] * len(cols), 'font': 9,
          'align': [1] + [3] * len(cols), 'bold_rows': bold, 'fill_rows': fill}],
        [f"Coal is ~{avg2(116,'FY28')*mv(226,'FY28')/mv(38,'FY28')*100:.0f}% of the capacity available at the evening peak in FY28E (its share of actual peak generation is higher, ~75% in summer 2026); each 1pt of coal availability is worth ~{avg2(116,'FY28')/100000:.1f}GW",
         f"Storage (pumped storage + BESS) rises from {(avg2(125,'FY27')+avg2(126,'FY27'))/1000:.0f}GW to {(avg2(125,'FY30')+avg2(126,'FY30'))/1000:.0f}GW of evening supply by FY30E – the swing factor in the balance",
         "Solar adds nothing at the evening peak; wind and hydro contribute at their usual evening levels. Capacity at the peak is the average installed during the year, not year-end"],
        'Source: Central Electricity Authority, Grid-India, Avendus Spark Research', layout='1',
        note="Demand-supply model (user file): capacity rows 116-126, evening factors rows 223-233, evening supply row 38, balance row 42. Effective capacity = average of opening and closing capacity x evening factor (model method); storage at 100% of MW.")


def p3_scen(B):
    gl = fys(8, 30); dl = fys(16, 30)
    base27 = mv(37, 'FY27') / 1000
    out = {}
    for name, g in (('Bull', 0.08), ('Bear', 0.06)):
        dem, met, dfc, gr = [], [], [], []
        for f in gl: gr.append(mv(13, f) if int(f[2:]) <= 27 else g)
        for f in dl:
            d, a = _nsp(f)
            if int(f[2:]) >= 28: d = base27 * (1 + g) ** (int(f[2:]) - 27)
            dem.append(d); met.append(min(d, a)); dfc.append(_defpct(d, a))
        out[name] = (gr, dem, met, dfc)
    bd, bed = out['Bull'][3], out['Bear'][3]
    i = {f: dl.index(f) for f in ('FY28', 'FY29', 'FY30')}
    def charts(name, g, col):
        gr, dem, met, dfc = out[name]
        return [{'kind': 'line', 'title': f'{name} case – peak demand growth ~{g}% a year from FY28E', 'cats': [lab(f) for f in gl], 'series': [('Peak demand growth', gr)], 'fmt': '0%', 'colors': [col], 'labels': False, 'show_vaxis': True},
                {'kind': 'barline', 'title': f'{name} case – non-solar peak vs supply, GW; deficit, %', 'cats': [lab(f) for f in dl],
                 'series': [('Peak demand, GW', dem), ('Peak demand met, GW', met), ('Deficit (+) / surplus (–), % (RHS)', dfc, 'line')], 'fmt': '0;-0;;', 'colors': [NAVY, LB, AMB],
                 'line_fmt': '0%', 'line_min': -0.3, 'line_max': 0.15, 'labels': False}]
    B.slide('Outlook', 'Demand Supply',
        f"Demand Supply FY28–30E – Bull and Bear Case: at ~8% growth evenings stay short through FY29E; at ~6% they swing to a {abs(bed[i['FY30']])*100:.0f}% surplus by FY30E",
        charts('Bull', 8, GRN) + charts('Bear', 6, RED),
        [f"Bull case (~8% a year from FY28E): evening shortfall of {bd[i['FY28']]*100:.1f}% in FY28E and {bd[i['FY29']]*100:.1f}% in FY29E – positive for merchant and conventional (coal, gas, hydro, nuclear) capacity",
         f"Base case (~7%): shortfall of ~1.4% in FY28E, surplus from FY29E",
         f"Bear case (~6%): shortfall of only {bed[i['FY28']]*100:.1f}% in FY28E, then surplus of {abs(bed[i['FY29']])*100:.1f}% in FY29E and {abs(bed[i['FY30']])*100:.1f}% in FY30E – negative for thermal and merchant players",
         "Supply is held at the base case in all three; only demand growth from FY28E changes"],
        'Source: Central Electricity Authority, Grid-India, Avendus Spark Research', layout='4grid',
        note="Scenarios: non-solar peak demand from FY28E = FY27E base (row 37) x (1+g)^n with g = 8% (bull) / 6% (bear); evening supply = base case row 38. History before FY24 = all-day peak and peak met (CEA).")


# ================================================================== Rebuilds in the user's Dec-25 deck formats (p18, p25, p26, p21, p19, p32) – 22-Dec-2026
COMPANY_TGT = [  # FY27 target vs achieved, from company filings (H1FY27 = Apr-Sep 2026)
    ('NTPC Group', 'All segments (revised from 9.5GW)', 8000, 2398, 'H1FY27', 'NTPC Q2FY27 earnings call'),
    ('Adani Green', 'RE, excl. BESS/PSP', 5000, 1469, 'H1FY27', 'AGEL Q1/Q2FY27 results (19,294 to 20,763MW)'),
    ('JSW Energy', 'RE', 3000, 1400, 'H1FY27', 'JSW Energy Q2FY27 presentation'),
    ('Tata Power', 'Utility RE', 2500, 645, 'H1FY27', 'Tata Power Q2FY27 results'),
    ('NHPC', 'Hydro (Subansiri, Kiru, Rangit)', 1744, 500, "Oct'26", 'NHPC Q2FY27 earnings call'),
    ('Torrent Power', 'RE (1.0-1.2GW guided)', 1100, 300, 'H1FY27', 'Torrent Power Q2FY27 earnings call'),
]


def cap_additions(B):
    fl = fys(10, 30)
    grp = [('Thermal', (175, 176, 177), NAVY), ('Hydro', (178,), LB), ('Nuclear', (179,), PUR), ('Wind', (180,), GRN), ('Solar', (181,), AMB),
           ('Other RE', (182,), 'BFBFBF'), ('Pumped storage', (184,), '1F4E79'), ('BESS', (185,), ORG)]
    ser = [(n, [sum((mv(r, f) or 0) for r in rs) / 1000 for f in fl]) for n, rs, _ in grp]
    rows = [[c, s, f"{t:,.0f}", f"{a:,.0f}", f"{a/t*100:.0f}%", per] for c, s, t, a, per, _ in COMPANY_TGT]
    tt = sum(x[2] for x in COMPANY_TGT)
    ta = sum(x[3] for x in COMPANY_TGT)
    rows.append(['Total (6 companies)', '', f"{tt:,.0f}", f"{ta:,.0f}", f"{ta/tt*100:.0f}%", ''])
    B.slide('Outlook', 'Capacity',
        f"India Power Capacity Additions – a record {sum(s[1][fl.index('FY26')] for s in ser):.0f}GW in FY26 and ~{sum(s[1][fl.index('FY27')] for s in ser):.0f}GW expected in FY27E; large developers are well behind their FY27 targets at the half-year mark",
        [{'kind': 'stacked', 'totals': True, 'title': 'Net Capacity Additions by Source, GW', 'cats': [lab(f) for f in fl],
          'series': ser, 'colors': [c for *_, c in grp], 'fmt': '0;-0;;', 'label_series': ['Solar', 'Thermal']},
         {'kind': 'table', 'title': 'FY27 Capacity Addition: Company Target vs Achieved (MW)', 'header': ['Company', 'Segment', 'FY27 target', 'Achieved', '% done', 'Till'],
          'rows': rows, 'widths': [1.5, 2.4, 0.9, 0.9, 0.7, 0.8], 'font': 8, 'align': [1, 1, 3, 3, 3, 2], 'bold_last': True}],
        [f"FY27E: coal ~5.9GW gross (thermal ~4.6GW net of retirements and gas), solar ~49GW, wind ~5.6GW, BESS ~{D['bess_est2']['35']['vals']['FY27E']/1000 - D['bess_est2']['35']['vals']['FY26A']/1000:.0f}GWh",
         "Achieved in 8MFY27 (to Nov'26): coal 3.7GW and hydro 0.9GW commissioned; solar 30.3GW and wind 3.7GW",
         f"Six large developers had done ~{ta/tt*100:.0f}% of their FY27 targets by mid-year; NTPC has already cut its group target from 9.5GW to ~8GW on transmission delays at Khavda",
         "Most companies expect a back-ended year as evacuation lines come up in Q3–Q4"],
        'Source: Central Electricity Authority, MNRE, company filings, Avendus Spark Research', layout='2stack',
        note="Chart: demand-supply model rows 175-185 (history CEA; FY27E-FY30E model). Company targets/actuals: " + '; '.join(f"{c}: {src}" for c, *_, src in COMPANY_TGT) + ". Torrent target shown at the 1.1GW mid-point of 1.0-1.2GW; Torrent and Tata actuals are RE only. SJVN not shown (no FY27 target in its filings). India YTD: CEA installed capacity Oct-26 (coal 227.8 to 231.8GW, hydro 51.4 to 52.3GW); MNRE 30-Nov-26 (solar, wind).")


def _award_series():
    T = RB.TYPE
    hy = list(range(2017, 2028))
    cmpx = ['Hybrid', 'Hybrid + ESS', 'FDRE', 'RTC', 'Peak Power Supply', 'Solar + ESS']
    sol = [T['Solar'].get(y, 0) / 1000 for y in hy]; wnd = [T['Wind'].get(y, 0) / 1000 for y in hy]
    cx = [sum(T[k].get(y, 0) for k in cmpx) / 1000 for y in hy]
    st = [T['Standalone ESS'].get(y, 0) / 1000 for y in hy]
    bh = D['bess_hist']; sa_sh = sum(bh['6'][4:7]) / sum(bh['12'][4:7])   # standalone share of storage MW awarded, FY25-FY27YTD
    cats = [RB.lab(y) for y in hy]
    est = D['bess_est2']['72']['vals']
    e_sol, e_cx, e_wnd = [4.5, 5, 5, 5], [15, 20, 25, 30], [2, 2.5, 3, 2.5]
    e_st = [est[k] * sa_sh for k in ('FY27E', 'FY28E', 'FY29E', 'FY30E')]
    return cats + ['FY27E', 'FY28E', 'FY29E', 'FY30E'], sol + e_sol, wnd + e_wnd, cx + e_cx, st + e_st, len(hy)


def re_award(B):
    cats, sol, wnd, cx, st, nh = _award_series()
    tot = [a + b + c + d for a, b, c, d in zip(sol, wnd, cx, st)]
    devs = [('NTPC', 'Ntpc'), ('JSW Energy', 'Jsw Energy'), ('Torrent', 'Torrent Power'), ('Tata Power', 'Tata Power'), ('Adani', 'Adani'), ('ACME', 'Acme'), ('ReNew', 'Renew')]
    yrs = [2023, 2024, 2025, 2026, 2027]
    def mw(code, ys):
        return sum(r['mw'] for r in RB.ROWS if r['fy'] in ys and r['ctype'] != 'Standalone ESS' and r['co'].lower() == code.lower()) / 1000
    def tt(ys): return sum(r['mw'] for r in RB.ROWS if r['fy'] in ys and r['ctype'] != 'Standalone ESS') / 1000
    hdr = ['Developer'] + [x for y in yrs for x in (RB.lab(y), '%')] + ['FY23–8MFY27', '%']
    rows = []
    for nm, code in devs:
        r = [nm]
        for y in yrs:
            g = mw(code, (y,)); t_ = tt((y,)); r += [f"{g:.1f}", f"{g/t_*100:.0f}%" if t_ else '']
        g = mw(code, tuple(yrs)); t_ = tt(tuple(yrs)); r += [f"{g:.1f}", f"{g/t_*100:.0f}%"]
        rows.append(r)
    rows.append(['Total'] + [x for y in yrs for x in (f"{tt((y,)):.1f}", '100%')] + [f"{tt(tuple(yrs)):.1f}", '100%'])
    i26, i27 = cats.index('FY26'), cats.index('8MFY27')
    B.slide('Renewable Auctions', 'Auctions',
        f"RE Awarding – awards fell from ~{max(tot[:nh]):.0f}GW (FY24) to {tot[i26]:.0f}GW in FY26 and {tot[i27]:.0f}GW in 8MFY27 as ~44GW of earlier awards wait for signed PSAs; we expect ~{tot[nh]:.0f}–{tot[-1]:.0f}GW a year to FY30E, mostly complex and storage",
        [{'kind': 'stacked', 'totals': True, 'title': 'Renewable Capacity Awarded, GW', 'cats': cats,
          'series': [('Solar', sol), ('Wind', wnd), ('Complex (hybrid, FDRE, RTC, RE+storage)', cx), ('Standalone storage', st)], 'colors': [AMB, LB, NAVY, GRN], 'fmt': '0;-0;;', 'label_series': ['Solar', 'Complex (hybrid, FDRE, RTC, RE+storage)']},
         {'kind': 'table', 'title': 'Market Share in RE Awards (excl. standalone storage), GW and %', 'header': hdr, 'rows': rows,
          'widths': [1.3] + [0.55, 0.45] * len(yrs) + [0.8, 0.45], 'font': 8, 'align': [1] + [3] * (len(hdr) - 1), 'bold_last': True}],
        [f"Plain solar awards have almost stopped ({sol[i26]:.1f}GW in FY26, {sol[i27]:.1f}GW in 8MFY27); complex and storage tenders are now most of what is awarded",
         "~44GW awarded by central agencies (Apr-23 to Sep-25) still has no signed power sale agreement (Ministry of Power), which has slowed fresh tendering",
         f"We expect ~{tot[nh]:.0f}GW of awards in FY27E rising to ~{tot[-1]:.0f}GW by FY30E as storage-linked tenders scale up",
         "JSW Energy (10.6GW) and NTPC (7.7GW) have won the most since FY23; Adani, the largest builder, ranks only fourth (6.6GW)"],
        SRC_BIDS_OL, layout='2stack',
        note="History: Renewable Bids Master (won bids, FY of LoA); complex = hybrid, hybrid+ESS, FDRE, RTC, peak, solar+ESS (contracted MW); standalone storage = 'Standalone ESS' awards. Estimates: Power DB 'RE Model' new awards (solar G20:J20, complex G21:J21, wind G59:J59); standalone storage = India BESS Database 'BESS Estimates' row 72 (total storage GW awarded) x standalone share of storage awarded in FY25-FY27YTD (Historical Analysis rows 6/12, ~44%).")


def re_complex(B):
    T = RB.TYPE; hy = list(range(2017, 2028)); cats = [RB.lab(y) for y in hy]
    cmpx = ['Hybrid', 'Hybrid + ESS', 'FDRE', 'RTC', 'Peak Power Supply', 'Solar + ESS']
    s = [T['Solar'].get(y, 0) for y in hy]; w = [T['Wind'].get(y, 0) for y in hy]; c = [sum(T[k].get(y, 0) for k in cmpx) for y in hy]; b = [T['Standalone ESS'].get(y, 0) for y in hy]
    tot = [a + b_ + c_ + d for a, b_, c_, d in zip(s, w, c, b)]
    sh = lambda v: [x / t if t else 0 for x, t in zip(v, tot)]
    ag = {'SECI': 'SECI', '-NTPC, NHPC etc': 'NTPC, NHPC, SJVN etc.', '-States': 'State agencies'}
    ay = list(range(2021, 2028))
    bya = {nm: [sum(r['mw'] for r in RB.ROWS if r['fy'] == y and r['ctype'] in cmpx and r['agency'] == k) / 1000 for y in ay] for k, nm in ag.items()}
    i27 = hy.index(2027)
    B.slide('Renewable Auctions', 'Auctions',
        f"Tendering has shifted decisively from plain solar to storage-linked offerings – complex and storage tenders were {(sh(c)[i27]+sh(b)[i27])*100:.0f}% of 8MFY27 awards; state agencies now run most complex tenders",
        [{'kind': 'stacked100', 'title': 'Awards by Tender Type, % of total', 'cats': cats,
          'series': [('Solar', sh(s)), ('Wind', sh(w)), ('Complex', sh(c)), ('Standalone storage', sh(b))], 'colors': [AMB, LB, NAVY, GRN], 'fmt': '0%;-0%;;'},
         {'kind': 'hstacked', 'title': 'Complex Capacity Awarded by Agency, GW (total in brackets)', 'cats': [f"{RB.lab(y)} ({sum(v[i] for v in bya.values()):.1f})" for i, y in enumerate(ay)][::-1],
          'series': [(nm, v[::-1]) for nm, v in bya.items()], 'colors': [NAVY, AMB, LB], 'fmt': '0.0;-0.0;;'}],
        [f"Plain solar was {sh(s)[hy.index(2024)]*100:.0f}% of awards in FY24 and {sh(s)[i27]*100:.0f}% in 8MFY27",
         f"8MFY27: complex {c[i27]/1000:.1f}GW, standalone storage {b[i27]/1000:.1f}GW, plain wind {w[i27]/1000:.1f}GW, plain solar {s[i27]/1000:.1f}GW",
         f"State agencies awarded {bya['State agencies'][-1]:.1f}GW of complex capacity in 8MFY27 vs {bya['SECI'][-1]:.1f}GW by SECI",
         "Buyers want power at the evening peak, which plain solar cannot provide"],
        SRC_BIDS_OL, layout='2stack',
        note="Renewable Bids Master (won bids, FY of LoA). Complex = hybrid, hybrid+ESS, FDRE, RTC, peak, solar+ESS; standalone storage = 'Standalone ESS'. Agency per col Q.")


def re_tariffs(B):
    B.slide('Renewable Auctions', 'Auctions',
        "RE Auction Tariffs – solar tariffs have bottomed out; wind, RTC and solar+storage tariffs are moving up as buyers pay for firm power, while FDRE stays volatile at Rs3.9–5.6/kWh",
        [{'kind': 'bar', 'title': 'Capacity-weighted Auction Tariff by Tender Type, Rs/kWh', 'cats': ['Solar', 'Wind', 'Hybrid', 'FDRE', 'RTC', 'Solar + ESS'],
          'series': [(RB.lab(y), [RB.tariff(t_, y) for t_ in ['Solar', 'Wind', 'Hybrid', 'FDRE', 'RTC', 'Solar + ESS']]) for y in (2024, 2025, 2026, 2027)],
          'fmt': '0.00', 'colors': ['D9D9D9', 'A5A5A5', '75A3D1', '336699'], 'gap': 80}],
        [f"Solar tariffs fell to Rs{RB.tariff('Solar',2026):.2f}/kWh in FY26; 8MFY27 awards average Rs{RB.tariff('Solar',2027):.2f}/kWh, after domestic-cell rules (ALMM-II) took effect in Jun'26",
         f"Wind tariffs have risen steadily, from Rs{RB.tariff('Wind',2024):.2f} in FY24 to Rs{RB.tariff('Wind',2027):.2f}/kWh in 8MFY27",
         f"Solar+storage tariffs: Rs{RB.tariff('Solar + ESS',2025):.2f}/kWh in FY25 and Rs{RB.tariff('Solar + ESS',2027):.2f}/kWh in 8MFY27",
         f"RTC awards at Rs{RB.tariff('RTC',2027):.2f}/kWh (8MFY27) and FDRE at Rs{RB.tariff('FDRE',2027):.2f}/kWh (8MFY27) – the price of firm green power"],
        SRC_BIDS_OL, layout='1',
        note='Tariff = capacity-weighted average of awards with a numeric Rs/kWh tariff (1-12), Renewable Bids Master col U. Years without awards left blank.')


DEVMAP = [('NTPC', ('ntpc',)), ('Adani Green', ('adani',)), ('ReNew', ('renew',)), ('Tata Power', ('tata',)), ('JSW Energy', ('jsw',)), ('ACME', ('acme',)),
          ('NHPC', ('nhpc',)), ('SJVN', ('sjvn',)), ('Avaada', ('avaada',)), ('Juniper', ('juniper',))]


def re_delays(B):
    import csv, datetime as _dt
    R = list(csv.DictReader(open('/tmp/claude-0/s/825975579187/scratchpad/re_uc_src/cea_re_uc_projects.csv')))
    mon = {m: i for i, m in enumerate(['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'], 1)}
    def sch(x):
        x = (x or '').strip().replace('’', "'")
        for fmt in ("%b'%y", "%b-%y", "%b %y", "%d-%m-%Y", "%d.%m.%Y"):
            try:
                d = _dt.datetime.strptime(x, fmt); return d
            except ValueError: pass
        return None
    buckets = {'On schedule': 0, '<6 months': 0, '6–12 months': 0, '1–2 years': 0, '>2 years': 0}
    dev = {n: [0, 0] for n, _ in DEVMAP}; tot_uc = 0; n_ok = 0
    for r in R:
        try: uc = float(r['capacity_MW'] or 0)
        except ValueError: uc = 0
        if uc <= 0: continue
        s = sch(r['scheduled_COD']); a = r['anticipated_COD_parsed_latest']
        if not s or not a: continue
        a = _dt.datetime.fromisoformat(a); m = (a.year - s.year) * 12 + (a.month - s.month)
        tot_uc += uc; n_ok += 1
        k = 'On schedule' if m <= 0 else '<6 months' if m < 6 else '6–12 months' if m < 12 else '1–2 years' if m < 24 else '>2 years'
        buckets[k] += uc
        d = (r['developer'] or '').lower()
        for n, keys in DEVMAP:
            if any(x in d for x in keys):
                dev[n][0] += uc; dev[n][1] += uc if m > 0 else 0; break
    late = tot_uc - buckets['On schedule']
    dv = [(n, v[1] / v[0]) for n, v in dev.items() if v[0] >= 1000]
    dv = sorted(dv, key=lambda kv: -kv[1])
    B.slide('Renewable Auctions', 'Renewables',
        f"RE Execution – ~{late/tot_uc*100:.0f}% of utility RE under construction (by capacity) is already behind its scheduled date; {(buckets['1–2 years']+buckets['>2 years'])/1000:.0f}GW is more than a year late",
        [{'kind': 'bar', 'title': 'Under-construction Utility RE by Delay vs Scheduled COD, GW', 'cats': list(buckets),
          'series': [('GW', [v / 1000 for v in buckets.values()])], 'fmt': '0.0', 'colors': [NAVY], 'gap': 60},
         {'kind': 'stacked100', 'title': 'Status of Under-construction RE by Developer (% of capacity)', 'cats': [n for n, _ in dv],
          'series': [('Delayed', [x for _, x in dv]), ('On schedule', [1 - x for _, x in dv])], 'colors': [ORG, LB], 'fmt': '0%;-0%;;'}],
        [f"Of {tot_uc/1000:.0f}GW with both dates in CEA's list, {late/1000:.0f}GW ({late/tot_uc*100:.0f}%) now expects to finish after its scheduled date",
         f"{buckets['1–2 years']/1000:.0f}GW is 1–2 years late and {buckets['>2 years']/1000:.0f}GW more than 2 years late",
         f"Most delayed by share: {dv[0][0]} ({dv[0][1]*100:.0f}%), {dv[1][0]} ({dv[1][1]*100:.0f}%) and {dv[2][0]} ({dv[2][1]*100:.0f}%)",
         "Causes cited by developers: transmission connectivity, unsigned power sale agreements (~44GW) and land"],
        'Source: CEA (under-construction RE report, Sep-26), Ministry of Power, company filings, Avendus Spark Research', layout='2stack',
        note=f"CEA Quarterly Report on Under-construction RE Projects, Sep-2026 (re_uc_src/cea_re_uc_projects.csv): projects with both scheduled and anticipated COD ({n_ok} rows); delay = anticipated less scheduled COD in months, capacity = under-construction MW. Developer groups by name match; shown where >=1GW under construction.")


def solar_segments(B):
    fy = ['FY22', 'FY23', 'FY24', 'FY25', 'FY26']
    rows = {'g': (54, 56), 'r': (55,), 'k': (57,)}
    hist = {k: [] for k in rows}
    for k, rs in rows.items():
        for f in fy:
            hist[k].append(sum((row('Renewables', r)[1][f] or 0) for r in rs) / 1000)
    rm = D['re_model']; ef = ['FY27', 'FY28', 'FY29', 'FY30']
    add_e = {'g': [(rm['38'][f] + rm['39'][f]) / 1000 for f in ef], 'r': [(rm['40'][f] + rm['41'][f]) / 1000 for f in ef], 'k': [rm['42'][f] / 1000 for f in ef]}
    add_h = {k: [hist[k][i] - hist[k][i - 1] for i in range(1, len(fy))] for k in rows}
    cats_a = fy[1:] + [lab(f) for f in ef]
    add = {k: add_h[k] + add_e[k] for k in rows}
    cap = {k: hist[k][1:] + [hist[k][-1] + sum(add_e[k][:i + 1]) for i in range(4)] for k in rows}
    nm = {'g': 'Utility and C&I ground-mounted', 'r': 'Rooftop', 'k': 'KUSUM / off-grid'}
    B.slide('Solar', 'Renewables',
        f"Solar Capacity – rooftop has carried FY27; utility-scale additions pick up from FY28E as the awarded pipeline is built, taking solar to ~{sum(cap[k][-1] for k in rows):.0f}GW by FY30E",
        [{'kind': 'stacked', 'totals': True, 'title': 'India Solar Capacity Additions by Segment, GW', 'cats': cats_a,
          'series': [(nm[k], add[k]) for k in rows], 'colors': [NAVY, LB, GRN], 'fmt': '0;-0;;'},
         {'kind': 'stacked', 'totals': True, 'title': 'India Solar Capacity by Segment, GW (year end)', 'cats': cats_a,
          'series': [(nm[k], cap[k]) for k in rows], 'colors': [NAVY, LB, GRN], 'fmt': '0;-0;;'}],
        [f"FY26 additions were {sum(add[k][3] for k in rows):.0f}GW; we expect ~{sum(add[k][4] for k in rows):.0f}GW in FY27E (30GW already added in 8MFY27)",
         f"Rooftop adds ~{add['r'][4]:.0f}GW in FY27E at the PM Surya Ghar peak, then slows to ~{add['r'][-1]:.0f}GW by FY30E",
         f"Utility and C&I ground-mounted additions rise from ~{add['g'][4]:.0f}GW (FY27E) to ~{add['g'][-1]:.0f}GW (FY30E) as FY24–FY26 awards are built",
         "Grid connectivity is the main risk to the utility-scale ramp-up"],
        'Source: MNRE, Central Electricity Authority, Avendus Spark Research',
        note="History: MNRE category data (DB Renewables rows 54+56 ground-mounted incl. hybrid solar part, 55 rooftop, 57 off-grid/KUSUM). Estimates: Power DB 'RE Model' rows 38+39 (utility + C&I ground), 40+41 (rooftop residential + C&I), 42 (KUSUM).")


def re_capacity_outlook(B):
    fl = fys(19, 30)
    grp = [('Wind', 121, LB), ('Solar', 122, AMB), ('Pumped storage', 125, '1F4E79'), ('BESS', 126, ORG), ('Others', 123, 'BFBFBF')]
    cap = [(n, ser(r, fl)) for n, r, _ in grp]
    al = fys(20, 30)
    add = [(n, [((mv(r, f) or 0) - (mv(r, f'FY{int(f[2:])-1:02d}') or 0)) / 1000 for f in al]) for n, r, _ in grp]
    f30 = lambda r: mv(r, 'FY30') / 1000
    B.slide('Renewable Auctions', 'Renewables',
        f"RE Outlook – we expect ~{sum(sum(v[-4:]) for _, v in add)/4:.0f}GW a year of renewable and storage additions in FY27E–FY30E, taking capacity to ~{sum(v[-1] for _, v in cap):.0f}GW by FY30E",
        [{'kind': 'stacked', 'totals': True, 'title': 'Renewables and Storage Capacity, GW (year end)', 'cats': [lab(f) for f in fl],
          'series': cap, 'colors': [c for *_, c in grp], 'fmt': '0;-0;;', 'label_series': ['Wind', 'Solar', 'BESS']},
         {'kind': 'stacked', 'totals': True, 'title': 'Renewables and Storage Capacity Additions, GW', 'cats': [lab(f) for f in al],
          'series': add, 'colors': [c for *_, c in grp], 'fmt': '0;-0;;', 'label_series': ['Wind', 'Solar', 'BESS']}],
        [f"Additions in FY27E–FY30E led by solar ({sum(add[1][1][-4:]):.0f}GW), BESS ({sum(add[3][1][-4:]):.0f}GW), wind ({sum(add[0][1][-4:]):.0f}GW) and pumped storage ({sum(add[2][1][-4:]):.0f}GW)",
         
         f"FY30E vs CEA's optimal mix for 2029-30: solar ~{f30(122):.0f}GW vs 293GW; wind ~{f30(121):.0f}GW vs 100GW",
         f"Pumped storage ~{f30(125):.0f}GW vs 19GW; BESS ~{f30(126):.0f}GW / {D['bess_est2']['35']['vals']['FY30E']/1000:.0f}GWh vs 42GW / 208GWh"],
        'Source: Central Electricity Authority, MNRE, Avendus Spark Research',
        note="Demand-supply model rows 121-126 (FY27E-FY30E our estimates); BESS GWh from India BESS Database 'BESS Estimates' row 35. CEA Optimal Generation Capacity Mix 2029-30 (Apr-2023): solar 292.6GW, wind 99.9GW; BESS 41.65GW / 208.25GWh and total storage 60.63GW (pumped storage ~19GW) per the BESS Database 'CEA' sheet.")


# ================================================================== Transmission update (3 slides) – 22-Dec-2026
_TR = '/home/user/Power/builder/trans/'
SRC_TR = 'Source: Central Electricity Authority, CERC, company filings, Avendus Spark Research'


def _tr_annual():
    import csv
    R = list(csv.DictReader(open(_TR + 'trans_target_vs_achievement_annual.csv')))
    out = []
    for r in R:
        lab = 'Apr-Oct 26' if r['FY'].startswith('YTD') else r['FY']
        out.append((lab, float(r['lines_target_ckm']), float(r['lines_achieved_ckm']), float(r['ss_target_MVA']), float(r['ss_achieved_MVA'])))
    return out


def trans_execution(B):
    A = [x for x in _tr_annual() if x[0] in fys(16, 26) or x[0] == 'Apr-Oct 26']
    cats = [x[0] for x in A]
    lt = [x[1] / 1000 for x in A]; la = [x[2] / 1000 for x in A]; st = [x[3] / 1000 for x in A]; sa = [x[4] / 1000 for x in A]
    lp = [a / t for a, t in zip(la, lt)]; sp = [a / t for a, t in zip(sa, st)]
    i26 = cats.index('FY26')
    l3 = sum(la[i26 - 2:i26 + 1]) / sum(lt[i26 - 2:i26 + 1]); s3 = sum(sa[i26 - 2:i26 + 1]) / sum(st[i26 - 2:i26 + 1])
    B.slide('Transmission', 'Transmission',
        f"Transmission Execution – line additions keep missing targets ({lp[-1]*100:.0f}% of target in Apr–Oct'26, {lp[i26]*100:.0f}% in FY26) while substations do better ({sp[-1]*100:.0f}%); land and right of way remain the main hold-up",
        [{'kind': 'barline', 'title': "Transmission Lines (220kV and above): Target vs Achieved, '000 ckm; Achievement, % (RHS)", 'cats': cats,
          'series': [('Target', lt), ('Achieved', la), ('Achieved, % of target (RHS)', lp, 'line')], 'fmt': '0.0', 'colors': [GRY, NAVY, AMB], 'line_fmt': '0%', 'line_min': -1.5, 'line_max': 1.3},
         {'kind': 'barline', 'title': 'Substation Capacity (220kV and above): Target vs Achieved, GVA; Achievement, % (RHS)', 'cats': cats,
          'series': [('Target', st), ('Achieved', sa), ('Achieved, % of target (RHS)', sp, 'line')], 'fmt': '0', 'colors': [GRY, LB, AMB], 'line_fmt': '0%', 'line_min': -1.5, 'line_max': 1.3}],
        [f"Over FY24–FY26 India built only {l3*100:.0f}% of its line-addition target and {s3*100:.0f}% of its substation target",
         f"FY26: {la[i26]*1000:,.0f} ckm of lines ({lp[i26]*100:.0f}% of target) and a record {sa[i26]:.0f} GVA of substations ({sp[i26]*100:.0f}%); Apr–Oct'26: {la[-1]*1000:,.0f} ckm ({lp[-1]*100:.0f}%) and {sa[-1]:.0f} GVA ({sp[-1]*100:.0f}%)",
         "Substations sit on land bought outright; lines need right of way from many landowners, plus forest and Great Indian Bustard clearances – which is why lines lag",
         "The Ministry of Power raised corridor compensation to 30–60% of land value (Jun-24 to Dec-25), but states adopt the guidelines unevenly"],
        SRC_TR, layout='2stack',
        note="Transmission Master: Monthly!B85:U92 (annual FY08-FY26) and monthly rows Jan-24..Oct-26 for Apr-Oct 26 (the Monthly!H column 'YTDFY27' is stale = Apr-Jun 26; recomputed). FY26 MVA target 126,007 per Monthly!U90 (Monthly!G67 sums to 152,002 - to be reconciled). RoW: Ministry of Power guidelines Jun-24 to Dec-25 as summarised in Avendus Spark 'Power Transmission' thematic (28-Aug-26, p21).")


def trans_tbcb(B):
    import csv
    R = {r['FY']: r for r in csv.DictReader(open(_TR + 'tbcb_awards_by_fy_recomputed.csv'))}
    fl = fys(15, 27)
    dev = [('Power Grid', 'PGCIL_Rsbn', NAVY), ('Adani Energy Solutions', 'Adani (AESL)_Rsbn', AMB), ('Resonia (Sterlite)', 'Sterlite/Resonia_Rsbn', LB),
           ('IndiGrid', 'Indigrid Limited_Rsbn', GRN), ('Tata Power', 'Tata Power_Rsbn', ORG), ('Apraava', 'Apraava Energy_Rsbn', '4D4D4D'), ('Others', 'Others_Rsbn', GRY)]
    cats = [f if f != 'FY27' else '8MFY27' for f in fl]
    ser = [(n, [float(R[f][k]) for f in fl]) for n, k, _ in dev]
    tot = [float(R[f]['Total_Rsbn']) for f in fl]
    sl = fys(23, 27)
    share = [(n, [float(R[f][k]) / float(R[f]['Total_Rsbn']) for f in sl]) for n, k, _ in dev]
    p27 = float(R['FY27']['PGCIL_Rsbn']); a27 = float(R['FY27']['Adani (AESL)_Rsbn']); t27 = float(R['FY27']['Total_Rsbn'])
    top4 = sum(float(R['FY27'][k]) for _, k, _ in dev[:4]) / t27
    B.slide('Transmission', 'Transmission',
        f"TBCB Awarding – Rs{t27:,.0f}bn of transmission projects awarded in 8MFY27, already 2.6x FY26 and above the ~Rs790bn a year CEA's FY27–36 plan implies; Power Grid won {p27/t27*100:.0f}% by value",
        [{'kind': 'stacked', 'totals': True, 'title': 'Transmission Projects Awarded under TBCB, by Developer, Rs bn (estimated project cost)', 'cats': cats,
          'series': ser, 'colors': [c for *_, c in dev], 'fmt': '0;-0;;', 'label_series': ['Power Grid', 'Adani Energy Solutions']},
         {'kind': 'stacked100', 'title': 'Market Share in TBCB Awards by Value, %', 'cats': [f if f != 'FY27' else '8MFY27' for f in sl],
          'series': share, 'colors': [c for *_, c in dev], 'fmt': '0%;-0%;;'}],
        [f"8MFY27 awards of Rs{t27:,.0f}bn (24 projects) follow Rs{float(R['FY26']['Total_Rsbn']):,.0f}bn in FY26 and a record Rs{float(R['FY25']['Total_Rsbn']):,.0f}bn in FY25",
         f"Power Grid won Rs{p27:,.0f}bn ({p27/t27*100:.0f}%) and Adani Energy Solutions Rs{a27:,.0f}bn ({a27/t27*100:.0f}%); the top four took {top4*100:.0f}%",
         "The largest single award was Power Grid's Barmer-II HVDC link for Rajasthan renewables (Rs250bn, Sep-26)",
         "Values are estimated project costs set by the bid process coordinators, not the winning tariffs"],
        'Source: CEA, RECPDCL, PFCCL, company filings, Avendus Spark Research', layout='2stack',
        note="Transmission Master 'Bids' sheet (195 projects, Oct-08 to 19-Nov-26), developer names normalised (Power Grid = PGCIL; Adani Energy Solutions = Adani Transmission; Resonia = Sterlite Power) - the model's Summary sheet still misclassifies two Nov-26 awards (PGCIL Rs20.3bn, AESL Rs41.2bn) under Others pending the user's approval to fix. Values = estimated cost (Bids col G), Rs bn. ~Rs790bn a year: Avendus Spark 'Power Transmission' thematic (28-Aug-26). Barmer-II: Bids row 185 (Sep-26, PGCIL, Rs249.7bn).")


def trans_outlook(B):
    import openpyxl
    wb = openpyxl.load_workbook('/tmp/claude-0/s/825975579187/scratchpad/db/Transmission_Master.xlsx', data_only=True, read_only=True)
    sm = list(wb['Summary'].iter_rows(min_row=3, max_row=13, min_col=24, max_col=45, values_only=True))
    hdr = sm[0]; totrow = sm[10]
    hist = {h: v for h, v in zip(hdr, totrow) if isinstance(h, str)}
    cap = list(wb['Capacity'].iter_rows(min_row=1, max_row=270, min_col=2, max_col=32, values_only=True))
    ch = cap[1]
    lines = {h: v for h, v in zip(ch, cap[108]) if isinstance(h, str)}
    mva = {h: v for h, v in zip(ch, cap[267]) if isinstance(h, str)}
    import csv
    R = {r['FY']: float(r['Total_Rsbn']) for r in csv.DictReader(open(_TR + 'tbcb_awards_by_fy_recomputed.csv'))}
    hcats = fys(18, 26); ecats = ['FY27E', 'FY28E', 'FY29E', 'FY30E']
    aw = [R[f] for f in hcats] + [hist[c] for c in ecats]
    acats = hcats + ecats
    nc = fys(19, 26) + ecats
    lv = [(lines.get(c) or 0) / 1000 for c in nc]; mv_ = [(mva.get(c) or 0) / 1000 for c in nc]
    avg4 = sum(hist[c] for c in ecats) / 4
    B.slide('Transmission', 'Transmission',
        f"Transmission Outlook – we expect ~Rs{avg4:,.0f}bn a year of TBCB awards in FY27E–FY30E (Rs{hist['FY27E']:,.0f}bn in FY27E), and line additions to rise to ~21–22k ckm a year in FY28E–FY30E from 12k ckm in FY26",
        [{'kind': 'bar', 'title': 'TBCB Awarding, Rs bn', 'cats': acats,
          'series': [('TBCB awards', aw)], 'fmt': '#,##0', 'colors': [NAVY], 'gap': 50},
         {'kind': 'barline', 'title': "Transmission Line Additions ('000 ckm) and Substation Additions (GVA, RHS)", 'cats': nc,
          'series': [("Line additions, '000 ckm", lv), ('Substation additions, GVA (RHS)', mv_, 'line')], 'fmt': '0.0', 'colors': [LB, AMB], 'line_fmt': '0', 'line_min': -150, 'line_max': 230}],
        [f"FY27E awards of Rs{hist['FY27E']:,.0f}bn include the Rs{R['FY27']:,.0f}bn already awarded by Nov-26; we expect Rs{hist['FY28E']:,.0f}bn in FY28E, easing to Rs{hist['FY30E']:,.0f}bn by FY30E",
         "CEA's FY27–36 plan needs ~Rs7.9tn of transmission investment and 137,500 ckm of lines; ~70% of it was still to be awarded as of Aug-26",
         f"Line additions rise from {lv[nc.index('FY26')]*1000:,.0f} ckm (FY26) to ~{lv[-3]*1000:,.0f} ckm in FY28E; substation additions from {mv_[nc.index('FY26')]:.0f} GVA to ~{mv_[nc.index('FY28E')]:.0f} GVA in FY28E, before normalising to ~{mv_[-1]:.0f} GVA in FY29E–FY30E",
         "Inter-state lines grow faster than intra-state, favouring Power Grid and private developers (Adani Energy Solutions, Resonia, IndiGrid)"],
        SRC_TR, layout='2stack',
        note="Estimates from the user's Transmission Master: TBCB awards Summary row 13 (cols AM:AP = FY27E-FY30E); line additions Capacity row 109, substation additions Capacity row 268 (cols W:Z = FY27E-FY30E). History of awards recomputed from Bids (names normalised). CEA plan Rs7.9tn / 137,500 ckm and ~70% yet to be awarded: 'FY27-36 Plan' sheet and Avendus Spark 'Power Transmission' thematic (28-Aug-26).")


# ------------------------------------------------------------------ Executive summary
def exec_summary(B):
    fl = fys(27, 30)
    bal = {f: mv(42, f) / 1000 for f in fl}; dem = {f: mv(37, f) / 1000 for f in fl}
    sh = {f: -bal[f] / dem[f] * 100 for f in fl}
    rows = [
        ['Demand', "Flat FY26 (+0.8%) then +11.7% in 8MFY27 on heat and a weak monsoon; record peak of 271GW (May'26). We expect ~7% a year from FY28E"],
        ['The evening problem', "All-day deficits are ~0%, but there were evening shortages on 167 of 244 days in 8MFY27 (up to 7.7GW); spare firm capacity above the evening peak has fallen from 100GW (FY20) to 56GW"],
        ['Coal', "Still 70% of generation and ~75% of the evening peak; PLF back to ~69%. 51.8GW is under construction, but only ~26GW arrives by FY30E"],
        ['Hydro, nuclear, gas', "Hydro output fell 14% in 8MFY27 after a weak monsoon; nuclear rises from 8.8GW to 12.0GW by FY30E; gas stays a ~10GW peak backstop at Rs11–19/kWh"],
        ['Renewables', "A record 45GW of solar in FY26; solar reaches ~384GW by FY30E. Awards fell to 23GW in FY26 as ~44GW lacks signed PSAs; complex and storage tenders are now 74% of awards"],
        ['Storage', "133GWh of BESS awarded vs 20.5GWh commissioned; we expect 170GWh by FY30E (82% of CEA's requirement) and 12.6GW of pumped storage"],
        ['Demand–supply', f"Evening shortfall of {-bal['FY27']:.1f}GW ({sh['FY27']:.1f}%) in FY27E and {-bal['FY28']:.1f}GW ({sh['FY28']:.1f}%) in FY28E; surplus of {bal['FY29']:.1f}GW in FY29E and {bal['FY30']:.0f}GW in FY30E as storage arrives"],
        ['Transmission', "TBCB awards of Rs1,128bn in 8MFY27 (Power Grid 57%), but lines are built at only 63% of target – the grid, not panels, limits RE delivery"],
        ['Manufacturing', "Module capacity (249GW in FY27E) is ~3.7x India's demand; nameplate cell capacity matches demand by end-FY27E, but ingot-wafer capacity is only 2.5GW today – wafers stay imported"],
        ['Power markets', "Exchange prices average ~Rs2/kWh in solar hours vs ~Rs7/kWh outside them – the spread that pays for storage and flexible capacity"],
    ]
    B.slide('Key Takeaways', 'Demand',
        f"Key Takeaways – India has enough power by day but not after sunset; evenings stay short through FY28E (shortfall up to {sh['FY28']:.1f}%) until storage scales up from FY29E",
        [{'kind': 'table', 'title': 'India Power – Key Takeaways', 'header': ['Theme', 'What the data shows'], 'rows': rows,
          'widths': [1.4, 6.6], 'font': 10, 'max_row': 0.068, 'align': [1, 1], 'bold_rows': ()}],
        ["Daytime supply is no longer the issue: solar covers the midday peak and exchange prices collapse in solar hours",
         "FY27E–FY28E are the tight years: new coal (~5.5GW a year) and storage lag a ~18GW a year rise in the evening peak",
         "From FY29E storage awarded in FY25–FY27 turns the evening balance positive in our base case; at ~8% demand growth evenings stay short through FY29E",
         "Execution is the risk to supply: thermal has delivered 52% of target since FY18, 31% of RE under construction is late, and lines run at 63% of target"],
        'Source: Central Electricity Authority, MNRE, Grid-India, IEX, company filings, Avendus Spark Research', layout='1',
        note="Summary of the slides that follow; FY27E-FY30E balance from demand-supply model rows 37 and 42 (non-solar hours).")


# ------------------------------------------------------------------ Key takeaways (topic-wise, Sep-23 'Summary of Thoughts' format)
def key_takeaways(B):
    fl = fys(27, 30)
    bal = {f: mv(42, f) / 1000 for f in fl}; dem = {f: mv(37, f) / 1000 for f in fl}
    sh = {f: -bal[f] / dem[f] * 100 for f in fl}
    SRC_ = 'Source: Central Electricity Authority, MNRE, Grid-India, IEX, CERC, company filings, Avendus Spark Research'
    s1 = [
        ('Power Demand', 'Demand', [
            "FY26 demand grew only 0.8% in a mild, wet year; 8MFY27 has rebounded 11.7% on heat and a failed monsoon – ~5.5% a year on a two-year basis, close to the ~5% trend",
            "Peak demand hit a record 271GW (May'26) and the evening (non-solar) peak a record 256GW",
            "We expect peak demand to grow ~7% a year from FY28E; cooling, farm load and industry drive it, while data centres and EVs are still only ~5% of demand growth"]),
        ('Evening Shortage & Coal', 'Capacity', [
            "All-day deficits are ~0%, but evenings were short on 167 of 244 days in 8MFY27 (up to 7.7GW); spare firm capacity above the evening peak fell from 100GW (FY20) to 56GW",
            "Coal still makes ~70% of India's power; its PLF is back to ~69% (54% in FY21) and the evening peak is now 1.11x coal capacity",
            "51.8GW of coal is under construction, but only ~26GW arrives by FY30E – India has delivered just 52% of its thermal targets since FY18"]),
        ('Gas, Hydro & Pumped Storage', 'Capacity', [
            "Gas: ~19GW running at ~16% PLF; at spot LNG of $28/MMBtu gas power costs Rs11–19/kWh in fuel alone – a peak-month backstop only",
            "Hydro output fell 14% in 8MFY27 after the weakest monsoon since 2015; reservoirs are at 59% vs a 75% normal",
            "Pumped storage adds 12.6GW by FY30E (7.9GW in FY30E alone), led by private developers"]),
        ('Nuclear', 'Distribution', [
            "8.8GW today at ~84% PLF; RAPP-8, the fast breeder and Kudankulam 3–4 take it to 12.0GW by FY30E",
            "The government's 22.5GW-by-FY32 plan needs ~13.7GW in five years vs ~3GW in the past decade; recent projects slipped 5–16 years",
            "NTPC (Mahi Banswara, 2.8GW) and the SHANTI Act open the sector to new builders – a 2030s story"]),
    ]
    s2 = [
        ('Solar', 'Renewables', [
            "A record 45GW added in FY26 and 30GW in 8MFY27; rooftop capacity has doubled since Mar'25 to 38.5GW on PM Surya Ghar",
            "In FY26 solar was 28% of capacity but 9% of generation, and Rajasthan curtails >4GW at midday as lines lag",
            "We expect ~49GW in FY27E rising to ~65GW a year, taking solar to ~384GW by FY30E"]),
        ('Wind', 'Renewables', [
            "59.8GW installed – only ~5% of India's 1,164GW onshore potential; FY26 added 6.1GW, the most since FY17",
            "Most new wind now comes inside hybrid, FDRE and RTC awards (~10GW in FY25); plain wind tariffs have risen to Rs3.85/kWh",
            "Turbine supply (~24GW a year) is not the constraint – land and evacuation are"]),
        ('RE Auctions & Execution', 'Auctions', [
            "Awards fell from ~47GW (FY24) to 23GW (FY26) as ~44GW waits for signed power sale agreements; storage-linked and complex tenders are 74% of 8MFY27 awards",
            "Buyers pay up for firm power: RTC Rs5.61/kWh and solar+storage Rs4.46/kWh vs Rs2.79/kWh for plain solar (8MFY27)",
            "138GW is under construction but 31% is already late; we expect less than half of the 105GW developers plan for FY27–FY28"]),
        ('Battery Storage', 'Renewables', [
            "133GWh awarded vs 20.5GWh commissioned; 17.1GWh came in FY27 so far, led by Adani Green and ACME",
            "We expect 170GWh by FY30E, ~82% of CEA's 208GWh requirement; grid connectivity and unsigned agreements are the main risks"]),
    ]
    s3 = [
        ('Demand–Supply Outlook', 'Demand', [
            f"Evenings stay short by {-bal['FY27']:.1f}GW ({sh['FY27']:.1f}%) in FY27E and {-bal['FY28']:.1f}GW ({sh['FY28']:.1f}%) in FY28E; storage brings a surplus of {bal['FY29']:.1f}GW in FY29E and {bal['FY30']:.0f}GW in FY30E",
            "At ~8% demand growth evenings stay short through FY29E; at ~6% they swing to a 7% surplus by FY30E",
            "New coal is signed at Rs5.3–6.3/kWh, in line with round-the-clock renewables (~Rs5.4/kWh) – firm power is costly whichever way it comes"]),
        ('Solar Manufacturing', 'Renewables', [
            "Module capacity of 249GW in FY27E is ~3.6x India's module demand – stand-alone module makers are the most exposed",
            "With domestic cells mandatory for all projects from FY28E, cell demand jumps to 78GW DC and the shortfall peaks at ~24GW before closing by FY30E",
            "Wafers stay the gap: 2.5GW of ingot-wafer capacity today against 30GW of cells"]),
        ('Transmission', 'Transmission', [
            "Lines were built at only 63% of target in Apr–Oct'26 (79% in FY26) – right of way is the hold-up; substations do better",
            "TBCB awards of Rs1,128bn in 8MFY27 (Power Grid 57%); we expect ~Rs1,039bn a year in FY27E–FY30E"]),
        ('Power Markets – IEX & IGX', 'Demand', [
            "Prices follow the sell/buy ratio: sell bids at 1.7x buy bids meant Rs3.9/kWh in FY26; buyers outbidding sellers (0.85x) meant Rs5.4/kWh in 8MFY27",
            "7,991 DAM blocks cleared at the Rs10 cap in 8MFY27 (2.7x), worth Rs59bn – a merchant year; midday power still clears at ~Rs2/kWh",
            "IEX is selling 22.3% of IGX in an IPO to meet PNGRB's ownership cap"]),
    ]
    B.thoughts('Key Takeaways', 'Key Takeaways (1/3) – India has enough power by day but not after sunset; coal, hydro and gas are stretched at the evening peak', s1, SRC_)
    B.thoughts('Key Takeaways', 'Key Takeaways (2/3) – renewables keep growing fast, but awards, grid and storage now decide how much firm power they deliver', s2, SRC_)
    B.thoughts('Key Takeaways', f"Key Takeaways (3/3) – evenings stay short through FY28E (up to {sh['FY28']:.1f}%) until storage scales up from FY29E; merchant sellers gain meanwhile", s3, SRC_)


# ------------------------------------------------------------------ Key takeaways – matrix (Sep-23 'Recent Developments and the beneficiaries')
def key_matrix(B):
    fl = fys(27, 30)
    bal = {f: mv(42, f) / 1000 for f in fl}; dem = {f: mv(37, f) / 1000 for f in fl}
    sh = {f: -bal[f] / dem[f] * 100 for f in fl}
    SRC_ = 'Source: Central Electricity Authority, MNRE, Grid-India, IEX, CERC, company filings, Avendus Spark Research'
    r1 = [
        ('Power Demand Growth', 'Demand',
         ["FY26 demand +0.8% (mild, wet year)", "8MFY27 +11.7%; record peak of 271GW (May'26)", "Record evening peak of 256GW"],
         ["Rebound is weather-led (heat, failed monsoon); ~5.5% a year over two years, close to the ~5% trend",
          "We expect peak demand to grow ~7% a year from FY28E"],
         ["Positive for generators with evening capacity – NTPC, Adani Power, JSW Energy, Tata Power", "Coal India (volumes)"]),
        ('Evening Shortages', 'Capacity',
         ["Shortages on 167 of 244 days in 8MFY27, up to 7.7GW (Sep'26)", "Spare firm capacity above the evening peak down from 100GW (FY20) to 56GW (8MFY27)"],
         ["Solar covers the day; after sunset coal, hydro, gas and storage carry the load",
          f"Evenings stay short by {-bal['FY27']:.1f}GW in FY27E and {-bal['FY28']:.1f}GW in FY28E; surplus from FY29E as storage arrives"],
         ["Merchant and short-term sellers – Adani Power, JSW Energy, NTPC", "Higher exchange prices"]),
        ('Coal & New Thermal', 'Capacity',
         ["Coal PLF back to ~69% in 8MFY27 (54% in FY21)", "51.8GW under construction; ~35GW due by FY30 on CEA dates, ~26GW by FY30E", "New coal PPAs at Rs5.3–6.3/kWh"],
         ["Only 52% of thermal targets met since FY18 – delays are the norm",
          "Coal's job shifts to being available at the evening peak as solar takes the day"],
         ["BHEL, L&T (EPC orders)", "NTPC, Adani Power, Torrent, JSW Energy (new PPAs)", "Coal India"]),
        ('Gas, Hydro & Nuclear', 'Capacity',
         ["Gas plants at ~16% PLF; spot LNG $28/MMBtu (Nov'26)", "Hydro output -14% in 8MFY27", "Nuclear 8.8GW today, 12.0GW by FY30E"],
         ["Gas power costs Rs11–19/kWh in fuel alone – a backstop only",
          "Pumped storage adds 12.6GW by FY30E; the 22.5GW FY32 nuclear plan needs ~13.7GW in five years"],
         ["Pumped storage – Torrent, JSW Energy, Greenko, Tata Power", "NHPC, SJVN", "NTPC (Mahi Banswara nuclear); L&T, BHEL"]),
    ]
    r2 = [
        ('Solar', 'Renewables',
         ["Record 45GW added in FY26; 30GW in 8MFY27", "Rooftop doubled since Mar'25 to 38.5GW"],
         [f"We expect ~{mv(122,'FY30')/1000:.0f}GW of solar by FY30E; Rajasthan curtails >4GW at midday as lines lag",
          "Solar adds energy but no evening capacity"],
         ["Adani Green, NTPC Green, ReNew", "Tata Power (rooftop)", "Waaree, Premier (modules)"]),
        ('Wind', 'Renewables',
         ["59.8GW installed – ~5% of the 1,164GW potential", "~10GW of wind awarded in FY25 incl. hybrid, FDRE and RTC"],
         ["~62% of wind output comes in May–Sep, when solar dips", "Land and evacuation, not turbines, limit growth"],
         ["Suzlon, Inox Wind (turbines)", "JSW Energy (largest plain-wind winner)"]),
        ('RE Auctions & Execution', 'Auctions',
         ["Awards fell from ~47GW (FY24) to 23GW (FY26); ~44GW lacks signed PSAs", "Complex and storage tenders 74% of 8MFY27 awards"],
         ["Firm power costs more: RTC Rs5.61 and solar+storage Rs4.46 vs Rs2.79/kWh for solar",
          "31% of the 138GW under construction is already late"],
         ["Developers with grid access and storage – Adani Green, JSW Energy, NTPC Green, ACME"]),
        ('Battery Storage', 'Renewables',
         ["133GWh awarded vs 20.5GWh commissioned", "17.1GWh commissioned in FY27 so far"],
         ["We expect 170GWh by FY30E (~82% of CEA's requirement)", "Storage decides when evenings balance"],
         ["Adani Green, ACME, Reliance, NTPC, NLC"]),
    ]
    r3 = [
        ('Solar Manufacturing', 'Renewables',
         ["Module capacity 249GW in FY27E vs ~68GW of demand", "DCR cell sales 2.8x YoY in 8MFY27"],
         ["Modules oversupplied; if domestic cells apply to all projects from FY28E, cells are ~23GW short in FY28E",
          "Wafers stay the gap: 2.5GW of ingot-wafer capacity at end-FY26"],
         ["Integrated cell makers – Premier, Waaree, Reliance, Vikram, Emmvee", "Negative for stand-alone module makers"]),
        ('Transmission', 'Transmission',
         ["TBCB awards of Rs1,128bn in 8MFY27 (2.6x FY26)", "Lines built at 63% of target (Apr–Oct'26)"],
         ["Right of way is the hold-up", "We expect ~Rs1,039bn of TBCB awards a year on average in FY27E–FY30E, after a FY27E peak"],
         ["Power Grid, Adani Energy Solutions, Resonia, IndiGrid", "Equipment – Hitachi Energy, GE Vernova T&D"]),
        ('Power Markets', 'Demand',
         ["DAM sell/buy bids 0.85x in 8MFY27 (1.7x in FY26)", "7,991 15-min blocks at the Rs10/kWh cap in 8MFY27 (2.7x 8MFY26)"],
         ["Evening scarcity lifted the DAM price to Rs5.4/kWh (Rs3.9 in FY26); midday power still ~Rs2/kWh – the spread that pays for storage"],
         ["Positive for merchant sellers", "IEX volumes depend on sell-side liquidity; IGX IPO (22.3% offer for sale)"]),
        ('Demand–Supply Outlook', 'Demand',
         ["Base case ~7% peak growth from FY28E", "Bull ~8%, bear ~6%"],
         [f"Base case: evenings short through FY28E (up to {-bal['FY28']:.1f}GW, ~{sh['FY28']:.1f}% of peak), surplus from FY29E; at ~8% growth, shortages last through FY29E",
          "New firm power costs Rs5–6/kWh whether coal or round-the-clock renewables"],
         ["Near term: merchant and evening capacity", "From FY29E: storage builders"]),
    ]
    B.matrix('Key Takeaways', 'Key Takeaways (1/3) – Recent developments and the beneficiaries: demand and the evening shortage', r1, SRC_)
    B.matrix('Key Takeaways', 'Key Takeaways (2/3) – Renewables and storage: awards, grid and storage decide how much firm power they deliver', r2, SRC_)
    B.matrix('Key Takeaways', 'Key Takeaways (3/3) – Manufacturing, transmission, markets and the demand–supply outlook', r3, SRC_)
