"""Power Markets – IEX and IGX slides (Avendus Spark, Dec-2026).
Every number is read from /home/user/Power/IEX_Market_Database.xlsx (built from the public IEX and IGX APIs),
except the IGX IPO / volume / PAT facts, which come from IEX filings (also stored in sheet T_IGX_Facts).
Usage: import iex_slides as IX; IX.part_iex(B)   (B = build.Builder)"""
import datetime as dt
import openpyxl

DB = '/home/user/Power/IEX_Market_Database.xlsx'
SEC = 'Power Markets – IEX'
ICON = 'Demand'
NAVY, LB, AMB, GRY, GRN, ORG, DGRY = '336699', '0EAFE2', 'FFC000', 'A5A5A5', '92D050', 'ED7D31', '4D4D4D'
SRC = 'Source: IEX, Avendus Spark Research'

_wb = None
_cache = {}


def T(name):
    """Rows of a database sheet as dicts (header on row 5)."""
    global _wb
    if name not in _cache:
        if _wb is None:
            _wb = openpyxl.load_workbook(DB, read_only=True, data_only=True)
        rows = list(_wb[name].iter_rows(min_row=5, values_only=True))
        hdr = rows[0]
        _cache[name] = [{h: (r[i] if i < len(r) else None) for i, h in enumerate(hdr)} for r in rows[1:] if r and r[0] is not None]
    return _cache[name]


def row(name, key, col='FY'):
    return next(r for r in T(name) if r[col] == key)


def mdate(lbl): return dt.datetime.strptime(lbl, '%b-%y').date()
def pct(x, d=0): return f"{x * 100:.{d}f}%"
def mo(lbl): return mdate(lbl).strftime("%b'%y")


def ytd(rows, fy_prev_months, col):
    return sum(r[col] for r in rows if r['Month'] in fy_prev_months)


M8_26 = [f'{m}-25' for m in ('Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov')]
M8_27 = [f'{m}-26' for m in ('Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov')]


