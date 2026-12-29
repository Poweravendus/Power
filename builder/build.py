"""Builds the industry-section slides. Every chart's data is also written to
Industry_Slides_Data.xlsx (one tab per slide) so each number traces back."""
import sys, openpyxl
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad')
from deckkit import Deck
from openpyxl.styles import Font

SRC_CEA = 'Source: Central Electricity Authority, Avendus Spark Research'
SRC_CEA_MNRE = 'Source: Central Electricity Authority, MNRE, Avendus Spark Research'

class Builder:
    def __init__(self, out_pptx, out_xlsx):
        self.d = Deck('/tmp/claude-0/s/825975579187/scratchpad/ref/dec25.pptx', report_title='India Power – Sector Update')
        self.wb = openpyxl.Workbook(); self.wb.remove(self.wb.active)
        self.n = 0; self.out_pptx, self.out_xlsx = out_pptx, out_xlsx

    DIVIDERS = {'Sector Valuation': 'Sector Valuation – Demand Cycle, Earnings and Interest Rates', 'Demand': 'Power Demand – What is Happening?', 'Demand Drivers': 'Power Demand – What is Driving It?', 'Capacity': 'Installed Capacity & Generation', 'Thermal': 'Thermal Power – Coal & Gas',
                'Hydro': 'Hydro Power', 'Nuclear': 'Nuclear Power', 'Solar': 'Solar', 'Wind': 'Wind', 'Renewable Auctions': 'Renewable Auctions',
                'Storage': 'Energy Storage – BESS', 'Manufacturing': 'Solar Manufacturing', 'Transmission': 'Transmission',
                'Power Markets': 'Power Markets'}

    def import_slides(self, path, label):
        n = self.d.import_slides(path)
        for k in range(n):
            self.n += 1; self.page = getattr(self, 'page', 0) + 1
            ws = self.wb.create_sheet(f"P{self.page:02d}")
            ws['A1'] = f"Page {self.page}: {label} ({k + 1}/{n}) – imported from the user's comps file"; ws['A1'].font = Font(bold=True)
        self._last_section = 'Comps'

    def matrix(self, section, headline, rows, source):
        if section != getattr(self, '_last_section', None):
            self.d.divider(self.DIVIDERS.get(section, section)); self.page = getattr(self, 'page', 0) + 1
            self._last_section = section
        self.n += 1; self.page = getattr(self, 'page', 0) + 1
        self.d.matrix(headline, rows, source)
        ws = self.wb.create_sheet(f"P{self.page:02d}")
        ws['A1'] = f"Page {self.page}: {headline}"; ws['A1'].font = Font(bold=True); ws['A2'] = source
        r = 4
        for theme, _, dev, com, names in rows:
            ws.cell(r, 1, theme).font = Font(bold=True)
            for k, col in enumerate((dev, com, names)):
                for j, b in enumerate(col): ws.cell(r + j, 2 + k, b)
            r += max(len(dev), len(com), len(names)) + 1

    def thoughts(self, section, headline, rows, source):
        if section != getattr(self, '_last_section', None):
            self.d.divider(self.DIVIDERS.get(section, section)); self.page = getattr(self, 'page', 0) + 1
            self._last_section = section
        self.n += 1; self.page = getattr(self, 'page', 0) + 1
        self.d.thoughts(headline, rows, source)
        ws = self.wb.create_sheet(f"P{self.page:02d}")
        ws['A1'] = f"Page {self.page}: {headline}"; ws['A1'].font = Font(bold=True); ws['A2'] = source
        r = 4
        for label, _, bullets in rows:
            ws.cell(r, 1, label).font = Font(bold=True)
            for b in bullets: ws.cell(r, 2, b); r += 1
            r += 1

    def slide(self, section, icon, headline, charts, comments, source, layout='2stack', note=None):
        if getattr(self, 'buffering', False):
            self.buffer.append((section, icon, headline, charts, comments, source, layout, note)); return
        if section != getattr(self, '_last_section', None):
            self.d.divider(self.DIVIDERS.get(section, section)); self.page = getattr(self, 'page', 0) + 1
            self._last_section = section
        self.n += 1; self.page = getattr(self, 'page', 0) + 1
        self.d.add(section, icon, headline, charts, comments, source, layout)
        ws = self.wb.create_sheet(f"P{self.page:02d}")
        ws['A1'] = f"Page {self.page}: {headline}"; ws['A1'].font = Font(bold=True)
        ws['A2'] = source
        if note: ws['A3'] = 'Note: ' + note
        r = 5
        for ch in charts:
            if ch is None: continue
            ws.cell(r, 1, ch.get('title', '')).font = Font(bold=True); r += 1
            if ch.get('kind') == 'scatter':
                for j, h in enumerate([ch['xtitle'], ch['ytitle'], 'Label']): ws.cell(r, j + 1, h)
                r += 1
                for pt in ch['points']:
                    for j, v in enumerate(pt): ws.cell(r, j + 1, v)
                    r += 1
            elif ch.get('kind') == 'bubble':
                for j, h in enumerate(('Group', 'Company', 'X', 'Y', 'Bubble size')): ws.cell(r, j + 1, h)
                r += 1
                for gname, _, pts in ch['groups']:
                    for x, y, z, lab, _ in pts:
                        for j, v in enumerate((gname, lab, x, y, z)): ws.cell(r, j + 1, v)
                        r += 1
            elif ch.get('kind') == 'table':
                for j, h in enumerate(ch['header']): ws.cell(r, j + 1, h)
                r += 1
                for row in ch['rows']:
                    for j, v in enumerate(row): ws.cell(r, j + 1, v)
                    r += 1
            else:
                ws.cell(r, 1, 'Series')
                for j, c in enumerate(ch['cats']): ws.cell(r, j + 2, c)
                r += 1
                for s in ch['series']:
                    ws.cell(r, 1, s[0])
                    for j, v in enumerate(s[1]): ws.cell(r, j + 2, v)
                    r += 1
            r += 2

    def save(self):
        self.d.save(self.out_pptx); self.wb.save(self.out_xlsx)


