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
              ('Standalone BESS', ['Standalone ESS'], '4D4D4D')]
    ser = [(nm, [sum(T[k].get(y, 0) for k in ks) / 1000 for y in Y]) for nm, ks, _ in groups]
    tot = [sum(s[1][i] for s in ser) for i in range(len(Y))]
    stor = [(sum(T[k].get(y, 0) for k in ['Solar + ESS', 'Hybrid + ESS', 'Standalone ESS', 'FDRE', 'RTC', 'Peak Power Supply'])) / 1000 / t for y, t in zip(Y, tot)]
    B.slide('Renewable Auctions', 'Auctions',
        f"RE Awarding – {tot[-1]:.0f}GW awarded in 8MFY27 after {tot[-2]:.0f}GW in FY26; {pct(stor[-1],0)} of awards now carry storage or round-the-clock obligations",
        [{'kind': 'stacked', 'totals': True, 'title': 'Renewable Capacity Awarded by Tender Type, GW', 'cats': cats,
          'series': ser, 'colors': [c for *_, c in groups], 'fmt': '0.0;-0.0;;', 'label_series': ['Vanilla Solar', 'Standalone BESS', 'Hybrid']},
         {'kind': 'bar', 'title': 'Share of Storage-linked / Firm Tenders (FDRE, RTC, Peak, RE+ESS, Standalone BESS) in Awards, %', 'cats': cats,
          'series': [('Storage-linked / firm share', stor)], 'fmt': '0%'}],
        [f"Awards peaked at ~{max(tot):.0f}GW in FY24–FY25 and slowed to {tot[-2]:.0f}GW in FY26 as agencies slowed new tenders; ~44GW of earlier awards still await signed power sale agreements (Ministry of Power)",
         f"The mix has shifted sharply: plain solar awards fell from {ser[0][1][5]:.0f}GW in FY24 to {ser[0][1][7]:.1f}GW in FY26; standalone BESS rose to {ser[5][1][7]:.1f}GW",
         f"In 8MFY27, RTC tenders ({T['RTC'].get(2027,0)/1000:.1f}GW), standalone BESS ({T['Standalone ESS'].get(2027,0)/1000:.1f}GW) and solar+ESS ({T['Solar + ESS'].get(2027,0)/1000:.1f}GW) dominate",
         "Buyers need power at the evening peak, when solar is absent – so storage-linked tenders are now most of what is awarded"],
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
        [{'kind': 'stacked', 'totals': True, 'title': 'Renewable Capacity Awarded by Agency, GW', 'cats': cats,
          'series': [(nm, [AG[k].get(y, 0) / 1000 for y in Y]) for k, nm, _ in ags], 'colors': [c for *_, c in ags], 'fmt': '0.0;-0.0;;', 'label_series': ['SECI', 'NTPC, NHPC, SJVN etc.', 'State agencies']},
         {'kind': 'bar', 'title': 'Capacity-weighted Auction Tariff by Tender Type, Rs/kWh', 'cats': ['Solar', 'Wind', 'Hybrid', 'FDRE', 'RTC', 'Solar + ESS'],
          'series': [(RB.lab(y), [RB.tariff(t_, y) for t_ in ['Solar', 'Wind', 'Hybrid', 'FDRE', 'RTC', 'Solar + ESS']]) for y in (2024, 2025, 2026, 2027)],
          'fmt': '0.00', 'colors': ['D9D9D9', 'A5A5A5', '75A3D1', '336699'], 'gap': 80}],
        [f"State agencies awarded {AG['States'].get(2027,0)/1000:.1f}GW in 8MFY27 – more than SECI and the central PSUs together – led by RTC and BESS tenders",
         f"Solar tariffs fell to Rs{RB.tariff('Solar',2026):.2f}/kWh in FY26; 8MFY27 awards average Rs{RB.tariff('Solar',2027):.2f}/kWh, after domestic-cell rules (ALMM-II) took effect in Jun'26",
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
         (lambda ps: f"PSUs ({', '.join(k for k, _ in ps)}) won {sum(v for _, v in ps)/1000:.1f}GW in 8MFY27, about {sum(v for _, v in ps)/t27*100:.0f}% of awards – coal and thermal PSUs are now among the largest winners")([(k, v) for k, v in RB.share(lambda r: True, (2027,))[0] if NAMES.get(k, k) in ('NTPC', 'NLC', 'SJVN', 'NHPC', 'Coal India', 'NTPC Green')])],
        SRC_BIDS, layout='2side', note="Developer names as normalised in bids master col F; 'Others' catch-all (34GW) excluded from ranking.")