# ------------------------------------------------------------------ 1. volumes by market
def volumes(B):
    V = T('T_Volumes_FY'); M = T('T_Volumes_Monthly')
    cats = [r['FY'] for r in V]
    g = lambda c: [r[c] for r in V]
    tam = [r['TAM'] + r['GTAM'] for r in V]
    f25, f26, f27 = row('T_Volumes_FY', 'FY25'), row('T_Volumes_FY', 'FY26'), row('T_Volumes_FY', '8MFY27')
    y = lambda c, ms: sum(r[c] for r in M if r['Month'] in ms) / 1000
    dam26, dam27 = y('DAM', M8_26), y('DAM', M8_27); rtm26, rtm27 = y('RTM', M8_26), y('RTM', M8_27)
    tot = lambda ms: sum(y(c, ms) for c in ('DAM', 'RTM', 'GDAM', 'HP-DAM', 'TAM', 'GTAM'))
    t26, t27 = tot(M8_26), tot(M8_27)
    q1 = lambda c, yy: sum(r[c] for r in M if r['Month'] in (f'Apr-{yy}', f'May-{yy}', f'Jun-{yy}')) / 1000
    rq = q1('RTM', '26') / q1('RTM', '25') - 1
    green26 = f26['GDAM'] + f26['GTAM']
    shares = [('DAM', [r['DAM'] / r['Total'] for r in V]), ('RTM', [r['RTM'] / r['Total'] for r in V]),
              ('Green (GDAM + GTAM)', [(r['GDAM'] + r['GTAM']) / r['Total'] for r in V]), ('Term-ahead (TAM)', [r['TAM'] / r['Total'] for r in V])]
    B.slide(SEC, ICON,
        f"Exchange Volumes – IEX power volume grew from {V[0]['Total']:.0f}bn units in FY20 to {f26['Total']:.0f}bn units in FY26; the real-time market is now {pct(f27['RTM share'])} of volume and has overtaken the day-ahead market",
        [{'kind': 'stacked', 'title': 'IEX Electricity Volume by Market, bn units', 'cats': cats,
          'series': [('Day-ahead (DAM)', g('DAM')), ('Real-time (RTM)', g('RTM')), ('Green day-ahead (GDAM)', g('GDAM')), ('Term-ahead (TAM + GTAM)', tam), ('High-price DAM', g('HP-DAM'))],
          'colors': [NAVY, LB, GRN, AMB, GRY], 'fmt': '0', 'totals': True, 'label_series': ['Day-ahead (DAM)', 'Real-time (RTM)'],
          'highlight': {'from': 'FY21', 'to': 'FY26', 'label': f"RTM {f26['RTM'] / V[1]['RTM']:.0f}x from FY21 to FY26"}},
         {'kind': 'line', 'title': 'Share of IEX Electricity Volume by Market, %', 'cats': cats, 'series': shares,
          'colors': [NAVY, LB, GRN, AMB], 'fmt': '0%', 'clean': True, 'show_vaxis': True, 'vmin': 0}],
        [f"Total volume in 8MFY27 is {t27:.0f}bn units, {pct(t27 / t26 - 1)} above 8MFY26; DAM {'fell' if dam27 < dam26 else 'rose'} {pct(abs(dam27 / dam26 - 1))} to {dam27:.1f}bn units while RTM rose {pct(rtm27 / rtm26 - 1)} to {rtm27:.1f}bn units",
         f"RTM grew from {V[1]['RTM']:.1f}bn units in its first year (FY21, from Jun-20) to {f26['RTM']:.1f}bn units in FY26; RTM volume rose {pct(rq)} YoY in Q1FY27",
         f"DAM volume has been flat at {f25['DAM']:.0f}–{f26['DAM']:.0f}bn units in FY25–FY26, so its share fell from {pct(V[0]['DAM'] / V[0]['Total'])} in FY20 to {pct(f27['DAM'] / f27['Total'])} in 8MFY27",
         f"Green markets (GDAM + GTAM) traded {green26:.1f}bn units in FY26 ({pct(f26['Green share (GDAM+GTAM)'])} of volume); term-ahead volume of {f27['TAM']:.1f}bn units in 8MFY27 is already above FY26 ({f26['TAM']:.1f}bn units)"],
        SRC, note="IEX public API (www.iexindia.com/api/v1), market-snapshot by market, monthly cleared volume; TAM and GTAM by trade date, all contract types. FY = Apr-Mar; 8MFY27 = Apr-Nov 2026. Excludes REC and ESCert trading. Database sheets T_Volumes_FY, T_Volumes_Monthly.")


