import sys, openpyxl
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad')
from mdb import row, WB
from data12 import MON, idx, OUT
import rebids as RB

SRC_BIDS = 'Source: SECI, NTPC, NHPC, SJVN, State agencies, Avendus Spark Research'
SRC_MNRE = 'Source: MNRE, Central Electricity Authority, Avendus Spark Research'
SRC_DCR = 'Source: NISE DCR Portal, MNRE, Avendus Spark Research'
NAMES = {'Nlc': 'NLC', 'Ntpc': 'NTPC', 'Acme': 'ACME', 'Jsw Energy': 'JSW Energy', 'Renew': 'ReNew', 'Sjvn': 'SJVN', 'Sael': 'SAEL',
         'Kpi Green Energy': 'KPI Green', 'Nhpc': 'NHPC'}
def pct(x, d=0): return f"{x*100:.{d}f}%"


def part_auctions(B):
    Y = RB.FYS[2:]  # FY19..FY27
    cats = [RB.lab(y) for y in Y]
    T = RB.TYPE
    g = lambda k: [T[k].get(y, 0) / 1000 for y in Y]
    groups = [('Vanilla Solar', ['Solar'], 'FFC000'), ('Vanilla Wind', ['Wind'], '0EAFE2'), ('Hybrid', ['Hybrid'], '336699'),
              ('FDRE / RTC / Peak', ['FDRE', 'RTC', 'Peak Power Supply'], '0A83A9'), ('Solar/Hybrid + ESS', ['Solar + ESS', 'Hybrid + ESS'], '92D050'),
              ('Standalone BESS', ['Standalone ESS'], '7030A0')]
    ser = [(nm, [sum(T[k].get(y, 0) for k in ks) / 1000 for y in Y]) for nm, ks, _ in groups]
    tot = [sum(s[1][i] for s in ser) for i in range(len(Y))]
    stor = [(sum(T[k].get(y, 0) for k in ['Solar + ESS', 'Hybrid + ESS', 'Standalone ESS', 'FDRE', 'RTC', 'Peak Power Supply'])) / 1000 / t for y, t in zip(Y, tot)]
    B.slide('Renewable Auctions', 'Auctions',
        f"RE Awarding – {tot[-1]:.0f}GW awarded in 8MFY27 after {tot[-2]:.0f}GW in FY26; {pct(stor[-1],0)} of awards now carry storage or round-the-clock obligations",
        [{'kind': 'stacked', 'title': 'Renewable Capacity Awarded by Tender Type, GW', 'cats': cats,
          'series': ser, 'colors': [c for *_, c in groups], 'fmt': '0.0', 'label_series': ['Vanilla Solar', 'Standalone BESS', 'Hybrid']},
         {'kind': 'bar', 'title': 'Share of Storage-linked / Firm Tenders (FDRE, RTC, Peak, RE+ESS, Standalone BESS) in Awards, %', 'cats': cats,
          'series': [('Storage-linked / firm share', stor)], 'fmt': '0%'}],
        [f"Awards peaked at ~{max(tot):.0f}GW in FY24–FY25 and slowed to {tot[-2]:.0f}GW in FY26 as agencies focused on clearing the unsigned-PPA backlog",
         f"The mix has shifted sharply: plain solar awards fell from {ser[0][1][5]:.0f}GW in FY24 to {ser[0][1][7]:.1f}GW in FY26; standalone BESS rose to {ser[5][1][7]:.1f}GW",
         f"In 8MFY27, RTC tenders ({T['RTC'].get(2027,0)/1000:.1f}GW), standalone BESS ({T['Standalone ESS'].get(2027,0)/1000:.1f}GW) and solar+ESS ({T['Solar + ESS'].get(2027,0)/1000:.1f}GW) dominate",
         "DISCOMs now want firm, dispatchable power, not daytime-only solar"],
        SRC_BIDS, note='Award year = FY of LoA (bids master col Y). FY25 Solar+ESS may include a duplicated 2GW SECI auction (rows 3-7 vs 11-15) - to be confirmed. 8MFY27 = Apr-Nov 2026.')
    # agency
    AG = RB.AG
    ags = [('SECI', 'SECI', '336699'), ('NTPC/NHPC/SJVN/NHPC', 'NTPC, NHPC, SJVN etc.', 'FFC000'), ('States', 'State agencies', '0EAFE2'), ('IREDA', 'IREDA', 'A5A5A5')]
    # tariffs
    ty = RB.FYS[1:]
    tc = [RB.lab(y) for y in ty]
    tar = lambda c: [RB.tariff(c, y) for y in ty]
    B.slide('Renewable Auctions', 'Auctions',
        "RE Auction Tariffs – solar tariffs have bottomed out; wind, FDRE, RTC and solar+storage tariffs are moving up as buyers pay for firm power",
        [{'kind': 'stacked', 'title': 'Renewable Capacity Awarded by Agency, GW', 'cats': cats,
          'series': [(nm, [AG[k].get(y, 0) / 1000 for y in Y]) for k, nm, _ in ags], 'colors': [c for *_, c in ags], 'fmt': '0.0', 'label_series': ['SECI', 'NTPC, NHPC, SJVN etc.', 'State agencies']},
         {'kind': 'bar', 'title': 'Capacity-weighted Auction Tariff by Tender Type, Rs/kWh', 'cats': ['Solar', 'Wind', 'Hybrid', 'FDRE', 'RTC', 'Solar + ESS'],
          'series': [(RB.lab(y), [RB.tariff(t_, y) for t_ in ['Solar', 'Wind', 'Hybrid', 'FDRE', 'RTC', 'Solar + ESS']]) for y in (2024, 2025, 2026, 2027)],
          'fmt': '0.00', 'colors': ['D9D9D9', 'A5A5A5', '75A3D1', '336699'], 'gap': 80}],
        [f"State agencies awarded {AG['States'].get(2027,0)/1000:.1f}GW in 8MFY27 – more than SECI and the central PSUs together – led by RTC and BESS tenders",
         f"Solar tariffs fell to Rs{RB.tariff('Solar',2026):.2f}/kWh in FY26; 8MFY27 awards average Rs{RB.tariff('Solar',2027):.2f}/kWh as ALMM-II (domestic cells) raises costs",
         f"Wind tariffs have risen steadily, from Rs{RB.tariff('Wind',2024):.2f} in FY24 to Rs{RB.tariff('Wind',2027):.2f}/kWh in 8MFY27",
         f"Solar+ESS tariffs: Rs{RB.tariff('Solar + ESS',2025):.2f}/kWh in FY25 and Rs{RB.tariff('Solar + ESS',2027):.2f}/kWh in 8MFY27; RTC awards at Rs{RB.tariff('RTC',2027):.2f}/kWh"],
        SRC_BIDS, note='Tariff = capacity-weighted average of awards with a numeric Rs/kWh tariff (1-12). Years without awards left blank. RTC 8MFY27 covers 3.8GW of 5.55GW priced.')
    # developers
    def top(yrs, n=10, filt=lambda r: True):
        s, t = RB.share(filt, yrs)
        s = [(NAMES.get(k, k), v) for k, v in s if k != 'Others' and k != 'Unattributed'][:n]
        return s, t
    cum, ctot = top(tuple(range(2021, 2028)), 12)
    y27, t27 = top((2027,), 10)
    rows = [[i + 1, k, f"{v/1000:.1f}", pct(v / ctot, 1)] for i, (k, v) in enumerate(cum[:10])] + [['', 'Others / smaller bidders', f"{(ctot-sum(v for _, v in cum[:10]))/1000:.1f}", pct(1-sum(v for _, v in cum[:10])/ctot, 1)], ['', 'Total', f"{ctot/1000:.1f}", '100.0%']]
    B.slide('Renewable Auctions', 'Auctions',
        "RE Bidders – JSW Energy, NTPC and Avaada lead cumulative awards since FY21; Adani, NLC and Coal India have been the most active bidders in 8MFY27",
        [{'kind': 'table', 'title': f"Top Developers – Capacity Won FY21–8MFY27 (total {ctot/1000:.0f}GW)", 'header': ['#', 'Developer', 'GW won', 'Share', ], 'bold_last': True,
          'rows': rows, 'widths': [0.45, 2.6, 1.1, 1.1], 'font': 9, 'align': [2, 1, 3, 3]},
         {'kind': 'hbar', 'title': f"Top Developers – Capacity Won in 8MFY27, GW (total {t27/1000:.1f}GW)", 'cats': [k for k, _ in y27][::-1],
          'series': [('GW won', [v / 1000 for _, v in y27][::-1])], 'fmt': '0.0'}],
        [f"Since FY21, {ctot/1000:.0f}GW has been awarded; the top-10 developers hold ~{sum(v for _,v in cum[:10])/ctot*100:.0f}%, the rest is spread across many smaller bidders – a fragmented market",
         f"8MFY27 winners are led by Adani ({y27[0][1]/1000:.2f}GW, mostly RTC for MSEDCL/WBSEDCL), NLC ({y27[1][1]/1000:.1f}GW) and Coal India ({y27[2][1]/1000:.1f}GW)",
         "PSUs (NTPC, NLC, SJVN, NHPC, Coal India) together are a large share of recent awards",
         "Several large private developers (ReNew, Avaada, Tata Power) have slowed bidding, prioritising execution of existing backlogs"],
        SRC_BIDS, layout='2side', note="Developer names as normalised in bids master col F; 'Others' catch-all (34GW) excluded from ranking.")


