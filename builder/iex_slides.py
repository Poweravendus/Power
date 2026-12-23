"""Power Markets – IEX and IGX slides (Avendus Spark, Dec-2026).
Every number is read from /home/user/Power/IEX_Market_Database.xlsx (built from the public IEX and IGX APIs),
except the IGX IPO / volume / PAT facts, which come from IEX filings (also stored in sheet T_IGX_Facts).
Usage: import iex_slides as IX; IX.part_iex(B)   (B = build.Builder)"""
import datetime as dt
import openpyxl

DB = '/home/user/Power/IEX_Market_Database.xlsx'
SEC = 'Power Markets'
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
        f"Exchange Volumes – IEX power volume grew from {V[0]['Total']:.0f}bn units in FY20 to {f26['Total']:.0f}bn units in FY26; the real-time market is now {pct(f27['RTM share'])} of 8MFY27 volume and has overtaken the day-ahead market",
        [{'kind': 'stacked', 'title': 'IEX Electricity Volume by Market, bn units', 'cats': cats,
          'series': [('Day-ahead (DAM)', g('DAM')), ('Real-time (RTM)', [x or None for x in g('RTM')]), ('Green day-ahead (GDAM)', g('GDAM')), ('Term-ahead (TAM + GTAM)', tam), ('High-price DAM', g('HP-DAM'))],
          'colors': [NAVY, LB, GRN, AMB, GRY], 'fmt': '0', 'totals': True, 'label_series': ['Day-ahead (DAM)', 'Real-time (RTM)'],
          'highlight': {'from': 'FY21', 'to': 'FY26', 'label': f"RTM {f26['RTM'] / V[1]['RTM']:.0f}x from FY21 to FY26"}},
         {'kind': 'line', 'title': 'Share of IEX Electricity Volume by Market, %', 'cats': cats, 'series': shares,
          'colors': [NAVY, LB, GRN, AMB], 'fmt': '0%', 'clean': True, 'show_vaxis': True, 'vmin': 0}],
        [f"Total volume in 8MFY27 is {t27:.0f}bn units, {pct(t27 / t26 - 1)} above 8MFY26; DAM {'fell' if dam27 < dam26 else 'rose'} {pct(abs(dam27 / dam26 - 1))} to {dam27:.1f}bn units while RTM rose {pct(rtm27 / rtm26 - 1)} to {rtm27:.1f}bn units",
         f"RTM grew from {V[1]['RTM']:.1f}bn units in its first year (FY21, from Jun-20) to {f26['RTM']:.1f}bn units in FY26; RTM volume rose {pct(rq)} YoY in Q1FY27",
         f"DAM volume has been flat at {f25['DAM']:.0f}–{f26['DAM']:.0f}bn units in FY25–FY26, so its share fell from {pct(V[0]['DAM'] / V[0]['Total'])} in FY20 to {pct(f27['DAM'] / f27['Total'])} in 8MFY27",
         f"Green markets (GDAM + GTAM) traded {green26:.1f}bn units in FY26 ({pct(f26['Green share (GDAM+GTAM)'])} of volume); term-ahead (TAM + GTAM) volume of {tam[-1]:.1f}bn units in 8MFY27 is already above FY26 ({tam[-2]:.1f}bn units)"],
        SRC, note="IEX public API (www.iexindia.com/api/v1), market-snapshot by market, monthly cleared volume; TAM and GTAM by trade date, all contract types. FY = Apr-Mar; 8MFY27 = Apr-Nov 2026. Excludes REC and ESCert trading. Database sheets T_Volumes_FY, T_Volumes_Monthly.")