# ------------------------------------------------------------------ 2. liquidity: buy vs sell bids
def liquidity(B):
    D = T('T_DAM_FY'); R = T('T_RTM_FY'); DM = T('T_DAM_Monthly'); RM = {r['Month']: r for r in T('T_RTM_Monthly')}
    d24, d26, d27 = row('T_DAM_FY', 'FY24'), row('T_DAM_FY', 'FY26'), row('T_DAM_FY', '8MFY27')
    r24, r26, r27 = row('T_RTM_FY', 'FY24'), row('T_RTM_FY', 'FY26'), row('T_RTM_FY', '8MFY27')
    sep, octo = next(r for r in DM if r['Month'] == 'Sep-26'), next(r for r in DM if r['Month'] == 'Oct-26')
    nov = next(r for r in DM if r['Month'] == 'Nov-26')
    sol_unc = d27['Solar-hour sell bids bn units'] - d27['Solar-hour cleared bn units']
    bars = lambda X: [('Buy bids', [r['Buy bids bn units'] for r in X]), ('Sell bids', [r['Sell bids bn units'] for r in X]), ('Cleared volume', [r['Cleared bn units'] for r in X])]
    mc = [mdate(r['Month']) for r in DM]
    B.slide(SEC, ICON,
        f"Liquidity – DAM sell bids reached {d26['Sell/buy x']:.1f}x buy bids in FY26, leaving {d26['Uncleared sell bn units']:.0f}bn units unsold; in 8MFY27 buyers outbid sellers ({d27['Sell/buy x']:.2f}x) as Sep–Oct'26 shortages hit",
        [{'kind': 'bar', 'title': 'IEX DAM – Buy Bids, Sell Bids and Cleared Volume, bn units', 'cats': [r['FY'] for r in D], 'series': bars(D),
          'colors': [NAVY, AMB, LB], 'fmt': '0', 'gap': 60},
         {'kind': 'bar', 'title': 'IEX RTM – Buy Bids, Sell Bids and Cleared Volume, bn units', 'cats': [r['FY'] for r in R], 'series': bars(R),
          'colors': [NAVY, AMB, LB], 'fmt': '0', 'gap': 60},
         {'kind': 'line', 'title': 'Uncleared Sell Bids (sell bids less cleared volume), bn units a month', 'cats': mc,
          'series': [('DAM', [r['Uncleared sell MU'] / 1000 for r in DM]), ('RTM', [RM[r['Month']]['Uncleared sell MU'] / 1000 if r['Month'] in RM else None for r in DM])],
          'colors': [NAVY, LB], 'fmt': '0', 'clean': True, 'show_vaxis': True, 'vmin': 0, 'date_major': 12,
          'highlight': {'from': str(mdate('Sep-26')), 'to': str(mdate('Oct-26')), 'label': "Sep–Oct'26"}}],
        [f"DAM sell bids rose from {d24['Sell bids bn units']:.0f}bn units in FY24 to {d26['Sell bids bn units']:.0f}bn units in FY26, but cleared volume only went from {d24['Cleared bn units']:.0f} to {d26['Cleared bn units']:.0f}bn units; RTM sell bids rose from {r24['Sell bids bn units']:.0f} to {r26['Sell bids bn units']:.0f}bn units",
         f"Most unsold power is daytime: in 8MFY27, {sol_unc:.0f}bn units of the {d27['Uncleared sell bn units']:.0f}bn units of uncleared DAM sell bids were in solar hours (09–17h)",
         f"Sep–Oct'26 flipped the market: DAM buy bids hit {sep['Buy bids MU'] / 1000:.0f}bn and {octo['Buy bids MU'] / 1000:.0f}bn units against sell bids of {sep['Sell bids MU'] / 1000:.0f}bn and {octo['Sell bids MU'] / 1000:.0f}bn units",
         f"Nov'26 is back to sell bids at {nov['Sell/buy x']:.1f}x buy bids; RTM followed the same pattern ({r27['Sell/buy x']:.2f}x in 8MFY27 vs {r26['Sell/buy x']:.1f}x in FY26)"],
        SRC, layout='top2b1', note="IEX 15-minute block data (dam/rtm market-snapshot), volumes MW/4 = MWh. Uncleared sell bids = sell bids - cleared volume. Solar hours = 09:00-17:00 blocks. RTM starts Jun-2020 (FY21 = 10 months). Sheets T_DAM_FY, T_RTM_FY, T_DAM_Monthly, T_RTM_Monthly.")