def part_bess(B):
    T = RB.TYPE; Y = list(range(2023, 2028)); cats = [RB.lab(y) for y in Y]
    # standalone MW and MWh (parsed from scheme names; see data map)
    mwh = {2023: 4000, 2024: 500, 2025: 6450, 2026: 21300, 2027: 11572}
    stor_cx = {2023: 125, 2024: 3137, 2025: 7785, 2026: 6315, 2027: 3220}
    sa = [T['Standalone ESS'].get(y, 0) / 1000 for y in Y]
    from bess_hours import hours as _hrs
    re_gwh = {y: 0.0 for y in Y}; re_unst = {y: 0.0 for y in Y}
    for r in RB.ROWS:
        if r['fy'] in Y and r['ctype'] != 'Standalone ESS' and r['stor']:
            try: smw = float(r['stor'])
            except (TypeError, ValueError): continue
            h = _hrs(r['scheme'])
            if h: re_gwh[r['fy']] += smw * h / 1000
            else: re_unst[r['fy']] += smw / 1000
    sa_gwh = sum(mwh.values()) / 1000; re_gwh_t = sum(re_gwh.values()); unst = sum(re_unst.values())
    tot_gw = sum(sa) + sum(stor_cx.values()) / 1000
    AGs = {}
    for r in RB.ROWS:
        if r['ctype'] == 'Standalone ESS' and r['fy'] in Y:
            a = {'SECI': 'SECI', '-States': 'State agencies', '-NTPC, NHPC etc': 'NTPC, NHPC, SJVN etc.'}.get(r['agency'], r['agency'])
            AGs.setdefault(a, {}).setdefault(r['fy'], 0); AGs[a][r['fy']] += r['mw']
    B.slide('Storage', 'Renewables',
        f"BESS Awards – standalone BESS awards rose to {sa[3]:.1f}GW / {mwh[2026]/1000:.0f}GWh in FY26 and {sa[4]:.1f}GW / {mwh[2027]/1000:.1f}GWh in 8MFY27; state agencies now lead",
        [{'kind': 'stacked', 'totals': True, 'title': 'Storage Awarded – Standalone BESS and Storage inside RE Projects, GW', 'cats': cats,
          'series': [('Standalone BESS', sa), ('Storage in RE+ESS / FDRE projects', [stor_cx[y] / 1000 for y in Y])], 'colors': ['336699', 'FFC000'], 'fmt': '0.0;-0.0;;'},
         {'kind': 'stacked', 'totals': True, 'title': 'Storage Awarded, GWh (where the tender states the duration)', 'cats': cats,
          'series': [('Standalone BESS', [mwh[y] / 1000 for y in Y]), ('Storage in RE+ESS / FDRE projects', [re_gwh[y] for y in Y])], 'colors': ['336699', 'FFC000'], 'fmt': '0.0;-0.0;;'}],
        [f"Standalone BESS awards: {sa[2]:.1f}GW / {mwh[2025]/1000:.1f}GWh in FY25, {sa[3]:.1f}GW / {mwh[2026]/1000:.1f}GWh in FY26 and {sa[4]:.1f}GW / {mwh[2027]/1000:.1f}GWh in 8MFY27 – about {mwh[2027]/1000/sa[4]:.1f} hours on average",
         f"Storage inside RE projects (solar+ESS, FDRE, peak) adds {stor_cx[2026]/1000:.1f}GW / {re_gwh[2026]:.0f}GWh (FY26) and {stor_cx[2027]/1000:.1f}GW / {re_gwh[2027]:.0f}GWh (8MFY27) – mostly 4-hour systems",
         f"State agencies won {AGs['State agencies'].get(2026,0)/1000:.1f} of {sa[3]:.1f}GW of standalone awards in FY26 and {AGs['State agencies'].get(2027,0)/1000:.1f} of {sa[4]:.1f}GW in 8MFY27, with central viability-gap funding; a new Rs145bn scheme (Nov-26) funds 30GWh of BESS and 60GWh of pumped storage to FY31",
         f"Since FY23, ~{tot_gw:.0f}GW / {sa_gwh + re_gwh_t:.0f}GWh has been awarded (+{unst:.1f}GW with no stated duration), against 5.3GW / 16.9GWh commissioned by 1-Dec-26"],
        SRC_BIDS.replace(', Avendus', ', Ministry of Power, Avendus'), note='MWh parsed from tender names (not a column in bids master); storage-in-RE GWh = storage MW (bids col L) x hours stated in the tender name (builder/bess_hours.py), tenders with no stated duration excluded from GWh, shown in GW only. Storage-in-RE MW from bids col L; FY25 may include a duplicated 2GW SECI award. VGF: Ministry of Power second tranche 30GWh, Rs54bn (10-Jun-25, PV magazine India / Business Standard); Cabinet approval 4-Nov-26 of Rs14,500cr VGF for 92GWh (30GWh BESS, 60GWh PSP, 2GWh other; FY27-FY31; 40% DCR for BESS) (PM India / DD News / PV magazine). ~20GWh commissioned: slide on BESS commissioning (CEA + Adani Green 8-Dec-26 disclosure).')
    # tariffs + execution
    op_fy = ['FY24', 'FY25', 'FY26', '8MFY27']; op_cum = [0.138, 0.178, 3.352, 16.934]
    owners = [('ACME', 6.635), ('Adani Green', 6.632), ('Pace Digitek', 0.975), ('IndiGrid', 0.900), ('Juniper', 0.695), ('Others', 16.930 - 6.635 - 6.632 - 0.975 - 0.900 - 0.695)]
    B.slide('Storage', 'Renewables',
        "BESS Tariffs – 2-hour tariffs fell to ~Rs0.20mn/MW/month in FY26 (Rs0.25mn in 8MFY27); evening storage now costs ~Rs3.6–4.5/kWh",
        [{'kind': 'bar', 'title': 'Standalone BESS Tariff (capacity-weighted), Rs mn/MW/month', 'cats': ['FY24', 'FY25', 'FY26', '8MFY27'],
          'series': [('2-hour', [0.450, 0.293, 0.200, 0.254]), ('4-hour', [None, 0.441, 0.382, 0.455])], 'fmt': '0.00', 'colors': ['336699', 'FFC000']}],
        ["2-hour tariffs fell from Rs0.45mn/MW/month (FY24) to Rs0.20mn (FY26); 8MFY27 awards average Rs0.25mn",
         "4-hour tariffs are Rs0.38–0.46mn/MW/month – per MWh of storage, about the same as 2-hour (~Rs0.10–0.12mn/MWh/month)",
         f"At Rs0.20–0.25mn/MW/month, a 2-hour system cycling once a day for ~330 days costs ~Rs{2.0e5*12/(2*330*1000):.1f}–{2.5e5*12/(2*330*1000):.1f}/kWh of evening supply, below the 8MFY27 IEX spread of ~Rs4.9/kWh (non-solar Rs7.05 vs solar hours Rs2.12)",
         "Storage is also built at RE plants: Adani's Khavda BESS (25-year contract) eases curtailment; ACME's lets FDRE projects start supplying"],
        SRC_BIDS, layout='1', note='BESS tariffs parsed from bids master col U (mixed text); bare-number units assumed Rs lakh/MW/month - to be confirmed. IEX spread: IEX DAM 8MFY27 average, non-solar hours Rs7.05 vs solar hours (09-17) Rs2.12 (IEX Prices slide data). Adani Khavda BESS 25-yr fixed PPA with private player: Adani Green Oct-26 filing; curtailment: Adani Green Q2FY27 results. ACME: Q2FY27 presentation (BESS enables partial commissioning of ~1.9GW). Commissioned BESS from BESS model Operational sheet (as of 1-Dec-26).')