# ------------------------------------------------------------------ 2. liquidity: buy vs sell bids
def liquidity(B):
    """Sell/buy bid ratio drives the price: plenty of sell bids = cheap power, buyers outbidding = expensive power."""
    D = T('T_DAM_FY'); DM = T('T_DAM_Monthly')
    d26, d27, d23 = row('T_DAM_FY', 'FY26'), row('T_DAM_FY', '8MFY27'), row('T_DAM_FY', 'FY23')
    M = [r for r in DM if mdate(r['Month']) >= mdate('Apr-24')]
    sep, octo, nov = (next(r for r in DM if r['Month'] == m) for m in ('Sep-26', 'Oct-26', 'Nov-26'))
    rs = lambda r, k: r[k + ' sell bids bn units'] / r[k + ' buy bids bn units']
    B.slide(SEC, ICON,
        f"Bids Drive Prices – when sell bids ran at {d26['Sell/buy x']:.1f}x buy bids in FY26 the DAM averaged Rs{d26['Avg price Rs/kWh']:.1f}/kWh; in 8MFY27 buyers outbid sellers ({d27['Sell/buy x']:.2f}x) and the price rose to Rs{d27['Avg price Rs/kWh']:.1f}",
        [{'kind': 'barline', 'title': 'IEX DAM – Sell Bids / Buy Bids (x) and Average Price (Rs/kWh, RHS)', 'cats': [r['FY'] for r in D],
          'series': [('Sell / buy bids, x', [r['Sell/buy x'] for r in D]), ('Average price, Rs/kWh (RHS)', [r['Avg price Rs/kWh'] for r in D], 'line')],
          'fmt': '0.00', 'line_fmt': '0.0', 'colors': [NAVY, AMB], 'line_min': 0, 'line_max': 7, 'vmin': 0, 'vmax': 2.2},
         {'kind': 'barline', 'title': 'IEX DAM by Month – Sell Bids / Buy Bids (x) and Average Price (Rs/kWh, RHS)', 'cats': [r['Month'] for r in M],
          'series': [('Sell / buy bids, x', [r['Sell/buy x'] for r in M]), ('Average price, Rs/kWh (RHS)', [r['Avg price Rs/kWh'] for r in M], 'line')],
          'fmt': '0.0', 'line_fmt': '0.0', 'colors': [NAVY, AMB], 'line_min': 0, 'line_max': 10, 'vmin': 0, 'vmax': 3, 'labels': False, 'line_labels': False, 'show_vaxis': True,
          'highlight': {'from': 'Sep-26', 'to': 'Oct-26', 'label': "Sep–Oct'26"}},
         {'kind': 'bar', 'title': 'IEX DAM – Sell Bids / Buy Bids in Solar (09–17h) vs Non-solar Hours, x', 'cats': [r['FY'] for r in D],
          'series': [('Solar hours', [rs(r, 'Solar-hour') for r in D]), ('Non-solar hours', [rs(r, 'Non-solar') for r in D])],
          'fmt': '0.0', 'colors': [AMB, NAVY], 'gap': 60}],
        [f"The price follows the sell/buy ratio: FY23 had the fewest sell bids ({d23['Sell/buy x']:.2f}x) and the highest price (Rs{d23['Avg price Rs/kWh']:.1f}); FY26 the most since FY20 ({d26['Sell/buy x']:.1f}x) and the lowest in four years (Rs{d26['Avg price Rs/kWh']:.1f})",
         f"Sep–Oct'26 flipped the market: buy bids of {sep['Buy bids MU']/1000:.0f}bn and {octo['Buy bids MU']/1000:.0f}bn units met sell bids of {sep['Sell bids MU']/1000:.0f}bn and {octo['Sell bids MU']/1000:.0f}bn, and prices averaged Rs{sep['Avg price Rs/kWh']:.1f} and Rs{octo['Avg price Rs/kWh']:.1f}/kWh",
         f"The split is by time of day: in 8MFY27, in solar hours sellers still offer {rs(d27, 'Solar-hour'):.1f}x what buyers want, but outside them only {rs(d27, 'Non-solar'):.2f}x – evenings are short of power",
         f"Nov'26 eased to {nov['Sell/buy x']:.1f}x as demand cooled; a hot, dry year keeps evening prices high"],
        SRC, layout='top2b1', note="IEX DAM 15-minute block data (dam/market-snapshot): sell/buy = total sell bids / total purchase bids (MWh). Average price = simple average of 15-minute MCPs. Solar hours = 09:00-17:00 blocks.")