# ------------------------------------------------------------------ 3. prices
def prices(B):
    D = T('T_DAM_FY'); DM = T('T_DAM_Monthly'); P = T('T_Prices_Monthly')
    d26, d27 = row('T_DAM_FY', 'FY26'), row('T_DAM_FY', '8MFY27'); d23 = row('T_DAM_FY', 'FY23')
    r27 = row('T_RTM_FY', '8MFY27')
    D8 = [r for r in DM if r['FY'] == '8MFY27']
    cap_m = max(D8, key=lambda r: r['Blocks at cap (>=Rs9.999)'])
    lo_m = max(D8, key=lambda r: r['Blocks below Rs2'])
    blocks27 = d27['Blocks']
    B.slide(SEC, ICON,
        f"Prices – DAM averaged Rs{d27['Avg price Rs/kWh']:.1f}/kWh in 8MFY27, but Rs{d27['Solar-hour avg Rs/kWh']:.1f} in solar hours vs Rs{d27['Non-solar avg Rs/kWh']:.1f} outside them; {pct(d27['Blocks at cap'] / blocks27)} of blocks hit the Rs10 cap and {pct(d27['Blocks below Rs2'] / blocks27)} cleared below Rs2",
        [{'kind': 'bar', 'title': 'IEX DAM Average Price – Solar (09–17h) vs Non-solar Hours, Rs/kWh', 'cats': [r['FY'] for r in D],
          'series': [('Solar hours', [r['Solar-hour avg Rs/kWh'] for r in D]), ('Non-solar hours', [r['Non-solar avg Rs/kWh'] for r in D])],
          'colors': [AMB, NAVY], 'fmt': '0.0', 'gap': 60},
         {'kind': 'bar', 'title': 'IEX DAM – 15-minute Blocks a Month at the Rs10 Cap and Below Rs2/kWh', 'cats': [r['Month'] for r in DM],
          'series': [('At Rs10/kWh cap', [r['Blocks at cap (>=Rs9.999)'] for r in DM]), ('Below Rs2/kWh', [r['Blocks below Rs2'] for r in DM])],
          'colors': [ORG, GRN], 'labels': False, 'show_vaxis': True, 'gap': 30, 'tick_skip': 12},
         {'kind': 'line', 'title': 'IEX Monthly Average Price, Rs/kWh', 'cats': [mdate(r['Month']) for r in P],
          'series': [('Day-ahead (DAM)', [r['DAM avg'] for r in P]), ('Real-time (RTM)', [r['RTM avg'] for r in P])],
          'colors': [NAVY, LB], 'fmt': '0', 'clean': True, 'show_vaxis': True, 'vmin': 0, 'date_major': 12}],
        [f"Solar-hour DAM prices fell from Rs{d23['Solar-hour avg Rs/kWh']:.1f}/kWh in FY23 to Rs{d26['Solar-hour avg Rs/kWh']:.1f} in FY26 and stay at Rs{d27['Solar-hour avg Rs/kWh']:.1f} in 8MFY27",
         f"Non-solar prices went the other way: Rs{d26['Non-solar avg Rs/kWh']:.1f}/kWh in FY26 to Rs{d27['Non-solar avg Rs/kWh']:.1f} in 8MFY27, the highest in the series; RTM shows the same split (Rs{r27['Solar-hour avg Rs/kWh']:.1f} vs Rs{r27['Non-solar avg Rs/kWh']:.1f})",
         f"{d27['Blocks at cap']:,} DAM blocks cleared at the Rs10 cap in 8MFY27 vs {d26['Blocks at cap']:,} in all of FY26; {mo(cap_m['Month'])} had {cap_m['Blocks at cap (>=Rs9.999)']:,} of {cap_m['Blocks']:,} blocks at the cap; {pct(d27['Cap blocks in non-solar hours'] / d27['Blocks at cap'])} were outside solar hours",
         f"At the other end, {d27['Blocks below Rs2']:,} blocks cleared below Rs2/kWh in 8MFY27 ({lo_m['Blocks below Rs2']:,} in {mo(lo_m['Month'])}); {pct(d27['Below-Rs2 blocks in solar hours'] / d27['Blocks below Rs2'])} of them were in solar hours"],
        SRC, layout='top2b1', note="IEX 15-minute DAM blocks; average = simple average of block MCPs (matches IEX monthly average). Cap blocks = MCP >= Rs9,999/MWh. Monthly prices from dam/rtm market-snapshot?interval=MONTHLY. Sheets T_DAM_FY, T_DAM_Monthly, T_Prices_Monthly.")