def _nov26():
    import csv
    rows = list(csv.DictReader(open('/home/user/Power/builder/statewise_RE_2026-11.csv')))
    tot = rows[-1]; st = rows[:-1]
    f = lambda x: float(x) / 1000
    return ({'Ground-mounted': f(tot['Ground']), 'Rooftop': f(tot['Rooftop_incl_PMSG']), 'Hybrid (solar part)': f(tot['Hybrid_solar']),
             'Off-grid / KUSUM': f(tot['Offgrid_KUSUM']), 'Solar': f(tot['Solar_total']), 'Wind': f(tot['Wind'])},
            [(r['State'], f(r['Solar_total']), f(r['Wind'])) for r in st])


def part_solar_wind(B):
    NV, NST = _nov26()
    fy = ['FY20', 'FY21', 'FY22', 'FY23', 'FY24', 'FY25', 'FY26']
    rows = {'Ground-mounted': 54, 'Rooftop': 55, 'Hybrid (solar part)': 56, 'Off-grid / KUSUM': 57}
    S = {}
    for k, r in rows.items():
        _, f, m, _, _ = row('Renewables', r)
        S[k] = [(f[y] or 0) / 1000 for y in fy] + [NV[k]]
        S[k + '_mar26'] = m['Mar-26']
    cats = fy + ['Nov-26']
    add = {k: [S[k][i] - S[k][i - 1] for i in range(2, len(fy))] + [S[k][-1] - S[k][-2]] for k in rows}
    acats = fy[2:] + ['8MFY27']
    B.slide('Solar', 'Renewables',
        f"Solar Installations – a record {sum(a[-2] for a in add.values()):.0f}GW added in FY26; 8MFY27 has already added {sum(a[-1] for a in add.values()):.0f}GW, including a record 6GW in Nov'26",
        [{'kind': 'stacked', 'totals': True, 'title': 'Solar Installed Capacity by Category, GW', 'cats': cats,
          'series': [(k, S[k]) for k in rows], 'colors': ['FFC000', '336699', '0EAFE2', '92D050'], 'fmt': '0;-0;;', 'label_series': ['Ground-mounted', 'Rooftop']},
         {'kind': 'stacked', 'totals': True, 'title': 'Solar Capacity Additions by Category, GW', 'cats': acats,
          'series': [(k, add[k]) for k in rows], 'colors': ['FFC000', '336699', '0EAFE2', '92D050'], 'fmt': '0.0;-0.0;;', 'label_series': ['Ground-mounted', 'Rooftop']}],
        [f"Solar capacity reached {NV['Solar']:.1f}GW in Nov'26: ground-mounted {S['Ground-mounted'][-1]:.0f}GW, rooftop {S['Rooftop'][-1]:.0f}GW, off-grid/KUSUM {S['Off-grid / KUSUM'][-1]:.1f}GW, hybrid (solar part) {NV['Solar']-S['Ground-mounted'][-1]-S['Rooftop'][-1]-S['Off-grid / KUSUM'][-1]:.1f}GW",
         f"FY26 additions of {sum(a[-2] for a in add.values()):.1f}GW were nearly double FY25 ({sum(a[-3] for a in add.values()):.1f}GW), as developers rushed to commission ahead of ALMM-II (domestic cells) from Jun'26",
         f"Rooftop is the fastest-growing segment: +{add['Rooftop'][-2]:.1f}GW in FY26 and +{add['Rooftop'][-1]:.1f}GW in 8MFY27 (3.5GW in Nov'26 alone), driven by PM Surya Ghar",
         f"Ground-mounted additions of {add['Ground-mounted'][-1]:.1f}GW in 8MFY27 are running behind last year's pace"],
        SRC_MNRE, note="MNRE category data (Renewables rows 54-57) to FY26; Nov-26 from MNRE state-wise installed capacity as on 30.11.2026 (builder/statewise_RE_2026-11.csv). 8MFY27 = Nov-26 less Mar-26.")
    # statewise + rooftop
    ws = WB['Solar - Statewise']
    mar = {}
    for r in range(4, 41):
        n = ws.cell(r, 1).value or ws.cell(r, 2).value or ws.cell(r, 3).value
        v = ws.cell(r, 52).value  # AZ = Mar-26 total
        if n and isinstance(v, (int, float)): mar[str(n).strip().lower()] = v / 1000
    st = [(n, v) for n, v, _ in NST]
    gain = sorted([(n, v - mar.get(n.lower(), v)) for n, v in st], key=lambda kv: -kv[1])
    st = sorted(st, key=lambda kv: -kv[1])[:10]
    _, _, rm, _, _ = row('Renewables', 55)
    rk = [k for k in MON[idx('Mar-25'):idx('Oct-26') + 1] if rm.get(k)]
    rv = [rm[k] / 1000 for k in rk] + [NV['Rooftop']]; rk = rk + ['Nov-26']
    B.slide('Solar', 'Renewables',
        f"Solar by State and Rooftop – Rajasthan and Gujarat hold ~{(st[0][1]+st[1][1])/NV['Solar']*100:.0f}% of India's solar; rooftop capacity has more than doubled since Mar'25 to {NV['Rooftop']:.1f}GW",
        [{'kind': 'bar', 'title': "Solar Installed Capacity by State – Top 10, Nov'26 (GW)", 'cats': [k for k, _ in st],
          'series': [('Solar capacity, GW', [v for _, v in st])], 'fmt': '0.0'},
         {'kind': 'bar', 'title': 'Grid-connected Rooftop Solar Capacity, GW (monthly)', 'cats': rk,
          'series': [('Rooftop solar, GW', rv)], 'fmt': '0.0', 'colors': ['FFC000']}],
        [f"Rajasthan ({st[0][1]:.0f}GW) and Gujarat ({st[1][1]:.0f}GW) lead, followed by {st[2][0]}, {st[3][0]} and {st[4][0]}",
         f"In 8MFY27, {gain[0][0]} added {gain[0][1]:.1f}GW and {gain[1][0]} {gain[1][1]:.1f}GW of solar, the most of any states",
         f"Rooftop capacity rose from {rm['Mar-25']/1000:.0f}GW (Mar'25) to {NV['Rooftop']:.1f}GW (Nov'26), usually ~0.5–1.5GW a month (~1GW on average); Nov'26 added a record 3.5GW",
         "PM Surya Ghar (household rooftop subsidy) is behind most of the rooftop growth"],
        SRC_MNRE, note="State-wise data: MNRE state-wise installed capacity as on 30.11.2026 (builder/statewise_RE_2026-11.csv); 8MFY27 state additions = Nov-26 less Mar-26 (Solar - Statewise col AZ). Rooftop: Renewables row 55 to Oct-26, Nov-26 from MNRE (incl. PM Surya Ghar); Sep-25 missing in DB.")
    # wind
    W = OUT['cap']['Wind'][:-1] + [NV['Wind']]; cats = OUT['cap']['cats'][:-1] + ['Nov-26']
    wadd = [W[i] - W[i - 1] for i in range(1, len(W))]
    ws_ = sorted([(n, w) for n, _, w in NST if w > 0.5], key=lambda kv: -kv[1])[:8]
    wsw = WB['Wind - Statewise']
    wmar = {str(wsw.cell(r, 2).value).strip().lower(): wsw.cell(r, 3).value / 1000 for r in range(2, 39) if isinstance(wsw.cell(r, 3).value, (int, float))}
    wg = sorted([(n, w - wmar.get(n.lower(), w)) for n, _, w in NST], key=lambda kv: -kv[1])
    B.slide('Wind', 'Renewables',
        f"Wind Capacity – {W[-1]:.1f}GW (Nov'26); additions picked up to {wadd[-2]:.1f}GW in FY26 but remain far below solar; Gujarat and Tamil Nadu hold ~half",
        [{'kind': 'barline', 'title': 'Wind Installed Capacity (GW) and Annual Additions (GW)', 'cats': cats[1:],
          'series': [('Wind capacity, GW', W[1:]), ('Additions, GW', wadd, 'line')], 'fmt': '0', 'line_fmt': '0.0', 'line_min': -15, 'line_max': 8},
         {'kind': 'bar', 'title': "Wind Installed Capacity by State, Nov'26 (GW)", 'cats': [k for k, _ in ws_],
          'series': [('Wind capacity, GW', [v for _, v in ws_])], 'fmt': '0.0', 'colors': ['0EAFE2']}],
        [f"Wind capacity has grown only from {W[0]:.0f}GW (FY16) to {W[-1]:.0f}GW – about 3GW a year on average – against 5–10x that for solar",
         f"FY26 additions of {wadd[-2]:.1f}GW were the highest on record; 8MFY27 additions are {wadd[-1]:.1f}GW, with only 0.2GW in Nov'26",
         f"Gujarat ({ws_[0][1]:.1f}GW) and Tamil Nadu ({ws_[1][1]:.1f}GW) lead; in 8MFY27, {wg[0][0]} ({wg[0][1]:.1f}GW), {wg[1][0]} ({wg[1][1]:.1f}GW) and {wg[2][0]} ({wg[2][1]:.1f}GW) added the most",
         "Wind tariffs have risen from Rs3.26/kWh (FY24) to Rs3.85/kWh (8MFY27) in plain wind auctions"],
        SRC_MNRE.replace('Source: ', 'Source: SECI/NTPC/NHPC/SJVN auction results, '), note="Capacity to FY26 from CEA/MNRE (data12 cap); Nov-26 and state split from MNRE state-wise installed capacity as on 30.11.2026. Additions for Nov-26 column = Apr-Nov 2026 (8MFY27).")
    # wind generation seasonality + awards
    _, _, wm, _, _ = row('Renewables', 37)
    mos = ['Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec', 'Jan', 'Feb', 'Mar']
    fyser = lambda y: [(wm.get(f"{mm}-{(y-1 if i < 9 else y):02d}") or 0) / 1000 or None for i, mm in enumerate(mos)]
    Yw = list(range(2018, 2028))
    B.slide('Wind', 'Renewables',
        "Wind Generation and Auctions – ~62% of wind output comes in May–Sep; plain wind awards at ~1–4GW a year since FY20, with tariffs rising to Rs3.85/kWh",
        [{'kind': 'bar', 'title': 'Monthly Wind Generation – FY25 vs FY26 vs FY27 (Apr–Oct), bn units', 'cats': mos,
          'series': [('FY25', fyser(25)), ('FY26', fyser(26)), ('FY27', fyser(27))], 'fmt': '0.0', 'colors': ['A5A5A5', '0EAFE2', '336699'], 'label_series': ['FY27']},
         {'kind': 'barline', 'title': 'Plain Wind Awarded (GW) and Weighted Tariff (Rs/kWh)', 'cats': [RB.lab(y) for y in Yw],
          'series': [('Wind awarded, GW', [RB.TYPE['Wind'].get(y, 0) / 1000 for y in Yw]), ('Tariff, Rs/kWh', [RB.tariff('Wind', y) for y in Yw], 'line')],
          'fmt': '0.0', 'line_fmt': '0.00', 'line_min': 0, 'line_max': 4.5}],
        ["~62% of wind generation comes in May–Sep (FY26), when solar output dips in the monsoon – making wind a natural complement",
         f"Wind generation in 7MFY27 is {OUT['gen_ytd7']['Wind'][0]:.0f}bn units, +{pct(OUT['gen_ytd7']['Wind'][0]/OUT['gen_ytd7']['Wind'][1]-1,0)} YoY",
         f"Plain wind awards have stayed at ~1–4GW a year since FY20; wind tariffs have risen to Rs{RB.tariff('Wind',2027):.2f}/kWh in 8MFY27",
         "Most new wind demand now comes through hybrid, FDRE and RTC tenders rather than plain wind auctions"],
        SRC_MNRE.replace('Source: ', 'Source: SECI, ') , note='Wind generation: CEA (Renewables row 37), to Oct-26. Wind awards/tariffs from bids master (FY of LoA).')