def part_bess(B):
    T = RB.TYPE; Y = list(range(2023, 2028)); cats = [RB.lab(y) for y in Y]
    # standalone MW and MWh (parsed from scheme names; see data map)
    mwh = {2023: 4000, 2024: 500, 2025: 6450, 2026: 21300, 2027: 11572}
    stor_cx = {2023: 125, 2024: 3137, 2025: 7785, 2026: 6315, 2027: 3220}
    sa = [T['Standalone ESS'].get(y, 0) / 1000 for y in Y]
    AGs = {}
    for r in RB.ROWS:
        if r['ctype'] == 'Standalone ESS' and r['fy'] in Y:
            a = {'SECI': 'SECI', '-States': 'State agencies', '-NTPC, NHPC etc': 'NTPC, NHPC, SJVN etc.'}.get(r['agency'], r['agency'])
            AGs.setdefault(a, {}).setdefault(r['fy'], 0); AGs[a][r['fy']] += r['mw']
    B.slide('Storage', 'Renewables',
        f"BESS Awards – standalone BESS awards rose to {sa[3]:.1f}GW / {mwh[2026]/1000:.0f}GWh in FY26 and {sa[4]:.1f}GW / {mwh[2027]/1000:.1f}GWh in 8MFY27; state agencies now lead",
        [{'kind': 'stacked', 'title': 'Storage Awarded – Standalone BESS and Storage inside RE Projects, GW', 'cats': cats,
          'series': [('Standalone BESS', sa), ('Storage in RE+ESS / FDRE projects', [stor_cx[y] / 1000 for y in Y])], 'colors': ['336699', 'FFC000'], 'fmt': '0.0'},
         {'kind': 'stacked', 'title': 'Standalone BESS Awarded by Agency, GW', 'cats': cats,
          'series': [(a, [AGs.get(a, {}).get(y, 0) / 1000 for y in Y]) for a in ['SECI', 'NTPC, NHPC, SJVN etc.', 'State agencies']], 'colors': ['336699', 'FFC000', '0EAFE2'], 'fmt': '0.0'}],
        [f"Standalone BESS awards: {sa[2]:.1f}GW in FY25, {sa[3]:.1f}GW in FY26 and {sa[4]:.1f}GW in 8MFY27; mostly 2-hour systems, with more 4-hour tenders in FY27",
         f"Storage bundled into RE projects (solar+ESS, FDRE, peak) adds another {stor_cx[2026]/1000:.1f}GW (FY26) and {stor_cx[2027]/1000:.1f}GW (8MFY27)",
         "State agencies (GUVNL, MSEDCL, PSPCL, WBSEDCL, TGGENCO, UPPCL etc.) now account for most standalone BESS awards, using VGF support",
         "Cumulative tender-linked storage awarded is ~133GWh (incl. RE+storage), of which only ~7GWh is built so far"],
        SRC_BIDS, note='MWh parsed from tender names (not a column in bids master). Storage-in-RE MW from bids col L; FY25 may include a duplicated 2GW SECI award.')
    # tariffs + execution
    op_fy = ['FY24', 'FY25', 'FY26', '8MFY27']; op_cum = [0.138, 0.178, 3.352, 16.934]
    owners = [('ACME', 6.635), ('Adani Green', 6.632), ('Pace Digitek', 0.975), ('IndiGrid', 0.900), ('Juniper', 0.695), ('Others', 16.930 - 6.635 - 6.632 - 0.975 - 0.900 - 0.695)]
    B.slide('Storage', 'Renewables',
        "BESS Tariffs and Execution – 2-hour BESS tariffs fell to ~Rs2.0 lakh/MW/month in FY26; commissioned BESS jumped to ~17GWh by Nov'26, led by ACME and Adani Green",
        [{'kind': 'bar', 'title': 'Standalone BESS Tariff (capacity-weighted), Rs lakh/MW/month', 'cats': ['FY24', 'FY25', 'FY26', '8MFY27'],
          'series': [('2-hour', [4.50, 2.93, 2.00, 2.54]), ('4-hour', [None, 4.41, 3.82, 4.55])], 'fmt': '0.00', 'colors': ['336699', 'FFC000']},
         {'kind': 'bar', 'title': 'India Commissioned BESS – Cumulative, GWh', 'cats': op_fy,
          'series': [('Cumulative commissioned BESS, GWh', op_cum)], 'fmt': '0.0'}],
        ["2-hour BESS tariffs fell from Rs2.9 lakh/MW/month (FY25) to Rs2.0 lakh (FY26) as battery cell prices fell and competition rose; 8MFY27 awards average Rs2.5 lakh",
         "4-hour tariffs are Rs3.8–4.6 lakh/MW/month",
         "Commissioned BESS rose from ~3.4GWh (Mar'26) to ~17GWh (Nov'26), led by ACME (~6.6GWh) and Adani Green's Khavda project (~6.6GWh)",
         "About half of commissioned BESS sells into the merchant market, taking advantage of the solar–evening price spread"],
        SRC_BIDS, note='BESS tariffs parsed from bids master col U (mixed text); bare-number units assumed Rs lakh/MW/month - to be confirmed. Commissioned BESS from BESS model Operational sheet (as of 1-Dec-26).')