# ------------------------------------------------------------------ 4. hourly profile
def hourly(B):
    H = T('T_Hourly_Profile'); hrs = [r['Hour'][:2] + 'h' for r in H]
    c = lambda col: [r[col] for r in H]
    ev = lambda f: [r[f'DAM {f} price Rs/kWh'] for r in H if 19 <= int(r['Hour'][:2]) <= 22]
    md = lambda f: [r[f'DAM {f} price Rs/kWh'] for r in H if 11 <= int(r['Hour'][:2]) <= 13]
    vol = lambda f, a, b: sum(r[f'DAM {f} cleared GW'] for r in H if a <= int(r['Hour'][:2]) <= b) / (b - a + 1)
    bids = lambda f, k, a, b: sum(r[f'DAM {f} {k} bids GW'] for r in H if a <= int(r['Hour'][:2]) <= b) / (b - a + 1)
    B.slide(SEC, ICON,
        f"Hourly Profile – in 8MFY27 the DAM cleared at Rs{min(md('8MFY27')):.1f}–{max(md('8MFY27')):.1f}/kWh at midday but Rs{min(ev('8MFY27')):.1f}–{max(ev('8MFY27')):.1f} at 19–23h; evening cleared volume halved from FY26 to ~{vol('8MFY27', 19, 22):.0f}GW",
        [{'kind': 'line', 'title': 'IEX DAM Average Price by Hour of Day, Rs/kWh', 'cats': hrs,
          'series': [('FY25', c('DAM FY25 price Rs/kWh')), ('FY26', c('DAM FY26 price Rs/kWh')), ('8MFY27', c('DAM 8MFY27 price Rs/kWh'))],
          'colors': [GRY, LB, NAVY], 'fmt': '0.0', 'clean': True, 'show_vaxis': True, 'vmin': 0},
         {'kind': 'bar', 'title': 'IEX DAM Average Cleared Volume by Hour of Day, GW', 'cats': hrs,
          'series': [('FY25', c('DAM FY25 cleared GW')), ('FY26', c('DAM FY26 cleared GW')), ('8MFY27', c('DAM 8MFY27 cleared GW'))],
          'colors': [GRY, LB, NAVY], 'labels': False, 'show_vaxis': True, 'fmt': '0', 'gap': 40}],
        [f"Midday (11–14h) prices fell from Rs{min(md('FY25')):.1f}–{max(md('FY25')):.1f}/kWh in FY25 to Rs{min(md('8MFY27')):.1f}–{max(md('8MFY27')):.1f} in 8MFY27 as solar sell bids kept growing",
         f"Evening (19–23h) prices rose from Rs{min(ev('FY26')):.1f}–{max(ev('FY26')):.1f}/kWh in FY26 to Rs{min(ev('8MFY27')):.1f}–{max(ev('8MFY27')):.1f} in 8MFY27",
         f"At 19–23h in 8MFY27, buy bids averaged ~{bids('8MFY27', 'buy', 19, 22):.0f}GW against sell bids of ~{bids('8MFY27', 'sell', 19, 22):.0f}GW, so cleared volume fell to ~{vol('8MFY27', 19, 22):.0f}GW from ~{vol('FY26', 19, 22):.0f}GW in FY26",
         f"At 11–14h the reverse holds: ~{bids('8MFY27', 'sell', 11, 13):.0f}GW of sell bids vs ~{bids('8MFY27', 'buy', 11, 13):.0f}GW of buy bids, and cleared volume rose to ~{vol('8MFY27', 11, 13):.0f}GW"],
        SRC, note="IEX DAM 15-minute blocks, simple average by hour of day (hour h = blocks h:00-h:45); FY25 = Apr-24 to Mar-25, FY26 = Apr-25 to Mar-26, 8MFY27 = Apr-Nov 2026. Sheet T_Hourly_Profile.")


