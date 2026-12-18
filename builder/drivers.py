"""Part B of Section 1: what is driving power demand."""
SRC_CEA = 'Source: Central Electricity Authority, Avendus Spark Research'
def pct(x, d=0): return f"{x*100:.{d}f}%"
def cagr(a, b, n): return (b / a) ** (1 / n) - 1

def part_drivers(B, o):
    # ---------- Driver 1: who consumes (CEA category data via CleanMax initiation) ----------
    yrs = ['FY19', 'FY20', 'FY21', 'FY22', 'FY23', 'FY24', 'FY25E', 'FY26E']
    seg = {'Industrial': [519, 533, 509, 556, 594, 641, 669, 687], 'Commercial': [98, 106, 87, 97, 117, 129, 135, 136],
           'Domestic': [288, 309, 331, 340, 353, 369, 388, 392], 'Agriculture': [213, 211, 221, 228, 244, 275, 290, 292],
           'Traction & others': [91, 89, 82, 95, 132, 127, 133, 135]}
    tot = [sum(v[i] for v in seg.values()) for i in range(len(yrs))]
    cg = {k: cagr(v[0], v[5], 5) for k, v in seg.items()}; cg['Total'] = cagr(tot[0], tot[5], 5)
    sh = {k: v[5] / tot[5] for k, v in seg.items()}
    B.slide('Demand Drivers', 'Demand',
        f"Demand Mix: Who Consumes – industry is {pct(sh['Industrial'],0)} of consumption, but homes and farms ({pct(sh['Domestic']+sh['Agriculture'],0)}) are the weather-sensitive swing",
        [{'kind': 'stacked', 'title': 'Electricity Consumption by Segment, bn units', 'cats': yrs,
          'series': list(seg.items()), 'colors': ['336699', '0EAFE2', 'FFC000', '92D050', 'A5A5A5'], 'fmt': '#,##0',
          'label_series': ['Industrial', 'Domestic', 'Agriculture'], 'totals': True},
         {'kind': 'bar', 'title': 'Consumption CAGR by Segment, FY19–FY24 (latest actual CEA data)', 'cats': list(cg),
          'series': [('CAGR FY19–24', list(cg.values()))], 'fmt': '0.0%'}],
        [f"Industry is the largest consumer at {pct(sh['Industrial'],0)} (FY24), followed by domestic ({pct(sh['Domestic'],0)}) and agriculture ({pct(sh['Agriculture'],0)}); commercial is {pct(sh['Commercial'],0)}",
         f"Over FY19–FY24, total consumption grew {pct(cg['Total'],1)} a year; traction ({pct(cg['Traction & others'],1)}), commercial ({pct(cg['Commercial'],1)}) and agriculture ({pct(cg['Agriculture'],1)}) grew fastest, industry slowest ({pct(cg['Industrial'],1)})",
         "Domestic and agri demand (~42% combined) move with heat and rainfall – the main reason demand swings year to year",
         "Industrial demand moves with the economy and is the steady base; the drivers that follow explain each segment"],
        'Source: Central Electricity Authority (General Review), Avendus Spark Research',
        note='Consumption basis (ex-losses), utilities + captive; differs from energy-requirement totals. FY25E-FY26E are estimates (CEA category data lags 1-2 years). Data as used in Avendus Spark CleanMax initiation (Sep-26).')
    # ---------- Driver 3: industry and economy ----------
    iip_y = ['FY12', 'FY13', 'FY14', 'FY15', 'FY16', 'FY17', 'FY18', 'FY19', 'FY20', 'FY21', 'FY22', 'FY23', 'FY24', 'FY25', 'FY26']
    iip = [100.0, 101.0, 100.9, 103.7, 107.2, 112.1, 117.1, 121.5, 120.5, 110.4, 123.0, 129.4, 136.9, 142.4, 148.2]
    ig = [None] + [iip[i] / iip[i - 1] - 1 for i in range(1, len(iip))]
    ind = {'Grid – industry without captive plants': [264, 256, 229, 280, 283, 321, 340, 335],
           'Grid imports by captive users': [83, 81, 91, 101, 135, 129, 133, 142],
           'Captive self-generation': [172, 196, 189, 175, 176, 190, 196, 209]}
    a22 = sum(ig[-4:]) / 4; a13 = sum(ig[1:9]) / 8   # FY23-26 vs pre-Covid FY13-20 (excludes FY21 slump and FY22 rebound)
    tind = [sum(v_[i] for v_ in ind.values()) for i in range(6)]          # FY19..FY24 actual
    pg = [tind[i] / tind[i - 1] - 1 for i in range(1, 6)]
    B.slide('Demand Drivers', 'Demand',
        f"Driver 2: Industry – post-Covid, industrial power use has grown slightly faster than industrial output ({pct(sum(pg[2:])/3,1)} vs {pct(sum(ig[10:13])/3,1)} a year, FY22–24); ~30% of it is self-generated off-grid",
        [{'kind': 'bar', 'title': 'Industrial Output (IIP) Growth vs Industrial Electricity Consumption Growth, YoY', 'cats': ['FY20', 'FY21', 'FY22', 'FY23', 'FY24'],
          'series': [('IIP growth', ig[8:13]), ('Industrial electricity consumption growth', pg)], 'fmt': '0%', 'colors': ['A5A5A5', '336699']},
         {'kind': 'stacked', 'title': 'Industrial Electricity Consumption by Source, bn units', 'cats': yrs,
          'series': list(ind.items()), 'colors': ['336699', '0EAFE2', 'A5A5A5'], 'fmt': '#,##0', 'totals': True}],
        [f"FY22–FY24 (post-Covid): industrial power use grew {pct(sum(pg[2:])/3,1)} a year vs {pct(sum(ig[10:13])/3,1)} for industrial output – power demand is keeping pace with, and slightly outgrowing, output",
         f"Including the Covid years (FY19–FY24), power held up better ({pct(cagr(519,641,5),1)} vs {pct(cagr(iip[7],iip[12],5),1)} a year) – likely as continuous-process plants kept running when output fell",
         f"Industrial output growth has also picked up: {pct(a22,1)} a year in FY23–FY26 vs {pct(a13,1)} pre-Covid (FY13–FY20)",
         "~30% of industrial power (~209bn units) is self-generated in captive plants and never appears as grid demand; captive users now buy ~40% from the grid (32% in FY19)"],
        'Source: MoSPI, Central Electricity Authority, Avendus Spark Research',
        note='IIP general index, old base 2011-12=100, compounded from published YoY growth. Industrial consumption by source: CEA data as used in Avendus Spark CleanMax initiation; FY25E-FY26E estimates.')
    # ---------- Driver 4: households and cooling ----------
    ry = ['FY12', 'FY13', 'FY14', 'FY15', 'FY16', 'FY17', 'FY18', 'FY19', 'FY20', 'FY21', 'FY22', 'FY23', 'FY24', 'FY25', 'FY26']
    rac = [3.2, 3.4, 4.0, 4.4, 5.0, 5.5, 6.2, 6.5, 7.0, 5.2, 6.4, 8.4, 9.5, 12.8, 11.3]
    rg = [0.02] + [rac[i] / rac[i - 1] - 1 for i in range(1, len(rac))]
    B.slide('Demand Drivers', 'Demand',
        f"Driver 3: Cooling – room-AC sales have more than doubled since FY16 to {rac[-1]:.1f}mn units; with only ~10% of homes owning an AC, cooling is a key structural driver of peak demand, day and night",
        [{'kind': 'barline', 'title': 'India Room AC Sales Volume (mn units) and YoY Growth', 'cats': ry,
          'series': [('RAC volumes, mn units', rac), ('YoY growth, %', rg, 'line')], 'fmt': '0.0', 'line_min': -0.6, 'line_max': 0.6},
         {'kind': 'bar', 'title': 'Air Conditioner Penetration – % of Households', 'cats': ['USA', 'China', 'India'],
          'series': [('AC penetration', [0.90, 0.80, 0.10])], 'fmt': '0%', 'gap': 150}],
        [f"Room-AC sales grew {pct(cagr(5.0,11.3,10),0)} a year over FY16–FY26 and {pct(cagr(5.2,11.3,5),0)} over FY21–FY26; weak-summer years (FY19, FY24, FY26) show up as slowdowns or dips",
         f"FY26 volumes fell {pct(-rg[-1],0)} on unseasonal rains – the same mild summer that flattened power demand, showing how closely the two move",
         "FY26 sales represent up to ~13–14GW of connected cooling load (11.3mn units × ~1.2kW); part replaces old units, and not all runs at once – but AC load runs through the afternoon and late into the night",
         "AC penetration is ~10% in India vs 80–90% in China and the US – a long runway that will keep pushing up the non-solar peak"],
        'Source: Industry, News articles, Avendus Spark Research',
        note='RAC volumes and penetration as per Avendus Spark consumer durables data. Connected load = units x ~1.2kW average rated input (illustrative); coincident peak impact is lower.')

    # ---------- Emerging loads (from New_Demand_Drivers_Model.xlsx 'Model' sheet, recalculated) ----------
    import openpyxl
    M = openpyxl.load_workbook('/home/user/Power/New_Demand_Drivers_Model.xlsx', data_only=True)['Model']
    g = lambda r, c: M.cell(r, c).value
    DC, DCP, EV, H2C, H2A, TOT = 2, 3, 4, 5, 6, 7
    en, pctd, pk, add_en, gshare = 17, 18, 20, 23, 24
    ev_e3w = g(43, 3) * g(46, 3) / 1e9 / g(en, EV)
    B.slide('Demand Drivers', 'Demand',
        f"Emerging Loads – data centres and EVs are only ~{pct(g(pctd,TOT),1)} of demand today, but already ~{pct(g(gshare,TOT),0)} of each year's demand growth; the data-centre pipeline adds ~{g(pk,DCP):.1f}GW of 24x7 load by 2030",
        [{'kind': 'bar', 'title': "Share of India's Annual Demand Growth Coming from Emerging Loads (one year of additions)", 'cats': ['Data centres', 'Electric vehicles', 'Total'],
          'series': [('Share of annual demand growth', [g(gshare, DC), g(gshare, EV), g(gshare, TOT)])], 'fmt': '0.0%', 'gap': 120},
         {'kind': 'bar', 'title': 'Contribution to the Evening (Non-solar) Peak, GW', 'cats': ['Data centres', 'Electric vehicles', 'Green H2 (grid share)'],
          'series': [('Today', [g(pk, DC), g(pk, EV), g(pk, H2C)]), ('Additional if pipeline / awards are built', [g(pk, DCP), None, g(pk, H2A)])],
          'fmt': '0.0', 'colors': ['A5A5A5', '336699'], 'gap': 80}],
        [f"Small today: data centres (~1.8GW IT) use ~{g(en,DC):.0f}bn units and EVs (~8mn vehicles) ~{g(en,EV):.0f}bn units – together ~{pct(g(pctd,TOT),1)} of India's demand",
         f"But growing fast: one year of additions (~{g(add_en,DC):.1f}bn units from data centres, ~{g(add_en,EV):.1f}bn from EVs) is ~{pct(g(gshare,TOT),0)} of India's average annual demand growth",
         f"Both land where the grid is tight: data centres run 24x7, and EV charging (~{ev_e3w*100:.0f}% of it from e-rickshaws/e3W) is mostly evening/night – ~{g(pk,TOT):.1f}GW at the evening peak today",
         f"The 3.9GW data-centre pipeline to 2030 would add ~{g(en,DCP):.0f}bn units and ~{g(pk,DCP):.1f}GW; green H2 runs mostly on captive RE (grid ~{g(en,H2A):.0f}bn units) – we size these in the growth outlook"],
        'Source: Cushman & Wakefield, Vahan, Autocar Pro, IESA, MNRE, Avendus Spark Research',
        note="From New_Demand_Drivers_Model.xlsx (Model sheet): capacity x oversizing (PUE) x PLF x hours x grid share. DC: 70% utilisation, PUE 1.5. EV: fleet = FY20-26 sales; km/yr, Wh/km by segment. Annual demand growth = FY19-26 average (~62bn units/yr). Pipeline/awards = if fully built, not a forecast.")
