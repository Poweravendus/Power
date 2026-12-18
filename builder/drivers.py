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

    # ---------- Driver 4: new loads (from New_Demand_Drivers_Model.xlsx, recalculated) ----------
    import openpyxl
    wb = openpyxl.load_workbook('/home/user/Power/New_Demand_Drivers_Model.xlsx', data_only=True)
    S = wb['Summary']; E = wb['EV']
    rows = {S.cell(r, 1).value: [S.cell(r, c).value for c in range(2, 9)] for r in range(5, 9)}
    dc, ev, h2, tot = rows['Data centres'], rows['Electric vehicles'], rows['Green hydrogen (grid share)'], rows['Total new loads']
    num = lambda x: x if isinstance(x, (int, float)) else None
    names = ['Data centres', 'Electric vehicles', 'Green hydrogen (grid share)']
    e3w = E['E14'].value; evt = E['E18'].value; fleet = E['J10'].value
    dc_add = S['B13'].value; dc_add_pct = S['B14'].value
    B.slide('Demand Drivers', 'Demand',
        f"Driver 4: New Loads – data centres, EVs and green hydrogen are ~{pct(tot[1],1)} of demand today (~{tot[0]:.0f}bn units, ~{tot[2]:.1f}GW at the evening peak); the data-centre pipeline alone would add ~{dc[6]:.1f}GW of 24x7 load",
        [{'kind': 'bar', 'title': 'New Loads – Electricity Demand Today vs If Announced Pipeline Is Built, bn units', 'cats': ['Data centres', 'Electric vehicles', 'Green H2 (grid share)'],
          'series': [('Today', [num(dc[0]), num(ev[0]), num(h2[0])]), ('If pipeline built', [num(dc[4]), None, num(h2[4])])], 'fmt': '0.0', 'colors': ['A5A5A5', '336699'], 'gap': 80},
         {'kind': 'bar', 'title': 'New Loads – Contribution to the Evening (Non-solar) Peak, GW', 'cats': ['Data centres', 'Electric vehicles', 'Green H2 (grid share)'],
          'series': [('Today', [num(dc[2]), num(ev[2]), num(h2[2])]), ('If pipeline built', [num(dc[6]), None, num(h2[6])])], 'fmt': '0.0', 'colors': ['A5A5A5', '336699'], 'gap': 80}],
        [f"Data centres: ~1.8GW of IT capacity uses ~{dc[0]:.0f}bn units ({pct(dc[1],1)} of demand); the 3.9GW pipeline to 2030 takes this to ~{dc[4]:.0f}bn units – flat 24x7 load that hits the evening peak in full",
         f"EVs: ~{evt:.0f}bn units ({pct(ev[1],1)}) from an ~{fleet/1e6:.0f}mn fleet, ~{e3w/evt*100:.0f}% from e-rickshaws/e3W; charging is mostly evening/night (~{ev[2]:.0f}GW at peak)",
         f"Green H2: awarded capacity needs ~38bn units, mostly from captive RE – only ~{h2[4]:.0f}bn units from the grid",
         f"Small today, but it matters at the margin: ~{tot[2]:.1f}GW of mostly evening/24x7 load is about half the worst evening shortfall (7.7GW)"],
        'Source: Cushman & Wakefield, Vahan, Autocar Pro, IESA, MNRE, Avendus Spark Research',
        note='All figures from New_Demand_Drivers_Model.xlsx (Summary sheet). Assumptions: DC utilisation 70%, PUE 1.5; EV km/yr and Wh/km by segment; H2 55 kWh/kg, 80% utilisation, 10% grid share. Pipeline = announced/awarded capacity if fully built, not a forecast.')