def pct(x, d=0): return f"{x*100:.{d}f}%"


STATE_NAME = {'U.P.': 'Uttar Pradesh', 'Madhya P.': 'Madhya Pradesh', 'Andhra P.': 'Andhra Pradesh', 'Orissa': 'Odisha', 'Himachal P.': 'Himachal Pradesh'}
sn = lambda k: STATE_NAME.get(k, k)


def part12(B):
    from data12 import OUT, M, MON
    o = OUT
    # Demand section is built in data order, then emitted in story order (what -> why -> where -> peak -> evening -> so-what)
    B.buffering, B.buffer = True, []
    # ---------- 1. Energy demand ----------
    a, m = o['base_annual'], o['base_monthly']
    B.slide('Demand', 'Demand',
        f"India Energy Demand – after a flat FY26 (+{pct(a['g'][-2],1)}), demand is up {pct(a['g'][-1],0)} in 8MFY27; over two years ~5.5% a year, close to trend",
        [{'kind': 'barline', 'highlight': {'from': 'FY26', 'to': '8MFY27', 'label': f"FY26 +{pct(a['g'][-2],1)}, then +{pct(a['g'][-1],0)} in 8MFY27"}, 'title': 'Annual Base Demand, bn units', 'cats': a['cats'],
          'series': [('Base demand, bn units', a['vals']), ('YoY growth, %', a['g'], 'line')], 'line_min': -0.25, 'line_max': 0.8},
         {'kind': 'barline', 'title': 'Monthly Base Demand, bn units', 'cats': m['cats'],
          'series': [('Base demand, bn units', m['vals']), ('YoY growth, %', m['g'], 'line')], 'line_min': -0.35, 'line_max': 0.9}],
        [f"FY26 demand grew just {pct(a['g'][-2],1)} – the weakest since FY21",
         f"Demand has rebounded sharply in FY27: 8MFY27 (Apr–Nov'26) base demand is up {pct(a['g'][-1],1)} YoY, with every month since May'26 growing >10%",
         f"Part of this is base effect – on a 2-year basis (vs 8MFY25) demand has grown 5.5% a year, a little above the ~5% trend (FY20–26: 4.8% a year)",
         f"Oct'26 growth of {pct(m['g'][-2],0)} is flattered by a weak Oct'25 ({pct(m['g'][-14],0)} YoY)"],
        'Source: Central Electricity Authority, Avendus Spark Research. Base demand = energy requirement (CEA)', note='8MFY27 = Apr-Nov 2026, growth vs Apr-Nov 2025. Data: Supply Demand row 9.')
    # ---------- 2. Peak demand ----------
    a, m = o['peak_annual'], o['peak_monthly']
    pm_ = M('Supply Demand', 5); mons = ['Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec', 'Jan', 'Feb', 'Mar']
    def fy_series(fy):
        out = []
        for i, mn in enumerate(mons):
            yy = (fy - 1) % 100 if i < 9 else fy % 100
            k = f'{mn}-{yy:02d}'
            out.append(pm_.get(k) if k in pm_ and pm_.get(k) else None)
        return out
    B.slide('Demand', 'Demand',
        f"India Peak Demand – a record {a['vals'][-1]:.0f}GW in May'26, {pct(a['g'][-1],0)} above the FY26 peak; FY26's dip was a pause, not a trend break",
        [{'kind': 'barline', 'highlight': {'from': '8MFY27', 'to': '8MFY27', 'label': f"Record {a['vals'][-1]:.0f}GW"}, 'title': 'Peak Demand, GW', 'cats': a['cats'],
          'series': [('Peak demand, GW', a['vals']), ('YoY growth, %', a['g'], 'line')], 'line_min': -0.25, 'line_max': 0.8},
         {'kind': 'line', 'title': 'Monthly Peak Demand by Financial Year, GW', 'cats': mons,
          'series': [(f'FY{y}', fy_series(y)) for y in (24, 25, 26, 27)], 'fmt': '0', 'colors': ['BFBFBF', '7F7F7F', '0EAFE2', 'C00000'],
          'clean': True, 'show_vaxis': True, 'vmin': 180, 'vmax': 280}],
        [f"Peak demand touched a record {a['vals'][-1]:.1f}GW in May'26 vs {a['vals'][-2]:.1f}GW peak in FY26 and {a['vals'][-3]:.1f}GW in FY25",
         f"FY26 was the first year in over a decade when peak demand fell ({pct(a['g'][-2],1).replace('-', '‑')}) – a pause rather than a trend break, as FY27 shows",
         f"Monthly peaks stayed above 255GW for all of Apr–Oct'26; Jul'26 and Sep'26 peaks were up {pct(m['g'][-5],0)} and {pct(m['g'][-3],0)} YoY",
         f"Over FY20–26, peak demand ({pct((a['vals'][-2]/a['vals'][a['cats'].index('FY20')])**(1/6)-1,1)} a year) and energy demand ({pct((o['base_annual']['vals'][-2]/o['base_annual']['vals'][o['base_annual']['cats'].index('FY20')])**(1/6)-1,1)}) grew at similar rates"],
        SRC_CEA, note='FY27 figure is the highest monthly peak in Apr-Nov 2026.')
    from daily_slides import part_daily
    part_daily(B)
    # ---------- Drivers: weather (monsoon scatter + state growth) ----------
    st = {k: v for k, v in o['states'].items() if 'Region' not in k and k != 'India' and v['fy26'] and v['ytdp']}
    top = sorted(st.items(), key=lambda kv: -kv[1]['fy26'])[:15]
    reg = [(k, v) for k, v in o['states'].items() if 'Region' in k]
    rain = {'Karnataka': -30, 'Andhra P.': -25, 'Telangana': -18, 'Maharashtra': -19, 'Tamil Nadu': -20, 'Rajasthan': -22, 'Punjab': -40,
            'Haryana': -23, 'Gujarat': -10, 'Madhya P.': -4, 'U.P.': 8, 'Bihar': -32, 'West Bengal': 1, 'Orissa': 29, 'Chhattisgarh': 5,
            'Kerala': -28, 'Delhi': 4, 'Jharkhand': -4, 'Uttarakhand': 9}
    pts = [(rain[k] / 100, o['states'][k]['ytd'] / o['states'][k]['ytdp'] - 1, sn(k)) for k in rain]
    dry = [p_ for p_ in pts if p_[0] <= -0.15]; wet = [p_ for p_ in pts if p_[0] >= 0]
    avg = lambda L: sum(x[1] for x in L) / len(L)
    B.slide('Demand Drivers', 'Demand',
        f"Driver 1: Weather – drought-hit states grew demand {pct(avg(dry),0)} in 8MFY27 vs {pct(avg(wet),0)} for states with above-normal rain",
        [{'kind': 'scatter', 'title': 'Jun–Nov 2026 Rainfall Deviation vs Base Demand Growth (8MFY27 YoY), by State', 'points': pts,
          'xtitle': 'Rainfall vs normal (Jun–Nov 2026)', 'ytitle': 'Demand growth, 8MFY27 YoY', 'xmin': -0.40, 'xmax': 0.40, 'xmajor': 0.10, 'ymin': 0, 'ymax': 0.30, 'label_pos': {'West Bengal': 'left', 'Delhi': 'above', 'Chhattisgarh': 'below', 'Haryana': 'left', 'Kerala': 'left'}}],
        [f"Weather moves demand away from the ~5% trend (FY20–26: 4.8% a year): FY26 +{pct(o['base_annual']['g'][-2],1)} (mild, wet year) and 8MFY27 +{pct(o['base_annual']['g'][-1],0)} (heat, failed monsoon, plus a weak base)",
         f"Drought states (rain ≥15% below normal) grew demand {pct(avg(dry),0)} in 8MFY27 vs {pct(avg(wet),0)} for states with above-normal rain – likely as farm pump-sets ran longer",
         "Karnataka (–30% rain, +27% demand), Telangana (+22%) and Andhra Pradesh (+18%) lead; all surplus-rain states (UP, West Bengal, Odisha and others) grew below the 12% India average",
         "Southern reservoirs are at 51% of normal (Dec'26), so farm load should stay high into the rabi season – a cyclical, not structural, boost"],
        'Source: Central Electricity Authority, IMD, Central Water Commission, Avendus Spark Research', layout='1',
        note='Rainfall deviation = last 6 months to Dec-26 vs LPA, from Avendus Spark Strategy (Dec-26). Demand growth = Apr-Nov 2026 vs Apr-Nov 2025 (Supply Demand sheet).')
    from drivers import part_drivers
    part_drivers(B, o)
    B.buffering = False
    energy, peak, solarnon, shortage, weather, consumption, industry, cooling, newloads = B.buffer
    # Part A: what is happening -> Part B: what is driving it
    for s_ in (energy, peak, solarnon, shortage, consumption, weather, industry, cooling, newloads):
        B.slide(*s_)
    from supply import part_supply
    part_supply(B, o)