def part_mfg(B):
    """DCR sales from the user's NISE file (Solar_modules_and_cells, recalculated copy), Jan-25 to Nov-26."""
    import openpyxl
    W = openpyxl.load_workbook('/home/user/Power/builder/cache/dcr_sales_recalc.xlsx', data_only=True)
    wm, wc = W['Solar Module Sold (MW)'], W['Solar Cell Sold (MW)']
    def find(ws, label, start=1):
        return next(r for r in range(start, ws.max_row + 1) if str(ws.cell(r, 1).value or '').strip().upper() == label.upper())
    mtot, ctot = find(wm, 'TOTAL'), find(wc, 'TOTAL')
    mfy, cfy = find(wm, 'Player', 90), find(wc, 'Player', 40)          # fiscal-year tables
    mfy_t, cfy_t = find(wm, 'Total', mfy), find(wc, 'Total', cfy)
    ncol = max(c for c in range(2, 40) if isinstance(wm.cell(mtot, c).value, (int, float)))
    months = [f"{m}-{y}" for y in ('25', '26') for m in ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']][:ncol - 1]
    nm = len([x for x in months if x.endswith('26') and x[:3] not in ('Jan', 'Feb', 'Mar')])
    P = f'{nm}MFY27'; P0 = f'{nm}MFY26'
    mod = [wm.cell(mtot, c).value for c in range(2, ncol + 1)]
    cel = [wc.cell(ctot, c).value for c in range(2, ncol + 1)]
    mt = tuple(wm.cell(mfy_t, c).value for c in (2, 3, 5, 6)); ct = tuple(wc.cell(cfy_t, c).value for c in (2, 3, 5, 6))
    mp = [(wm.cell(r, 1).value, wm.cell(r, 6).value or 0) for r in range(mfy + 1, mfy_t) if wm.cell(r, 1).value != 'Others']
    cp = [(wc.cell(r, 1).value, wc.cell(r, 6).value or 0) for r in range(cfy + 1, cfy_t) if wc.cell(r, 1).value != 'Others']
    mo_ = wm.cell(mfy_t - 1, 6).value or 0
    mp.sort(key=lambda x: x[1]); cp.sort(key=lambda x: x[1])
    B.slide('Manufacturing', 'Renewables',
        f"DCR Solar Manufacturing – domestic-content module sales up {pct(mt[3]/mt[2]-1,0)} and cell sales up {ct[3]/ct[2]:.1f}x YoY in {P} as ALMM-II (cells) kicks in",
        [{'kind': 'bar', 'title': 'DCR Module and Cell Sales, MW (monthly)', 'cats': months,
          'series': [('DCR modules sold', mod), ('DCR cells sold', cel)], 'fmt': '#,##0', 'colors': ['336699', 'FFC000'], 'label_series': ['DCR cells sold']},
         {'kind': 'bar', 'title': f'DCR Module and Cell Sales – FY25, FY26, {P0}, {P} (GW)', 'cats': ['FY25', 'FY26', P0, P],
          'series': [('Modules', [x / 1000 for x in mt]), ('Cells', [x / 1000 for x in ct])], 'fmt': '0.0', 'colors': ['336699', 'FFC000']}],
        [f"DCR module sales rose from {mt[0]/1000:.1f}GW (FY25) to {mt[1]/1000:.1f}GW (FY26); {P} sales are {mt[3]/1000:.1f}GW (+{pct(mt[3]/mt[2]-1,0)} YoY)",
         f"DCR cell sales grew faster: {ct[1]/1000:.1f}GW in FY26 and {ct[3]/1000:.1f}GW in {P} ({ct[3]/ct[2]:.1f}x YoY) – monthly cell sales now run at ~1GW",
         "ALMM List-II (domestic cells) applies to projects bid after Jun'26 and to C&I and utility projects commissioning from FY28E, so DCR cell demand is set to rise sharply",
         "Domestic cell capacity (30GW in FY26) is far below module capacity (172GW), so DCR modules sell at a premium until new cell lines ramp up"],
        SRC_DCR, note=f"DCR sales per NISE DCR portal (user file Solar_modules_and_cells, Jan-25 to {months[-1]}); fiscal-year tables in the same sheets. {P} = Apr-{months[-1]}.")
    top3 = lambda L: ', '.join(f"{n} ({v:,.0f}MW)" for n, v in L[::-1][:3])
    B.slide('Manufacturing', 'Renewables',
        f"DCR Sales by Manufacturer – {', '.join(n for n, _ in mp[::-1][:2])} and {mp[-3][0]} lead {P} module sales; {', '.join(n for n, _ in cp[::-1][:2])} and {cp[-3][0]} lead cells",
        [{'kind': 'hbar', 'title': f'DCR Module Sales by Manufacturer – {P}, MW', 'cats': [k for k, _ in mp],
          'series': [(P, [v for _, v in mp])], 'fmt': '#,##0'},
         {'kind': 'hbar', 'title': f'DCR Cell Sales by Manufacturer – {P}, MW', 'cats': [k for k, _ in cp],
          'series': [(P, [v for _, v in cp])], 'fmt': '#,##0', 'colors': ['FFC000']}],
        [f"Module sales: {top3(mp)} lead {P}",
         f"Cell sales: {top3(cp)} lead",
         "Integrated players (Adani, Tata, Premier, Waaree, ReNew) use most of their cells captively – external cell sales understate their output",
         f"'Others' (many smaller makers) are ~{mo_/mt[3]*100:.0f}% of module sales – a fragmented, oversupplied segment"],
        SRC_DCR, layout='2side', note='Fiscal-year tables of the Solar Module/Cell Sold sheets (user NISE file). Others = balancing figure.')