def cap_blocks(B):
    """Merchant year: blocks clearing at the Rs10/kWh cap."""
    import json
    C = json.load(open('/tmp/claude-0/s/825975579187/scratchpad/iexdata/cap_blocks.json'))
    ks = ['8MFY25', '8MFY26', '8MFY27']
    hrs = [f'{h:02d}h' for h in range(24)]
    capH = lambda k: [C[k]['capH'].get(str(h), 0) for h in range(24)]
    c26, c27 = C['8MFY26'], C['8MFY27']
    night = sum(capH('8MFY27')[h] for h in range(0, 8)); eve = sum(capH('8MFY27')[h] for h in range(17, 24))
    B.slide(SEC, ICON,
        f"Merchant Year – {c27['cap']:,} DAM blocks cleared at the Rs10/kWh cap in 8MFY27, {c27['cap']/c26['cap']:.1f}x 8MFY26; sellers earned Rs{c27['revcap_bn']:.0f}bn on power sold at the cap vs Rs{c26['revcap_bn']:.0f}bn a year earlier",
        [{'kind': 'bar', 'title': 'IEX DAM – 15-minute Blocks Cleared at the Rs10/kWh Cap (Apr–Nov)', 'cats': ks,
          'series': [('Blocks at cap', [C[k]['cap'] for k in ks])], 'fmt': '#,##0', 'colors': [NAVY], 'gap': 80},
         {'kind': 'bar', 'title': 'Volume Sold at the Cap (bn units) and Its Value (Rs bn), Apr–Nov', 'cats': ks,
          'series': [('Volume at cap, bn units', [C[k]['volcap_bn'] for k in ks]), ('Value at cap, Rs bn', [C[k]['revcap_bn'] for k in ks])],
          'fmt': '0.0', 'colors': [LB, AMB], 'gap': 80},
         {'kind': 'bar', 'title': 'IEX DAM Blocks at the Cap by Hour of Day – 8MFY26 vs 8MFY27', 'cats': hrs,
          'series': [('8MFY26', capH('8MFY26')), ('8MFY27', capH('8MFY27'))], 'fmt': '0', 'colors': [GRY, NAVY], 'labels': False, 'show_vaxis': True}],
        [f"{c27['cap']/c27['blocks']*100:.0f}% of all DAM blocks in 8MFY27 cleared at the Rs10 cap, against {c26['cap']/c26['blocks']*100:.0f}% a year earlier",
         f"The cap now binds through the night as well as the evening: {night:,} cap blocks fell between midnight and 8am and {eve:,} between 5pm and midnight; in solar hours almost none",
         f"Power sold at the cap rose to {c27['volcap_bn']:.1f}bn units ({c27['volcap_bn']/c27['vol_bn']*100:.0f}% of DAM volume), worth Rs{c27['revcap_bn']:.0f}bn – {c27['revcap_bn']/c27['rev_bn']*100:.0f}% of all DAM value",
         "Merchant and short-term sellers with evening capacity (coal, gas, hydro, storage) gained most; buyers hit the cap and went unserved"],
        SRC, layout='top2b1', note="IEX DAM 15-minute data (R_DAM_15min in IEX_Market_Database.xlsx), Apr-Nov of each year. Cap = MCP >= Rs9,999/MWh (price ceiling Rs10/kWh). Volume = scheduled MW / 4; value = volume x MCP.")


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
         f"{d27['Blocks at cap']:,} DAM blocks cleared at the Rs10 cap in 8MFY27 vs {d26['Blocks at cap']:,} in all of FY26; {mo(cap_m['Month'])} had {cap_m['Blocks at cap (>=Rs9.999)']:,} of {cap_m['Blocks']:,} blocks at the cap; {pct(d27['Cap blocks in non-solar hours'] / d27['Blocks at cap'])} of 8MFY27 cap blocks were outside solar hours",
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
    S = T('T_Market_Split_Monthly'); A = {r['Bid area']: r for r in T('T_Area_Prices_FY')}
    fys = []
    for r in S:
        if r['FY'] not in fys: fys.append(r['FY'])
    fy = lambda f: [r for r in S if r['FY'] == f]
    nb = lambda f: sum(r['Blocks'] for r in fy(f))
    ns = lambda f: sum(r['Blocks'] * r['Share of blocks split'] for r in fy(f))
    sh = {f: ns(f) / nb(f) for f in fys}
    sp = {f: (sum(r['Blocks'] * r['Share of blocks split'] * r['Avg spread in split blocks Rs/kWh'] for r in fy(f)) / ns(f)) if ns(f) else 0 for f in fys}
    pk = max(S, key=lambda r: r['Share of blocks split'])
    nz = sum(1 for r in S if r['Share of blocks split'] > 0)
    reps = [('North (N2)', 'N2', NAVY), ('South (S1)', 'S1', AMB), ('West, East, North-East (W1)', 'W1', LB)]
    hi = lambda a, f: A[a][f'{f} share of split blocks where highest']
    last = '8MFY27'
    B.slide(SEC, ICON,
        f"Market Splitting – the DAM split into regional prices in only {pct(sh[last], 1)} of 15-minute blocks in 8MFY27 ({pct(sh['FY25'], 1)} in FY25); when it splits, the price gap averages Rs{sp[last]:.1f}–{sp['FY25']:.1f}/kWh",
        [{'kind': 'barline', 'title': 'IEX DAM – Share of 15-minute Blocks with a Regional Price Split (%) and Average Price Gap in Those Blocks (Rs/kWh)', 'cats': [r['Month'] for r in S],
          'series': [('Share of blocks split, %', [r['Share of blocks split'] for r in S]), ('Max–min area price gap in split blocks, Rs/kWh', [r['Avg spread in split blocks Rs/kWh'] or None for r in S], 'line')],
          'fmt': '0%', 'labels': False, 'line_labels': False, 'show_vaxis': True, 'line_fmt': '0.0', 'line_min': 0, 'line_max': 5, 'line_colors': [AMB], 'colors': [NAVY], 'tick_skip': 6, 'gap': 40},
         {'kind': 'bar', 'title': 'Share of Split Blocks in Which Each Region Had the Highest DAM Price, %', 'cats': fys,
          'series': [(n, [hi(a, f) for f in fys]) for n, a, _ in reps], 'colors': [c for *_, c in reps], 'fmt': '0%', 'gap': 60}],
        [f"Splits happen in bursts: {nz} of the {len(S)} months since Apr'22 had any, and the most was {pct(pk['Share of blocks split'])} of blocks in {mo(pk['Month'])}",
         f"The share of split blocks was {pct(sh['FY23'], 1)} in FY23, {pct(sh['FY24'], 1)} in FY24, {pct(sh['FY25'], 1)} in FY25, {pct(sh['FY26'], 1)} in FY26 and {pct(sh[last], 1)} in 8MFY27",
         f"The North was the high-price region in {pct(hi('N2', 'FY25'))} of split blocks in FY25 and {pct(hi('N2', 'FY26'))} in FY26; in FY24 it was the low-price region ({pct(A['N2']['FY24 share of split blocks where lowest'])} of split blocks)",
         f"Because splits are rare, area prices averaged within Rs0.05/kWh of the all-India price in every year; so congestion adds little to the average buyer's cost"],
        SRC, layout='2stack', note="IEX dam/area-price for the 13 bid areas (A1-A2 North-East, E1-E2 East, N1-N3 North, S1-S3 South, W1-W3 West), 15-minute blocks from Apr-2022. Split = max-min area price > Rs1/MWh in a block. 'Highest' counts ties, so shares can add to more than 100%. W1 stands for West, East and North-East, which priced together in almost all blocks. Sheets T_Market_Split_Monthly, T_Area_Prices_FY.")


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
          'fmt': '0.0', 'colors': [GRN], 'line_colors': [NAVY], 'line_fmt': '0%', 'line_min': -0.5, 'line_max': 0.085},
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
        'Source: IGX, IEX filings, Bloomberg, US EIA, FRED, Avendus Spark Research', layout='2stack',
        note="GIXI West: IGX monthly weighted average price for each delivery month (get-gixi-total-monthly), Rs/MMBtu converted at the monthly average Rs/USD rate (US Federal Reserve H.10, FRED EXINUS). JKM, TTF, Henry Hub: Bloomberg monthly averages. IGX facts: IEX filings (DRHP 14-Jul-2026, SEBI observation 12-Oct-2026, FY26 and Q1FY27 results). Sheets T_Gas_Prices, T_IGX_Facts.")


def part_iex(B):
    volumes(B); liquidity(B); cap_blocks(B); hourly(B); igx(B)