SRC_IEX = 'Source: IEX, Avendus Spark Research'
SRC_TR = 'Source: Central Electricity Authority, NCT/BPC (RECPDCL, PFCCL), Avendus Spark Research'

def _csv(name):
    import csv
    return list(csv.DictReader(open('/tmp/claude-0/s/825975579187/scratchpad/agents/' + name)))

def part_markets(B):
    mo = _csv('iex_dam_monthly_computed.csv'); fy = _csv('iex_dam_fy_computed.csv')
    i0 = [r['month'] for r in mo].index('Apr-25'); m = mo[i0:]
    cats = [r['month'] for r in m]; f = lambda r, k: float(r[k])
    fyr = [r for r in fy if r['FY'] in ('FY23', 'FY24', 'FY25', 'FY26', 'FY27')]
    fcat = [r['FY'] if r['FY'] != 'FY27' else '8MFY27' for r in fyr]
    B.slide('Power Markets', 'Demand',
        "IEX Day-Ahead Market – sell bids have run well ahead of buy bids since FY25 (sell/buy 1.7x in FY26), keeping cleared volumes and prices in check",
        [{'kind': 'bar', 'title': 'IEX DAM – Monthly Buy Bids, Sell Bids and Cleared Volume, MU', 'cats': cats,
          'series': [('Buy bids', [f(r, 'buy_bid_MU') for r in m]), ('Sell bids', [f(r, 'sell_bid_MU') for r in m]), ('Cleared volume', [f(r, 'cleared_MCV_MU') for r in m])],
          'colors': ['336699', 'FFC000', '0EAFE2'], 'labels': False, 'show_vaxis': True, 'gap': 60},
         {'kind': 'barline', 'title': 'IEX DAM – Cleared Volume (MU) and Sell/Buy Bid Ratio (x)', 'cats': fcat,
          'series': [('Cleared volume, MU', [f(r, 'cleared_MU') for r in fyr]), ('Sell/buy bid ratio, x', [f(r, 'sell_to_buy') for r in fyr], 'line')],
          'line_fmt': '0.00"x"', 'line_min': -1.5, 'line_max': 2.2}],
        [f"Sell bids on the DAM rose from ~98bn units in FY24 to ~192bn units in FY26 (sell/buy ratio 1.74x), as RE and new coal capacity met weak demand",
         f"Cleared volume grew modestly to {f(fyr[3],'cleared_MU')/1000:.1f}bn units in FY26 (+2% YoY); in 8MFY27 it is {f(fyr[4],'cleared_MU')/1000:.1f}bn units",
         "Sep–Oct'26 is an outlier: buy bids jumped to ~25–27bn units a month (~2x normal) while sell bids fell to ~8–10bn units, pulling the 8MFY27 ratio below 1x",
         "This coincides with record evening shortages in the Grid-India data (up to 7.7GW in Sep'26), so the spike looks genuine; Nov'26 is back to normal (sell/buy 1.4x)"],
        SRC_IEX, layout='2stack', note='Hourly IEX DAM data aggregated by calendar date. 8MFY27 = Apr-Nov 2026; 25-May-26 missing in source.')
    # prices
    B.slide('Power Markets', 'Demand',
        "IEX Prices – daytime solar-hour prices have collapsed to ~Rs2/kWh while evening prices stay high; the gap is the economic case for storage",
        [{'kind': 'line', 'title': 'IEX DAM Monthly Average Price, Rs/kWh', 'cats': cats,
          'series': [('All hours', [f(r, 'avg_MCP_simple_Rs_kWh') for r in m]), ('Solar hours (09–17)', [f(r, 'solar_09_17_avg_MCP_simple') for r in m]),
                     ('Non-solar hours', [f(r, 'nonsolar_avg_MCP_simple') for r in m])], 'fmt': '0.0', 'colors': ['336699', 'FFC000', 'C00000'], 'clean': True, 'show_vaxis': True, 'vmin': 0},
         {'kind': 'bar', 'title': 'IEX DAM Average Price by FY, Rs/kWh', 'cats': fcat,
          'series': [('Solar hours (09–17)', [f(r, 'solar_09_17_avg') for r in fyr]), ('All hours', [f(r, 'avg_MCP_simple') for r in fyr]), ('Non-solar hours', [f(r, 'nonsolar_avg') for r in fyr])],
          'fmt': '0.0', 'colors': ['FFC000', '336699', 'C00000']}],
        [f"Average DAM price fell from Rs{f(fyr[0],'avg_MCP_simple'):.1f}/kWh in FY23 to Rs{f(fyr[3],'avg_MCP_simple'):.1f}/kWh in FY26",
         f"Solar-hour prices fell harder – from Rs{f(fyr[0],'solar_09_17_avg'):.1f} to Rs{f(fyr[3],'solar_09_17_avg'):.1f}/kWh – while non-solar hours averaged Rs{f(fyr[3],'nonsolar_avg'):.1f}/kWh in FY26",
         f"In 8MFY27 the evening premium widened further: non-solar Rs{f(fyr[4],'nonsolar_avg'):.1f} vs solar Rs{f(fyr[4],'solar_09_17_avg'):.1f}/kWh, with {int(f(fyr[4],'hours_MCP_ge_Rs10'))} hours at the Rs10 cap",
         "A Rs4–5/kWh day-evening spread makes 2–4 hour storage viable on arbitrage alone"],
        SRC_IEX, note='Simple average of hourly MCP (matches IEX reported monthly average). Solar hours = 09:00-17:00 blocks.')
    # hourly profile + bid ratio
    hp = _csv('iex_dam_hourly_profile_by_month.csv')
    hrs = [k for k in hp[0].keys() if k != 'month']
    def fyavg(fy_):
        y = int(fy_[2:]) + 2000
        months = [f"{mm}-{str(y-1)[2:]}" for mm in ['Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']] + [f"{mm}-{str(y)[2:]}" for mm in ['Jan', 'Feb', 'Mar']]
        rows = [r for r in hp if r['month'] in months]
        return [sum(float(r[h]) for r in rows) / len(rows) for h in hrs]
    B.slide('Power Markets', 'Demand',
        "Hourly Price Curve – the 'duck curve' has deepened: midday prices fall every year while evening (18–23h) prices stay at Rs5–7/kWh",
        [{'kind': 'line', 'title': 'IEX DAM Average Price by Hour of Day, Rs/kWh', 'cats': [h.split(' - ')[0] + 'h' for h in hrs],
          'series': [('FY24', fyavg('FY24')), ('FY25', fyavg('FY25')), ('FY26', fyavg('FY26'))], 'fmt': '0.0', 'colors': ['A5A5A5', '0EAFE2', '336699'], 'clean': True, 'show_vaxis': True, 'vmin': 0},
         {'kind': 'line', 'title': 'IEX DAM Sell/Buy Bid Ratio – Solar vs Non-solar Hours (x)', 'cats': cats,
          'series': [('Solar hours (09–17)', [f(r, 'solar_sell_to_buy') for r in m]), ('Non-solar hours', [f(r, 'nonsolar_sell_to_buy') for r in m])],
          'fmt': '0.0', 'colors': ['FFC000', '336699'], 'clean': True, 'show_vaxis': True, 'vmin': 0}],
        ["Midday prices bottom out at ~Rs2/kWh in FY26, from ~Rs3–4 in FY24, as solar capacity has more than doubled",
         "Evening prices (18–23h) have fallen far less, and peak at ~Rs5–7/kWh",
         "In solar hours, sell bids run 3–6x buy bids; in non-solar hours the ratio has slipped below 1x for most of FY27 – a daytime glut alongside evening tightness",
         "This shape favours storage, flexible thermal and hydro/PSP over plain solar"],
        SRC_IEX, note='FY averages of monthly hour-of-day average MCP (computed on true dates).')