def part_solar_wind(B):
    fy = ['FY20', 'FY21', 'FY22', 'FY23', 'FY24', 'FY25', 'FY26']
    rows = {'Ground-mounted': 54, 'Rooftop': 55, 'Hybrid (solar part)': 56, 'Off-grid / KUSUM': 57}
    S = {}
    for k, r in rows.items():
        _, f, m, _, _ = row('Renewables', r)
        S[k] = [(f[y] or 0) / 1000 for y in fy] + [m['Oct-26'] / 1000]
        S[k + '_mar26'] = m['Mar-26']
    cats = fy + ['Oct-26']
    add = {k: [S[k][i] - S[k][i - 1] for i in range(2, len(fy))] + [S[k][-1] - S[k][-2]] for k in rows}
    acats = fy[2:] + ['7MFY27']
    B.slide('Solar', 'Renewables',
        f"Solar Installations – a record {sum(a[-2] for a in add.values()):.0f}GW added in FY26; 7MFY27 additions of {sum(a[-1] for a in add.values()):.0f}GW with rooftop growing fastest",
        [{'kind': 'stacked', 'title': 'Solar Installed Capacity by Category, GW', 'cats': cats,
          'series': [(k, S[k]) for k in rows], 'colors': ['FFC000', '336699', '0EAFE2', '92D050'], 'fmt': '0', 'label_series': ['Ground-mounted', 'Rooftop']},
         {'kind': 'stacked', 'title': 'Solar Capacity Additions by Category, GW', 'cats': acats,
          'series': [(k, add[k]) for k in rows], 'colors': ['FFC000', '336699', '0EAFE2', '92D050'], 'fmt': '0.0', 'label_series': ['Ground-mounted', 'Rooftop']}],
        [f"Solar capacity reached {sum(S[k][-1] for k in rows):.0f}GW in Oct'26: ground-mounted {S['Ground-mounted'][-1]:.0f}GW, rooftop {S['Rooftop'][-1]:.0f}GW, off-grid/KUSUM {S['Off-grid / KUSUM'][-1]:.1f}GW",
         f"FY26 additions of {sum(a[-2] for a in add.values()):.1f}GW were nearly double FY25 ({sum(a[-3] for a in add.values()):.1f}GW), as projects rushed to beat ALMM-II (domestic cells from Jun'26)",
         f"Rooftop is the fastest-growing segment: +{add['Rooftop'][-2]:.1f}GW in FY26 and +{add['Rooftop'][-1]:.1f}GW in 7MFY27, driven by PM Surya Ghar",
         f"7MFY27 ground-mounted additions ({add['Ground-mounted'][-1]:.1f}GW) are running behind last year's pace"],
        SRC_MNRE, note='MNRE category data (Renewables rows 54-57). Mercom utility vs C&I split not used (FY26 utility additions in DB are a round 15,000MW plug).')
    # statewise + rooftop
    ws = WB['Solar - Statewise']
    st = []
    for r in range(4, 41):
        n = ws.cell(r, 1).value or ws.cell(r, 2).value or ws.cell(r, 3).value
        v = ws.cell(r, 52).value  # AZ = Mar-26 total
        if n and isinstance(v, (int, float)): st.append((n, v / 1000))
    st = sorted(st, key=lambda kv: -kv[1])[:10]
    _, _, rm, _, _ = row('Renewables', 55)
    rk = [k for k in MON[idx('Mar-25'):idx('Oct-26') + 1] if rm.get(k)]
    B.slide('Solar', 'Renewables',
        f"Solar by State and Rooftop – Rajasthan and Gujarat hold ~{(st[0][1]+st[1][1])/150.26*100:.0f}% of India's solar; rooftop capacity has doubled since Mar'25 to {rm['Oct-26']/1000:.0f}GW",
        [{'kind': 'bar', 'title': "Solar Installed Capacity by State – Top 10, Mar'26 (GW)", 'cats': [k for k, _ in st],
          'series': [('Solar capacity, GW', [v for _, v in st])], 'fmt': '0.0'},
         {'kind': 'bar', 'title': 'Grid-connected Rooftop Solar Capacity, GW (monthly)', 'cats': rk,
          'series': [('Rooftop solar, GW', [rm[k] / 1000 for k in rk])], 'fmt': '0.0', 'colors': ['FFC000']}],
        [f"Rajasthan ({st[0][1]:.0f}GW) and Gujarat ({st[1][1]:.0f}GW) lead, followed by {st[2][0]}, {st[3][0]} and {st[4][0]}",
         "In FY26, Rajasthan added ~12GW and Gujarat ~8.5GW of ground-mounted solar – where land and RE zones (with transmission) are available",
         f"Rooftop capacity rose from {rm['Mar-25']/1000:.0f}GW (Mar'25) to {rm['Oct-26']/1000:.0f}GW (Oct'26), adding ~1–2GW a month",
         "Concentration in Rajasthan and Gujarat raises transmission and curtailment risk"],
        SRC_MNRE, note="State-wise data as of Mar-26 (Solar - Statewise col AZ). Rooftop: Renewables row 55; Sep-25 missing in DB.")
    # wind
    W = OUT['cap']['Wind']; cats = OUT['cap']['cats']
    wadd = [W[i] - W[i - 1] for i in range(1, len(W))]
    wsw = WB['Wind - Statewise']
    ws_ = sorted([(wsw.cell(r, 2).value, wsw.cell(r, 3).value / 1000) for r in range(2, 39) if isinstance(wsw.cell(r, 3).value, (int, float)) and wsw.cell(r, 3).value > 0], key=lambda kv: -kv[1])[:8]
    B.slide('Wind', 'Renewables',
        f"Wind Capacity – {W[-1]:.1f}GW (Oct'26); additions picked up to {wadd[-2]:.1f}GW in FY26 but remain far below solar; Gujarat and Tamil Nadu hold ~half",
        [{'kind': 'barline', 'title': 'Wind Installed Capacity (GW) and Annual Additions (GW)', 'cats': cats[1:],
          'series': [('Wind capacity, GW', W[1:]), ('Additions, GW', wadd, 'line')], 'fmt': '0', 'line_fmt': '0.0', 'line_min': -15, 'line_max': 8},
         {'kind': 'bar', 'title': "Wind Installed Capacity by State, Mar'26 (GW)", 'cats': [k for k, _ in ws_],
          'series': [('Wind capacity, GW', [v for _, v in ws_])], 'fmt': '0.0', 'colors': ['0EAFE2']}],
        [f"Wind capacity has grown only from {W[0]:.0f}GW (FY16) to {W[-1]:.0f}GW – about 3GW a year on average – against 5–10x that for solar",
         f"FY26 additions of {wadd[-2]:.1f}GW were the highest since FY17; 7MFY27 additions are {wadd[-1]:.1f}GW",
         f"Gujarat ({ws_[0][1]:.1f}GW) and Tamil Nadu ({ws_[1][1]:.1f}GW) lead; good sites are getting scarce, raising tariffs",
         "Wind matters for evening and monsoon-season supply, so hybrid/FDRE tenders keep demand for wind turbines steady"],
        SRC_MNRE, note="Additions for Oct-26 column = Apr-Oct 2026 (7MFY27). State-wise snapshot as of Mar-26 (undated in DB; total matches Mar-26).")
    # wind generation seasonality + awards
    _, _, wm, _, _ = row('Renewables', 37)
    mos = ['Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec', 'Jan', 'Feb', 'Mar']
    fyser = lambda y: [(wm.get(f"{mm}-{(y-1 if i < 9 else y):02d}") or 0) / 1000 or None for i, mm in enumerate(mos)]
    Yw = list(range(2018, 2028))
    B.slide('Wind', 'Renewables',
        "Wind Generation and Auctions – wind output peaks in the monsoon (Jun–Aug); wind awards steady at 2–4GW a year, with tariffs rising to ~Rs3.9/kWh",
        [{'kind': 'bar', 'title': 'Monthly Wind Generation – FY25 vs FY26 vs FY27, bn units', 'cats': mos,
          'series': [('FY25', fyser(25)), ('FY26', fyser(26)), ('FY27', fyser(27))], 'fmt': '0.0', 'colors': ['A5A5A5', '0EAFE2', '336699'], 'label_series': ['FY27']},
         {'kind': 'barline', 'title': 'Vanilla Wind Awarded (GW) and Weighted Tariff (Rs/kWh)', 'cats': [RB.lab(y) for y in Yw],
          'series': [('Wind awarded, GW', [RB.TYPE['Wind'].get(y, 0) / 1000 for y in Yw]), ('Tariff, Rs/kWh', [RB.tariff('Wind', y) for y in Yw], 'line')],
          'fmt': '0.0', 'line_fmt': '0.00', 'line_min': 0, 'line_max': 4.5}],
        ["~55–60% of wind generation comes in May–Sep, when solar output dips in the monsoon – making wind a natural complement",
         f"Wind generation in 7MFY27 is {OUT['gen_ytd7']['Wind'][0]:.0f}bn units, +{pct(OUT['gen_ytd7']['Wind'][0]/OUT['gen_ytd7']['Wind'][1]-1,0)} YoY",
         f"Plain wind awards have stayed at 2–4GW a year since FY19; wind tariffs have risen to Rs{RB.tariff('Wind',2027):.2f}/kWh in 8MFY27",
         "Most new wind demand now comes through hybrid, FDRE and RTC tenders rather than plain wind auctions"],
        SRC_MNRE.replace('Source: ', 'Source: SECI, ') , note='Wind generation: CEA (Renewables row 37), to Oct-26. Wind awards/tariffs from bids master (FY of LoA).')