# ------------------------------------------------------------------ 5. market splitting
def splitting(B):
    S = T('T_Market_Split_Monthly'); A = T('T_Area_Prices_FY')
    fy = lambda f: [r for r in S if r['FY'] == f]
    avg = lambda rows, c: sum(r[c] * r['Blocks'] for r in rows) / sum(r['Blocks'] for r in rows)
    fys = []
    for r in S:
        if r['FY'] not in fys: fys.append(r['FY'])
    sh = {f: avg(fy(f), 'Share of blocks split') for f in fys}
    sp = {f: avg(fy(f), 'Avg max-min spread Rs/kWh (all blocks)') for f in fys}
    pk = max(S, key=lambda r: r['Avg max-min spread Rs/kWh (all blocks)'])
    last = '8MFY27'
    prem = sorted(((r['Bid area'], r[f'{last} avg premium to all-India MCP Rs/kWh'], r['Region']) for r in A), key=lambda x: x[1])
    hi = sorted(A, key=lambda r: -r[f'{last} share of split blocks where highest'])
    reg = {}
    for r in A: reg.setdefault(r['Region'], []).append(r[f'{last} avg premium to all-India MCP Rs/kWh'])
    regavg = sorted(((k, sum(v) / len(v)) for k, v in reg.items()), key=lambda x: -x[1])
    days27 = avg(fy(last), 'Share of days with a split')
    B.slide(SEC, ICON,
        f"Market Splitting – transmission limits split IEX DAM prices in {pct(sh[last])} of 15-minute blocks in 8MFY27 (vs {pct(sh[fys[0]])} in FY23); {regavg[0][0]} cleared at the highest prices",
        [{'kind': 'barline', 'title': 'IEX DAM – Share of 15-min Blocks with a Price Split (%) and Average Max–Min Area Price Spread (Rs/kWh)', 'cats': [r['Month'] for r in S],
          'series': [('Average max–min spread, Rs/kWh', [r['Avg max-min spread Rs/kWh (all blocks)'] for r in S]), ('Share of blocks split, %', [r['Share of blocks split'] for r in S], 'line')],
          'fmt': '0.0', 'labels': False, 'line_labels': False, 'show_vaxis': True, 'line_min': 0, 'line_max': 1.0, 'line_colors': [AMB], 'colors': [NAVY], 'tick_skip': 6, 'gap': 40},
         {'kind': 'hbar', 'title': f'IEX DAM – Average Area Price Premium to All-India Price by Bid Area, Rs/kWh ({last})', 'cats': [f"{a} ({rg})" for a, _, rg in prem],
          'series': [('Premium, Rs/kWh', [p for _, p, _ in prem])], 'fmt': '0.00', 'colors': [NAVY], 'gap': 40}],
        [f"The share of blocks with a split went from {pct(sh[fys[0]])} in FY23 to {pct(sh['FY26'])} in FY26 and {pct(sh[last])} in 8MFY27; {pct(days27)} of days in 8MFY27 had at least one split block",
         f"The average gap between the highest and lowest bid-area price was Rs{sp[last]:.2f}/kWh in 8MFY27 vs Rs{sp['FY26']:.2f} in FY26; the widest month was {mo(pk['Month'])} at Rs{pk['Avg max-min spread Rs/kWh (all blocks)']:.2f}",
         f"{regavg[0][0]} bid areas averaged Rs{regavg[0][1]:.2f}/kWh above the all-India price in 8MFY27 and {regavg[-1][0]} Rs{-regavg[-1][1]:.2f} below it; {hi[0]['Bid area']} ({hi[0]['Region']}) was the highest-priced area in {pct(hi[0][f'{last} share of split blocks where highest'])} of split blocks",
         "Each split means cheaper power could not flow to where it was needed – a direct case for more inter-regional transmission"],
        SRC, layout='2stack', note="IEX dam/area-price for the 13 bid areas (A1-A2 North-East, E1-E2 East, N1-N3 North, S1-S3 South, W1-W3 West), 15-minute blocks from Apr-2022. Split = max-min area price > Rs1/MWh in a block. Premium = area price - all-India unconstrained MCP, averaged over all blocks. Sheets T_Market_Split_Monthly, T_Area_Prices_FY.")