def part_trans(B):
    t = _csv('trans_target_vs_achievement_annual.csv')
    t = [r for r in t if r['FY'] >= 'FY17' or r['FY'].startswith('YTD')]
    cats = [r['FY'] if not r['FY'].startswith('YTD') else '7MFY27' for r in t]
    f = lambda r, k: float(r[k])
    B.slide('Transmission', 'Transmission',
        "Transmission Execution – line additions lag targets (79% in FY26, 63% in 7MFY27), even as substation capacity additions hit a record",
        [{'kind': 'barline', 'title': 'Transmission Lines (≥220kV): Target vs Achieved, ckm', 'cats': cats,
          'series': [('Target', [f(r, 'lines_target_ckm') for r in t]), ('Achieved', [f(r, 'lines_achieved_ckm') for r in t]), ('Achievement, %', [f(r, 'lines_ach_pct') for r in t], 'line')],
          'line_min': -1.0, 'line_max': 1.3, 'colors': ['A5A5A5', '336699']},
         {'kind': 'barline', 'title': 'Transformation Capacity (≥220kV): Target vs Achieved, MVA', 'cats': cats,
          'series': [('Target', [f(r, 'ss_target_MVA') for r in t]), ('Achieved', [f(r, 'ss_achieved_MVA') for r in t]), ('Achievement, %', [f(r, 'ss_ach_pct') for r in t], 'line')],
          'line_min': -1.0, 'line_max': 2.2, 'colors': ['A5A5A5', '336699']}],
        ["Line additions have missed targets in most years since FY20; FY25 was the weakest (8,830 ckm, 58% of target) and FY26 recovered to 12,139 ckm (79%)",
         "7MFY27 (Apr–Oct'26): 7,176 ckm vs 11,479 target (63%) – right-of-way and land issues remain the main bottleneck",
         "Substation additions are stronger – a record 113,013 MVA in FY26 (90% of target) and 90,220 MVA in 7MFY27",
         "Slow line build-out is a key reason RE projects are stuck waiting for connectivity"],
        SRC_TR, note='FY26 MVA target: 126,007 (annual block) vs 152,002 (sum of monthly targets) in DB - annual block used.')
    tb = _csv('tbcb_awards_by_fy_recomputed.csv')
    tb = [r for r in tb if r['FY'] >= 'FY20']
    devs = [('PGCIL', 'Power Grid', '336699'), ('Adani (AESL)', 'Adani Energy Solutions', 'FFC000'), ('Sterlite/Resonia', 'Resonia (Sterlite)', '0EAFE2'),
            ('Tata Power', 'Tata Power', '92D050'), ('Indigrid Limited', 'IndiGrid', '4D4D4D'), ('Apraava Energy', 'Apraava', 'ED7D31'), ('Others', 'Others', 'A5A5A5')]
    tc = [r['FY'] if r['FY'] != 'FY27' else '8MFY27' for r in tb]
    tot = lambda r: float(r['Total_Rsbn'])
    B.slide('Transmission', 'Transmission',
        "TBCB Awards – Rs1,128bn awarded in 8MFY27 after a slow FY26; Power Grid has won ~57% by value, Adani Energy Solutions ~15%",
        [{'kind': 'stacked', 'title': 'TBCB Projects Awarded by Developer, Rs bn (estimated project cost)', 'cats': tc,
          'series': [(nm, [float(r[k + '_Rsbn']) for r in tb]) for k, nm, _ in devs], 'colors': [c for *_, c in devs], 'fmt': '#,##0', 'label_series': ['Power Grid', 'Adani Energy Solutions']},
         {'kind': 'stacked', 'vmax': 1.0, 'title': 'Market Share in TBCB Awards by Value, %', 'cats': tc,
          'series': [(nm, [float(r[k + '_Rsbn']) / tot(r) if tot(r) else 0 for r in tb]) for k, nm, _ in devs], 'colors': [c for *_, c in devs], 'fmt': '0%', 'label_series': ['Power Grid', 'Adani Energy Solutions']}],
        [f"TBCB awards peaked at Rs1,567bn in FY25 (46 projects), fell to Rs436bn in FY26 and have rebounded to Rs1,128bn in 8MFY27 (24 projects)",
         "Power Grid has won 57% of FY27 awards by value, including the Barmer-II 6GW HVDC (Rs250bn, Sep'26); Adani Energy Solutions 15%",
         "Under-construction HVDC links: Khavda V-A (PGCIL, Rs330bn), Bhadla–Fatehpur (AESL, Rs250bn), Khavda V-C (AESL, Rs180bn, VSC) and Barmer-II (PGCIL)",
         "Planned HVDC pipeline of ~Rs3,300bn, incl. the 60GW Rajasthan HVDC programme (~Rs2,450bn)"],
        SRC_TR, note='Values are NCT/BPC estimated project cost, not winning bid values. Names normalised (PGCIL/Power Grid; Adani Transmission/AESL; Sterlite/Resonia). 8MFY27 to 19-Nov-26.')


if __name__ == '__main__':
    B = Builder('/tmp/claude-0/s/825975579187/scratchpad/out/part12.pptx', '/tmp/claude-0/s/825975579187/scratchpad/out/part12_data.xlsx')
    part12(B)
    from thermal import part_thermal
    from data12 import OUT as _O
    part_thermal(B, _O)
    _orig = B.slide
    B.slide = lambda *a, **k: None if (a and a[0] == 'Thermal') else _orig(*a, **k)   # old thermal slides replaced by thermal.py
    from conv import part_conv
    part_conv(B)
    B.slide = _orig
    import re as _re_unused
    sys.path.insert(0,'/tmp/claude-0/s/825975579187/scratchpad')
    import importlib; REm = importlib.import_module('re_slides')
    REm.part_solar_wind(B)
    REm.part_auctions(B)
    REm.part_bess(B)
    REm.part_mfg(B)
    part_trans(B)
    part_markets(B)
    B.save()
    print('slides', B.n)
