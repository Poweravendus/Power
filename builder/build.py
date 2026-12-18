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

    DIVIDERS = {'Demand': 'Power Demand', 'Capacity': 'Installed Capacity & Generation', 'Thermal': 'Thermal Power – Coal & Gas',
                'Hydro': 'Hydro Power', 'Nuclear': 'Nuclear Power', 'Solar': 'Solar', 'Wind': 'Wind', 'Renewable Auctions': 'Renewable Auctions',
                'Storage': 'Energy Storage – BESS', 'Manufacturing': 'Solar Manufacturing', 'Transmission': 'Transmission',
                'Power Markets': 'Power Markets – IEX'}

    def slide(self, section, icon, headline, charts, comments, source, layout='2stack', note=None):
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
    # ---------- 1. Energy demand ----------
    a, m = o['base_annual'], o['base_monthly']
    B.slide('Demand', 'Demand',
        f"India Energy Demand – after a flat FY26 (+{pct(a['g'][-2],1)}), demand has rebounded to +{pct(a['g'][-1],0)} YoY in 8MFY27",
        [{'kind': 'barline', 'title': 'Base Demand, bn units', 'cats': a['cats'],
          'series': [('Base demand, bn units', a['vals']), ('YoY growth, %', a['g'], 'line')], 'line_min': -0.25, 'line_max': 0.8},
         {'kind': 'barline', 'title': 'Monthly Base Demand, bn units', 'cats': m['cats'],
          'series': [('Base demand, bn units', m['vals']), ('YoY growth, %', m['g'], 'line')], 'line_min': -0.35, 'line_max': 0.9}],
        [f"FY26 demand grew just {pct(a['g'][-2],1)} – the weakest since FY21 – as La Niña brought a mild summer and a good monsoon, cutting cooling and agri pumping load",
         f"Demand has rebounded sharply in FY27: 8MFY27 (Apr–Nov'26) base demand is up {pct(a['g'][-1],1)} YoY, with every month since May'26 growing >10%",
         "FY27 is the mirror image: El Niño brought a hotter summer and a deficient monsoon (drought in the South and Maharashtra), lifting cooling and pumping demand",
         f"Part of this is base effect – on a 2-year basis 8MFY27 demand has grown at a ~5.5% CAGR, in line with the long-run trend"],
        'Source: Central Electricity Authority, IMD, Avendus Spark Research', note='8MFY27 = Apr-Nov 2026, growth vs Apr-Nov 2025. Data: Supply Demand row 9.')
    # ---------- 2. Peak demand ----------
    a, m = o['peak_annual'], o['peak_monthly']
    B.slide('Demand', 'Demand',
        f"India Peak Demand – new record of {a['vals'][-1]:.0f}GW in FY27 (May'26), {pct(a['g'][-1],0)} above the FY26 peak",
        [{'kind': 'barline', 'title': 'Peak Demand, GW', 'cats': a['cats'],
          'series': [('Peak demand, GW', a['vals']), ('YoY growth, %', a['g'], 'line')], 'line_min': -0.25, 'line_max': 0.8},
         {'kind': 'barline', 'title': 'Monthly Peak Demand, GW', 'cats': m['cats'],
          'series': [('Peak demand, GW', m['vals']), ('YoY growth, %', m['g'], 'line')], 'line_min': -0.35, 'line_max': 0.9}],
        [f"Peak demand touched a record {a['vals'][-1]:.1f}GW in May'26 vs {a['vals'][-2]:.1f}GW peak in FY26 and {a['vals'][-3]:.1f}GW in FY25",
         f"FY26 was the first year in over a decade when peak demand fell ({pct(a['g'][-2],1)}) – a weather-driven pause rather than a trend break",
         f"Monthly peaks stayed above 255GW for all of Apr–Oct'26; Jul'26 and Sep'26 peaks were up {pct(m['g'][-5],0)} and {pct(m['g'][-3],0)} YoY",
         f"Over FY15–FY26, peak demand ({pct((a['vals'][-2]/a['vals'][0])**(1/11)-1,1)} CAGR) and energy demand ({pct((o['base_annual']['vals'][-2]/o['base_annual']['vals'][0])**(1/11)-1,1)}) grew at similar rates – the real change is in the timing of the peak (next slides)"],
        SRC_CEA, note='FY27 figure is the highest monthly peak in Apr-Nov 2026.')
    # ---------- 3. Deficits ----------
    a, m = o['deficit_annual'], o['deficit_monthly']
    B.slide('Demand', 'Demand',
        "India Power Deficit – energy and headline peak deficits remain near zero despite record demand",
        [{'kind': 'line', 'title': 'Peak and Energy Deficit, % of demand', 'cats': a['cats'],
          'series': [('Peak deficit, %', a['peak']), ('Energy deficit, %', a['energy'])], 'fmt': '0.0%', 'axis_fmt': '0%', 'colors': ['336699', 'C00000'], 'clean': True, 'show_vaxis': True},
         {'kind': 'bar', 'title': "Monthly Peak Shortage (Peak demand – peak met), GW", 'cats': m['cats'],
          'series': [('Peak shortage, GW', m['peak_gw'])], 'fmt': '0.0', 'colors': ['C00000']}],
        [f"Peak deficit has come down from {pct(a['peak'][2],0)} in FY10 to ~0% in FY25–26; energy deficit is below 0.1%",
         f"At the time of the daily peak, the shortage in FY27 was at most ~{max(m['peak_gw'][-8:]):.1f}GW, even as peak demand hit {o['peak_annual']['vals'][-1]:.0f}GW",
         "But this all-day view hides the evening problem: in non-solar hours, shortages reached up to ~7.7GW in FY27 (see next slides)",
         "At the all-day level, capacity additions, imported-coal plants (Sec. 11) and exchange purchases have kept the grid balanced – the stress is concentrated in the evening"],
        SRC_CEA, note='Peak shortage = peak demand - peak demand met (Supply Demand rows 5,6).')
    from daily_slides import part_daily
    part_daily(B)
    # ---------- 4. State-wise ----------
    st = {k: v for k, v in o['states'].items() if 'Region' not in k and k != 'India' and v['fy26'] and v['ytdp']}
    top = sorted(st.items(), key=lambda kv: -kv[1]['fy26'])[:15]
    reg = [(k, v) for k, v in o['states'].items() if 'Region' in k]
    B.slide('Demand', 'Demand',
        "State-wise Demand – southern states lead the FY27 rebound; Karnataka and Telangana up >20% YoY in 8MFY27",
        [{'kind': 'bar', 'title': 'Base Demand by State – Top 15, FY26 (bn units)', 'cats': [sn(k) for k, _ in top],
          'series': [('FY26 base demand, bn units', [v['fy26'] / 1000 for _, v in top])], 'fmt': '#,##0'},
         {'kind': 'bar', 'title': 'Base Demand Growth by State – FY26 vs 8MFY27 YoY', 'cats': [sn(k) for k, _ in top],
          'series': [('FY26', [v['fy26'] / v['fy25'] - 1 for _, v in top]), ('8MFY27', [v['ytd'] / v['ytdp'] - 1 for _, v in top])],
          'fmt': '0%', 'colors': ['A5A5A5', '336699']}],
        ["Top-5 states (Maharashtra, UP, Gujarat, Tamil Nadu, Rajasthan) account for ~45% of India's demand"] +
        [f"8MFY27 growth by region: " + ", ".join(f"{k.replace(' Region','')} {pct(v['ytd']/v['ytdp']-1,0)}" for k, v in reg if 'North-Eastern' not in k)] +
        ["Southern states lead – Karnataka, Telangana and Andhra Pradesh – where the 2026 monsoon failed (rainfall 18–30% below normal) and agri pumping load surged",
         "UP, West Bengal and Rajasthan grew slower at 7–8% YoY"],
        SRC_CEA, note='Shares computed on FY26 all-India base demand.')
    # ---------- 4b. Monsoon vs demand ----------
    rain = {'Karnataka': -30, 'Andhra P.': -25, 'Telangana': -18, 'Maharashtra': -19, 'Tamil Nadu': -20, 'Rajasthan': -22, 'Punjab': -40,
            'Haryana': -23, 'Gujarat': -10, 'Madhya P.': -4, 'U.P.': 8, 'Bihar': -32, 'West Bengal': 1, 'Orissa': 29, 'Chhattisgarh': 5,
            'Kerala': -28, 'Delhi': 4, 'Jharkhand': -4, 'Uttarakhand': 9}
    pts = [(rain[k] / 100, o['states'][k]['ytd'] / o['states'][k]['ytdp'] - 1, sn(k)) for k in rain]
    dry = [p_ for p_ in pts if p_[0] <= -0.15]; wet = [p_ for p_ in pts if p_[0] >= 0]
    avg = lambda L: sum(x[1] for x in L) / len(L)
    B.slide('Demand', 'Demand',
        f"Monsoon and Demand – states hit by the 2026 drought grew demand faster ({pct(avg(dry),0)} avg) than states with normal/surplus rain ({pct(avg(wet),0)})",
        [{'kind': 'scatter', 'title': '2026 Monsoon Rainfall Deviation vs Base Demand Growth (8MFY27 YoY), by State', 'points': pts,
          'xtitle': 'Rainfall deviation from LPA (Jun–Nov 2026)', 'ytitle': 'Base demand growth, 8MFY27 YoY', 'xmin': -0.45, 'xmax': 0.35, 'ymin': 0, 'ymax': 0.30}],
        [f"Drought states (rainfall ≥15% below normal) grew demand by {pct(avg(dry),0)} on average in 8MFY27, vs {pct(avg(wet),0)} for states with normal or surplus rain",
         "Karnataka (–30% rain, +27% demand), Telangana and Andhra Pradesh stand out – farm pump-sets ran longer to make up for failed rains",
         "UP, West Bengal, Odisha, Chhattisgarh and Delhi, all with normal/surplus rain, grew below the all-India average of 12%",
         "Reservoirs in the South are at just 51% of the 10-year normal (Dec'26) – expect elevated agri demand and weak hydro output to persist into the rabi season"],
        'Source: Central Electricity Authority, IMD, Central Water Commission, Avendus Spark Research', layout='1',
        note='Rainfall deviation = deficit/surplus vs long period average over the last 6 months to Dec-26, as published in Avendus Spark Strategy (Dec-26). Demand growth = Apr-Nov 2026 vs Apr-Nov 2025 (Supply Demand sheet).')
    # ---------- 5. Installed capacity ----------
    c = o['cap']; cats = c['cats']
    B.slide('Capacity', 'Capacity',
        f"India Installed Capacity – {c['Total'][-1]:.0f}GW (Oct'26); solar is now {pct(c['Solar'][-1]/c['Total'][-1],0)} of capacity and non-fossil share is {pct(o['nonfossil'][-1],0)}",
        [{'kind': 'stacked', 'title': 'India Installed Capacity by Source, GW', 'cats': cats,
          'series': [('Coal & Lignite', c['Coal & Lignite']), ('Gas & Diesel', c['Gas & Diesel']), ('Hydro', c['Hydro']), ('Nuclear', c['Nuclear']),
                     ('Solar', c['Solar']), ('Wind', c['Wind']), ('Other RE', c['Other RE'])],
          'colors': ['336699', 'A5A5A5', '0A83A9', '7030A0', 'FFC000', '0EAFE2', '92D050'], 'label_series': ['Coal & Lignite', 'Solar', 'Wind']},
         {'kind': 'bar', 'title': 'Non-fossil Share in Installed Capacity (Hydro + Nuclear + RE), %', 'cats': cats,
          'series': [('Non-fossil share, %', o['nonfossil'])], 'fmt': '0%'}],
        [f"India's installed capacity has grown from {c['Total'][0]:.0f}GW in FY16 to {c['Total'][-1]:.0f}GW in Oct'26",
         f"Solar capacity is up {c['Solar'][-1]/c['Solar'][0]:.0f}x to {c['Solar'][-1]:.0f}GW, and is now {c['Solar'][-1]/c['Total'][-1]*100:.0f}% of capacity; coal is {c['Coal & Lignite'][-1]:.0f}GW ({c['Coal & Lignite'][-1]/c['Total'][-1]*100:.0f}%)",
         f"Non-fossil capacity share has risen to {pct(o['nonfossil'][-1],0)} (from {pct(o['nonfossil'][0],0)} in FY16) – the 50% target for 2030 was met early in FY26",
         f"Gas capacity fell to ~20GW in Apr'25 as ~5GW was taken off CEA's list"],
        SRC_CEA_MNRE, note='FY-end = March. FY25 uses Mar-25 column (DB FY25 annual column holds Apr-25 values). Other RE = small hydro, biomass, waste-to-energy.')
    # ---------- 6. Additions ----------
    ad = o['add']; yt = o['ytd_add']
    cats = ad['cats'] + ['7MFY27']
    keys = [('Coal & Lignite', '336699'), ('Hydro', '0A83A9'), ('Nuclear', '7030A0'), ('Solar', 'FFC000'), ('Wind', '0EAFE2'), ('Other RE', '92D050')]
    B.slide('Capacity', 'Capacity',
        f"Capacity Additions – a record {sum(ad[k][-1] for k,_ in keys):.0f}GW added in FY26; 7MFY27 additions of ~{sum(yt[k][0] for k,_ in keys):.0f}GW broadly in line with last year",
        [{'kind': 'stacked', 'title': 'Net Capacity Additions by Source, GW', 'cats': cats,
          'series': [(k, ad[k] + [yt[k][0]]) for k, _ in keys], 'colors': [c for _, c in keys], 'fmt': '0', 'label_series': ['Coal & Lignite', 'Solar'], 'totals': True},
         {'kind': 'bar', 'title': "Capacity Additions: 7MFY26 vs 7MFY27 (Apr–Oct), GW", 'cats': [k for k, _ in keys],
          'series': [('7MFY26', [yt[k][1] for k, _ in keys]), ('7MFY27', [yt[k][0] for k, _ in keys])], 'fmt': '0.0', 'colors': ['A5A5A5', '336699']}],
        [f"FY26 saw record net additions of ~{sum(ad[k][-1] for k,_ in keys):.0f}GW, led by solar ({ad['Solar'][-1]:.0f}GW), coal ({ad['Coal & Lignite'][-1]:.1f}GW), wind ({ad['Wind'][-1]:.1f}GW) and hydro ({ad['Hydro'][-1]:.1f}GW)",
         f"In 7MFY27, solar additions ({yt['Solar'][0]:.1f}GW) matched last year; coal ({yt['Coal & Lignite'][0]:.1f}GW vs {yt['Coal & Lignite'][1]:.1f}GW) and hydro ({yt['Hydro'][0]:.1f}GW vs {yt['Hydro'][1]:.1f}GW) slowed",
         "Coal additions remain far below the ~10GW/yr run-rate needed to deliver the government's ~80GW by FY32 plan",
         "Wind additions continue at a modest 3–6GW/yr"],
        SRC_CEA_MNRE, note=f"Net of retirements. FY26 coal/gas exclude the Apr-25 CEA list revision (coal {o['recl']['Coal & Lignite']:.1f}GW, gas {o['recl']['Gas']:.1f}GW). 7MFY27 = Apr-Oct 2026.")
    # ---------- 8. Generation mix ----------
    g = o['gen']; gy = o['gen_ytd']
    keys = [('Coal & Lignite', '336699'), ('Gas', 'A5A5A5'), ('Hydro', '0A83A9'), ('Nuclear', '7030A0'), ('Solar', 'FFC000'), ('Wind', '0EAFE2'), ('Other RE', '92D050')]
    growth = [(k, gy[k][0] / gy[k][1] - 1) for k in ['Coal & Lignite', 'Gas', 'Hydro', 'Nuclear', 'RE', 'Total']]
    B.slide('Capacity', 'Capacity',
        f"Generation Mix – RE share of generation rises to {pct(o['re_share_gen'][-1],0)} in FY26; coal generation up {pct(growth[0][1],0)} in 8MFY27 as demand rebounds",
        [{'kind': 'stacked', 'title': 'Power Generation by Source, bn units', 'cats': g['cats'],
          'series': [(k, g[k]) for k, _ in keys], 'colors': [c for _, c in keys], 'fmt': '#,##0', 'label_series': ['Coal & Lignite'], 'totals': True},
         {'kind': 'bar', 'title': 'Generation Growth by Source – 8MFY27 YoY', 'cats': [k.replace('Coal & Lignite', 'Coal') for k, _ in growth],
          'series': [('8MFY27 YoY growth', [v for _, v in growth])], 'fmt': '0%'}],
        [f"Coal still produces {g['Coal & Lignite'][-1]/g['Total'][-1]*100:.0f}% of India's power (FY26) despite being {o['cap']['Coal & Lignite'][-2]/o['cap']['Total'][-2]*100:.0f}% of capacity",
         f"RE share of generation rose from {pct(o['re_share_gen'][0],0)} (FY16) to {pct(o['re_share_gen'][-1],0)} (FY26); with hydro and nuclear, non-fossil is {pct(o['nf_share_gen'][-1],0)}",
         f"8MFY27: RE +{pct(growth[4][1],0)}, nuclear +{pct(growth[3][1],0)} and coal +{pct(growth[0][1],0)} met the demand rebound; hydro fell {pct(-growth[2][1],0)} on a weaker monsoon vs FY26",
         "Gas generation stays marginal (~1–2%) – used mainly in peak months"],
        SRC_CEA_MNRE, note='Solar/wind from CEA RE generation (Renewables sheet rows 37,41). 8MFY27 = Apr-Nov 2026.')
    # ---------- 9. PLF / CUF ----------
    p = o['plf']; cats = p['cats'][1:]
    coal = p['Coal & Lignite'][1:]
    # FY26 coal PLF: DB annual cell is inconsistent with its own monthly data -> use average of Apr-25..Mar-26
    from mdb import row
    mm = row('PLFs', 9)[2]; ks = list(mm)
    coal[-1] = sum(mm[k] for k in ks[ks.index('Apr-25'):ks.index('Mar-26') + 1]) / 12
    cap = o['cap']
    re_cap = [r / t for r, t in zip(cap['RE'][:-1], cap['Total'][:-1])]
    B.slide('Capacity', 'Capacity',
        f"PLF / CUF by Source – coal PLF fell to {pct(coal[-1],0)} in FY26; RE is {pct(re_cap[-1],0)} of capacity but only {pct(o['re_share_gen'][-1],0)} of generation",
        [{'kind': 'line', 'title': 'PLF / CUF by Source, %', 'cats': cats,
          'series': [('Coal & Lignite', coal), ('Nuclear', p['Nuclear'][1:]), ('Hydro', p['Hydro'][1:]), ('Wind', p['Wind'][1:]), ('Solar', p['Solar'][1:]), ('Gas', p['Gas'][1:])],
          'fmt': '0%', 'colors': ['336699', '7030A0', '0A83A9', '0EAFE2', 'FFC000', 'A5A5A5'], 'clean': True, 'show_vaxis': True, 'vmin': 0, 'vmax': 0.9},
         {'kind': 'bar', 'title': 'Renewables: Share in Capacity vs Share in Generation, %', 'cats': o['gen']['cats'],
          'series': [('Share in capacity', re_cap), ('Share in generation', o['re_share_gen'])], 'fmt': '0%', 'colors': ['FFC000', '336699']}],
        [f"Coal PLF fell to {pct(coal[-1],0)} in FY26 from {pct(coal[-2],0)} in FY25 on weak demand and strong RE/hydro output",
         f"Nuclear runs at {pct(p['Nuclear'][-1],0)}+ and hydro at ~{pct(p['Hydro'][-1],0)}; wind CUF improved to {pct(p['Wind'][-1],0)} in FY26 on a strong wind season",
         f"Solar CUF on CEA data is ~{pct(p['Solar'][-1],0)}; this is understated, as rooftop/off-grid capacity is counted in capacity but not fully in generation",
         f"The gap between RE's capacity share ({pct(re_cap[-1],0)}) and generation share ({pct(o['re_share_gen'][-1],0)}) explains why coal is still needed for the evening peak"],
        SRC_CEA_MNRE, note='CUF = generation / (average of opening and closing capacity x 8,760h). Coal PLF from CEA (PLFs row 9); FY26 coal PLF = average of monthly PLFs because the DB FY26 cell (59.7%) does not match its own monthly data.')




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
            ('Tata Power', 'Tata Power', '92D050'), ('Indigrid Limited', 'IndiGrid', '7030A0'), ('Apraava Energy', 'Apraava', 'ED7D31'), ('Others', 'Others', 'A5A5A5')]
    tc = [r['FY'] if r['FY'] != 'FY27' else '8MFY27' for r in tb]
    tot = lambda r: float(r['Total_Rsbn'])
    B.slide('Transmission', 'Transmission',
        "TBCB Awards – Rs1.1tn awarded in 8MFY27 after a slow FY26; Power Grid has won ~57% by value, Adani Energy Solutions ~15%",
        [{'kind': 'stacked', 'title': 'TBCB Projects Awarded by Developer, Rs bn (estimated project cost)', 'cats': tc,
          'series': [(nm, [float(r[k + '_Rsbn']) for r in tb]) for k, nm, _ in devs], 'colors': [c for *_, c in devs], 'fmt': '#,##0', 'label_series': ['Power Grid', 'Adani Energy Solutions']},
         {'kind': 'stacked', 'vmax': 1.0, 'title': 'Market Share in TBCB Awards by Value, %', 'cats': tc,
          'series': [(nm, [float(r[k + '_Rsbn']) / tot(r) if tot(r) else 0 for r in tb]) for k, nm, _ in devs], 'colors': [c for *_, c in devs], 'fmt': '0%', 'label_series': ['Power Grid', 'Adani Energy Solutions']}],
        [f"TBCB awards peaked at Rs1,567bn in FY25 (46 projects), fell to Rs436bn in FY26 and have rebounded to Rs1,128bn in 8MFY27 (24 projects)",
         "Power Grid has won 57% of FY27 awards by value, including the Barmer-II 6GW HVDC (Rs250bn, Sep'26); Adani Energy Solutions 15%",
         "Under-construction HVDC links: Khavda V-A (PGCIL, Rs330bn), Bhadla–Fatehpur (AESL, Rs250bn), Khavda V-C (AESL, Rs180bn, VSC) and Barmer-II (PGCIL)",
         "Planned HVDC pipeline of ~Rs3.3tn, incl. the 60GW Rajasthan HVDC programme (~Rs2.45tn)"],
        SRC_TR, note='Values are NCT/BPC estimated project cost, not winning bid values. Names normalised (PGCIL/Power Grid; Adani Transmission/AESL; Sterlite/Resonia). 8MFY27 to 19-Nov-26.')


if __name__ == '__main__':
    B = Builder('/tmp/claude-0/s/825975579187/scratchpad/out/part12.pptx', '/tmp/claude-0/s/825975579187/scratchpad/out/part12_data.xlsx')
    part12(B)
    from conv import part_conv
    part_conv(B)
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