# ------------------------------------------------------------------ 6. green markets
def green(B):
    G = T('T_Green_FY'); GS = T('T_Green_Solar_Hours'); V = {r['FY']: r for r in T('T_Volumes_FY')}
    cats = [r['FY'] for r in G]
    g26, g27 = row('T_Green_FY', 'FY26'), row('T_Green_FY', '8MFY27'); g23 = row('T_Green_FY', 'FY23')
    s26, s27 = row('T_Green_Solar_Hours', 'FY26'), row('T_Green_Solar_Hours', '8MFY27')
    hp = [r for r in G if r['HP-DAM cleared bn units']]
    src = [('Solar / other RE', 'Sell bids solar/other RE', AMB), ('Non-solar / wind', 'Sell bids non-solar/wind', LB), ('Hydro', 'Sell bids hydro', NAVY), ('Distributed RE', 'Sell bids DRE', GRN)]
    B.slide(SEC, ICON,
        f"Green Markets – GDAM cleared {g26['GDAM cleared bn units']:.1f}bn units in FY26 ({pct(g26['GDAM cleared bn units'] / V['FY26']['Total'])} of IEX volume) at Rs{s26['GDAM solar hrs'] - s26['DAM solar hrs']:.1f}–{s26['GDAM non-solar'] - s26['DAM non-solar']:.1f}/kWh over DAM; buyers bid {g27['GDAM buy bids bn units'] / g27['GDAM sell bids bn units']:.0f}x the green power on offer in 8MFY27",
        [{'kind': 'barline', 'title': 'GDAM Cleared Volume (bn units) and Share of IEX Volume (%)', 'cats': cats,
          'series': [('GDAM cleared, bn units', [r['GDAM cleared bn units'] for r in G]), ('Share of IEX volume, %', [r['GDAM cleared bn units'] / V[r['FY']]['Total'] for r in G], 'line')],
          'fmt': '0.0', 'colors': [GRN], 'line_colors': [NAVY], 'line_fmt': '0%', 'line_min': -0.25, 'line_max': 0.10},
         {'kind': 'bar', 'title': 'GDAM Premium to DAM (simple average price), Rs/kWh', 'cats': [r['FY'] for r in GS],
          'series': [('Solar hours (09–17h)', [r['GDAM solar hrs'] - r['DAM solar hrs'] for r in GS]), ('Non-solar hours', [r['GDAM non-solar'] - r['DAM non-solar'] for r in GS])],
          'colors': [AMB, NAVY], 'fmt': '0.0', 'gap': 60},
         {'kind': 'stacked', 'title': 'GDAM Sell Bids by Source, bn units', 'cats': cats,
          'series': [(n, [r[c] for r in G]) for n, c, _ in src],
          'colors': [c for *_, c in src], 'fmt': '0', 'totals': True, 'label_series': ['Solar / other RE', 'Non-solar / wind']}],
        [f"GDAM volume grew from {g23['GDAM cleared bn units']:.1f}bn units in FY23 to {g26['GDAM cleared bn units']:.1f}bn units in FY26; 8MFY27 is at {g27['GDAM cleared bn units']:.1f}bn units",
         f"Green power sells at a premium to the DAM in both solar hours (Rs{s27['GDAM solar hrs'] - s27['DAM solar hrs']:.1f}/kWh in 8MFY27) and non-solar hours (Rs{s27['GDAM non-solar'] - s27['DAM non-solar']:.1f}/kWh)",
         f"Supply is the limit: buy bids of {g27['GDAM buy bids bn units']:.0f}bn units in 8MFY27 met only {g27['GDAM sell bids bn units']:.0f}bn units of sell bids, most of it solar and other RE",
         f"The high-price DAM, which clears above the Rs10 cap, is small: {hp[-2]['HP-DAM cleared bn units'] * 1000:.0f}MU in FY26 at Rs{hp[-2]['HP-DAM wtd price Rs/kWh']:.1f}/kWh and {hp[-1]['HP-DAM cleared bn units'] * 1000:.0f}MU in 8MFY27 at Rs{hp[-1]['HP-DAM wtd price Rs/kWh']:.1f}/kWh"],
        SRC, layout='top2b1', note="IEX gdam and hpdam market-snapshot (monthly and 15-minute). GDAM from Oct-2021 (FY22 = 6 months). Premium = GDAM minus DAM simple average block price, same blocks. IEX reported GDAM sell bids as solar / non-solar / hydro until mid-Jul-2026 and hydro / wind / other RE / distributed RE after; solar is grouped with other RE and non-solar with wind. Sheets T_Green_FY, T_Green_Solar_Hours.")