def part_mfg(B):
    wm = WB['Solar Module Sold (MW)']; wc = WB['Solar Cell Sold (MW)']
    months = [f"{m}-{y}" for y in ('25', '26') for m in ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']][:22]
    mod = [wm.cell(76, c).value for c in range(2, 24)]
    cel = [wc.cell(22, c).value for c in range(2, 24)]
    mp = [(wm.cell(r, 1).value, wm.cell(r, 3).value, wm.cell(r, 6).value) for r in range(100, 113)]
    cp = [(wc.cell(r, 1).value, wc.cell(r, 3).value, wc.cell(r, 6).value) for r in range(44, 53)]
    mt = (wm.cell(114, 2).value, wm.cell(114, 3).value, wm.cell(114, 5).value, wm.cell(114, 6).value)
    ct = (wc.cell(54, 2).value, wc.cell(54, 3).value, wc.cell(54, 5).value, wc.cell(54, 6).value)
    B.slide('Manufacturing', 'Renewables',
        f"DCR Solar Manufacturing – domestic-content module sales up {pct(mt[3]/mt[2]-1,0)} and cell sales up {ct[3]/ct[2]:.1f}x YoY in 7MFY27 as ALMM-II (cells) kicks in",
        [{'kind': 'bar', 'title': 'DCR Module and Cell Sales, MW (monthly)', 'cats': months,
          'series': [('DCR modules sold', mod), ('DCR cells sold', cel)], 'fmt': '#,##0', 'colors': ['336699', 'FFC000'], 'label_series': ['DCR cells sold']},
         {'kind': 'bar', 'title': 'DCR Module and Cell Sales – FY25, FY26, 7MFY26, 7MFY27 (GW)', 'cats': ['FY25', 'FY26', '7MFY26', '7MFY27'],
          'series': [('Modules', [x / 1000 for x in mt]), ('Cells', [x / 1000 for x in ct])], 'fmt': '0.0', 'colors': ['336699', 'FFC000']}],
        [f"DCR module sales rose from {mt[0]/1000:.1f}GW (FY25) to {mt[1]/1000:.1f}GW (FY26); 7MFY27 sales are {mt[3]/1000:.1f}GW (+{pct(mt[3]/mt[2]-1,0)} YoY)",
         f"DCR cell sales grew faster: {ct[1]/1000:.1f}GW in FY26 and {ct[3]/1000:.1f}GW in 7MFY27 ({ct[3]/ct[2]:.1f}x YoY) – monthly cell sales now exceed 1GW",
         "ALMM List-II (domestic cells) applies to projects from Jun'26, so DCR cell demand is set to rise sharply",
         "Domestic cell capacity is still well below module capacity; cells remain the bottleneck and support DCR pricing"],
        SRC_DCR, note="DCR sales per NISE DCR portal (Solar Module Sold / Solar Cell Sold sheets). FY26 modules 17,348MW here vs 16,190MW in DCR sheet - this sheet used. 7M = Apr-Oct.")
    B.slide('Manufacturing', 'Renewables',
        "DCR Market Share – Waaree, Adani and Premier lead 7MFY27 module sales; Premier, Tata Power and Jupiter lead cells",
        [{'kind': 'hbar', 'title': 'DCR Module Sales by Manufacturer – 7MFY27, MW', 'cats': [k for k, _, _ in sorted(mp, key=lambda x: x[2])],
          'series': [('7MFY27', [v for _, _, v in sorted(mp, key=lambda x: x[2])])], 'fmt': '#,##0'},
         {'kind': 'hbar', 'title': 'DCR Cell Sales by Manufacturer – 7MFY27, MW', 'cats': [k for k, _, _ in sorted(cp, key=lambda x: x[2])],
          'series': [('7MFY27', [v for _, _, v in sorted(cp, key=lambda x: x[2])])], 'fmt': '#,##0', 'colors': ['FFC000']}],
        [f"Module sales: Waaree ({mp[3][2]:,.0f}MW), Adani ({mp[1][2]:,.0f}MW) and Premier ({mp[4][2]:,.0f}MW) lead 7MFY27; Tata Power fell to {mp[0][2]:,.0f}MW from {mp[0][1]:,.0f}MW in FY26",
         f"Cell sales: Premier ({cp[0][2]:,.0f}MW), Tata Power ({cp[4][2]:,.0f}MW) and Jupiter ({cp[3][2]:,.0f}MW) lead; Emmvee ramped up to {cp[8][2]:,.0f}MW",
         "Integrated players (Adani, Tata, Premier, Waaree, ReNew) use most of their cells captively – external cell sales understate their output",
         f"'Others' (many smaller makers) are ~{wm.cell(113, 6).value/mt[3]*100:.0f}% of module sales – a fragmented, oversupplied segment"],
        SRC_DCR, layout='2side', note='Rows 100-113 (modules) and 44-53 (cells) of the Solar Module/Cell Sold sheets. Others excluded from charts.')