# ------------------------------------------------------------------ 7. IGX
def igx(B):
    G = [r for r in T('T_Gas_Prices') if r['GIXI West USD/MMBtu']]
    F = {r['Item']: r['Value'] for r in T('T_IGX_Facts')}
    last = G[-1]; yr = next((r for r in G if r['YYYY-MM'] == f"{int(last['YYYY-MM'][:4]) - 1}{last['YYYY-MM'][4:]}"), None)
    mc = [r['Month'] if isinstance(r['Month'], dt.date) else r['Month'].date() for r in G]
    disc = [r['JKM USD/MMBtu'] - r['GIXI West USD/MMBtu'] for r in G if r['JKM USD/MMBtu']]
    rows = [['IGX DRHP filed (SEBI, BSE)', F['IGX DRHP filed with SEBI and BSE']],
            ['SEBI observation letter', F['SEBI observation letter']],
            ['Offer for sale by IEX', f"{F['Offer for sale by IEX, shares'] / 1e6:.2f}mn shares ({pct(F['Offer for sale, % of IGX equity'], 2)})"],
            ['IEX stake: before / after', f"{pct(F['IEX stake in IGX before OFS'], 2)} / {pct(F['IEX stake in IGX after OFS'])}"],
            ['PNGRB deadline (extended)', F['PNGRB deadline (extended)']],
            ['FY26 volume', f"{F['IGX FY26 volume, mn MMBtu']:.1f}mn MMBtu (+{pct(F['IGX FY26 volume growth YoY'])})"],
            ['FY26 share of India gas use / spot market', f"~{pct(F['IGX share of India gas consumption, FY26'])} / ~{pct(F['IGX share of India spot gas market, FY26'])}"],
            ['FY26 PAT', f"Rs{F['IGX FY26 PAT, Rs mn']:.0f}mn (+{pct(F['IGX FY26 PAT growth YoY'])})"],
            ['Q1FY27 volume / PAT', f"{F['IGX Q1FY27 volume, mn MMBtu']:.1f}mn MMBtu (+{pct(F['IGX Q1FY27 volume growth YoY'], 1)}) / Rs{F['IGX Q1FY27 PAT, Rs mn']:.0f}mn"]]
    B.slide(SEC, ICON,
        f"IGX – IEX is selling {pct(F['Offer for sale, % of IGX equity'], 1)} of the gas exchange in an IPO to meet PNGRB's ownership cap; IGX grew FY26 volume {pct(F['IGX FY26 volume growth YoY'])} and PAT {pct(F['IGX FY26 PAT growth YoY'])}, and its GIXI index (${last['GIXI West USD/MMBtu']:.0f}/MMBtu) tracks Asian LNG",
        [{'kind': 'line', 'title': 'GIXI (IGX West) vs Global Gas Prices, USD/MMBtu (monthly)', 'cats': mc,
          'series': [('GIXI West (India)', [r['GIXI West USD/MMBtu'] for r in G]), ('Asia spot LNG (JKM)', [r['JKM USD/MMBtu'] for r in G]),
                     ('Europe (TTF)', [r['TTF USD/MMBtu'] for r in G]), ('US (Henry Hub)', [r['Henry Hub USD/MMBtu'] for r in G])],
          'colors': [NAVY, AMB, LB, GRY], 'fmt': '0', 'clean': True, 'show_vaxis': True, 'vmin': 0, 'date_major': 6},
         {'kind': 'table', 'title': 'IGX – IPO and Key Numbers', 'header': ['Item', 'Detail'], 'rows': rows, 'widths': [0.45, 0.55], 'font': 7, 'align': [1, 1]}],
        [f"IEX filed IGX's DRHP on {F['IGX DRHP filed with SEBI and BSE']} and received SEBI's observations on {F['SEBI observation letter']}; the offer is an OFS, so IEX receives the proceeds",
         f"PNGRB rules cap IEX's holding at 25%; the OFS takes IEX from {pct(F['IEX stake in IGX before OFS'], 2)} to 25% before the extended deadline of {F['PNGRB deadline (extended)']}",
         f"IGX handles ~{pct(F['IGX share of India spot gas market, FY26'])} of India's spot gas market but only ~{pct(F['IGX share of India gas consumption, FY26'])} of total gas use; Q1FY27 volume rose {pct(F['IGX Q1FY27 volume growth YoY'], 1)}",
         f"GIXI West was ${last['GIXI West USD/MMBtu']:.1f}/MMBtu in {last['Month'].strftime('%b%y') if hasattr(last['Month'], 'strftime') else last['YYYY-MM']}"
         + (f" vs ${yr['GIXI West USD/MMBtu']:.1f} a year earlier" if yr else '') + f", against JKM at ${last['JKM USD/MMBtu']:.1f}; India's traded gas price moves with imported LNG"],
        'Source: IGX, IEX filings, Bloomberg, US Federal Reserve, Avendus Spark Research', layout='2stack',
        note="GIXI West: IGX monthly weighted average price for each delivery month (get-gixi-total-monthly), Rs/MMBtu converted at the monthly average Rs/USD rate (US Federal Reserve H.10, FRED EXINUS). JKM, TTF, Henry Hub: Bloomberg monthly averages. IGX facts: IEX filings (DRHP 14-Jul-2026, SEBI observation 12-Oct-2026, FY26 and Q1FY27 results). Sheets T_Gas_Prices, T_IGX_Facts.")


def part_iex(B):
    volumes(B); liquidity(B); prices(B); hourly(B); splitting(B); green(B); igx(B)
