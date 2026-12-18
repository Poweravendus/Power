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
        f"Driver 1: Who Consumes – industry is {pct(sh['Industrial'],0)} of consumption, but homes and farms ({pct(sh['Domestic']+sh['Agriculture'],0)}) are the weather-sensitive swing",
        [{'kind': 'stacked', 'title': 'Electricity Consumption by Segment, bn units', 'cats': yrs,
          'series': list(seg.items()), 'colors': ['336699', '0EAFE2', 'FFC000', '92D050', 'A5A5A5'], 'fmt': '#,##0',
          'label_series': ['Industrial', 'Domestic', 'Agriculture'], 'totals': True},
         {'kind': 'bar', 'title': 'Consumption CAGR by Segment, FY19–FY24 (latest actual CEA data)', 'cats': list(cg),
          'series': [('CAGR FY19–24', list(cg.values()))], 'fmt': '0.0%'}],
        [f"Industry is the largest consumer at {pct(sh['Industrial'],0)} (FY24), followed by domestic ({pct(sh['Domestic'],0)}) and agriculture ({pct(sh['Agriculture'],0)}); commercial is {pct(sh['Commercial'],0)}",
         f"Over FY19–FY24, total consumption grew {pct(cg['Total'],1)} a year; traction ({pct(cg['Traction & others'],1)}), commercial ({pct(cg['Commercial'],1)}) and agriculture ({pct(cg['Agriculture'],1)}) grew fastest, industry slowest ({pct(cg['Industrial'],1)})",
         "Domestic and agri demand (~42% combined) move with heat and rainfall – the main reason demand swings year to year",
         "Industrial demand moves with the economy and is the steady base (next slides)"],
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
    B.slide('Demand Drivers', 'Demand',
        f"Driver 3: Industry – industrial output growth has stepped up to ~{pct(a22,0)} a year in FY23–26 (vs ~{pct(a13,1)} pre-Covid); ~30% of industrial power is self-generated and never shows up as grid demand",
        [{'kind': 'barline', 'title': 'Index of Industrial Production (FY12=100) and YoY Growth', 'cats': iip_y,
          'series': [('IIP (FY12=100)', iip), ('YoY growth, %', ig, 'line')], 'fmt': '0', 'line_min': -0.35, 'line_max': 0.6},
         {'kind': 'stacked', 'title': 'Industrial Electricity Consumption by Source, bn units', 'cats': yrs,
          'series': list(ind.items()), 'colors': ['336699', '0EAFE2', 'A5A5A5'], 'fmt': '#,##0', 'totals': True}],
        [f"Industrial output growth averaged {pct(a22,1)} a year in FY23–FY26 vs {pct(a13,1)} in FY13–FY20 (pre-Covid) – manufacturing and exports have picked up",
         f"Industrial power use grew ~{pct(cagr(519,641,5),1)} a year over FY19–FY24 – roughly one-for-one with industrial output",
         "About 30% of industrial consumption (~209bn units) is self-generated in captive plants – mainly steel and aluminium – so grid demand understates industrial activity",
         "Captive users buy ~40% of their power from the grid (up from 32% in FY19) – a shift that adds to grid demand"],
        'Source: MoSPI, Central Electricity Authority, Avendus Spark Research',
        note='IIP general index, old base 2011-12=100, compounded from published YoY growth. Industrial consumption by source: CEA data as used in Avendus Spark CleanMax initiation; FY25E-FY26E estimates.')
    # ---------- Driver 4: households and cooling ----------
    ry = ['FY12', 'FY13', 'FY14', 'FY15', 'FY16', 'FY17', 'FY18', 'FY19', 'FY20', 'FY21', 'FY22', 'FY23', 'FY24', 'FY25', 'FY26']
    rac = [3.2, 3.4, 4.0, 4.4, 5.0, 5.5, 6.2, 6.5, 7.0, 5.2, 6.4, 8.4, 9.5, 12.8, 11.3]
    rg = [0.02] + [rac[i] / rac[i - 1] - 1 for i in range(1, len(rac))]
    B.slide('Demand Drivers', 'Demand',
        f"Driver 4: Cooling – room-AC sales have more than doubled since FY16 to {rac[-1]:.1f}mn units; with only ~10% of homes owning an AC, cooling is the biggest structural driver of the evening peak",
        [{'kind': 'barline', 'title': 'India Room AC Sales Volume (mn units) and YoY Growth', 'cats': ry,
          'series': [('RAC volumes, mn units', rac), ('YoY growth, %', rg, 'line')], 'fmt': '0.0', 'line_min': -0.6, 'line_max': 0.6},
         {'kind': 'bar', 'title': 'Air Conditioner Penetration – % of Households', 'cats': ['USA', 'China', 'India'],
          'series': [('AC penetration', [0.90, 0.80, 0.10])], 'fmt': '0%', 'gap': 150}],
        [f"Room-AC sales grew {pct(cagr(5.0,11.3,10),0)} a year over FY16–FY26 and {pct(cagr(5.2,11.3,5),0)} over FY21–FY26; weak-summer years (FY19, FY24, FY26) show up as slowdowns or dips",
         f"FY26 volumes fell {pct(-rg[-1],0)} on unseasonal rains – the same mild summer that flattened power demand; the hot FY27 summer is reversing it",
         "Each year's sales add roughly 13–14GW of connected cooling load (11.3mn units × ~1.2kW) – not all running at once, but much of it in the evening and at night",
         "AC penetration is ~10% in India vs 80–90% in China and the US – a long runway that will keep pushing up the non-solar peak"],
        'Source: Industry, News articles, Avendus Spark Research',
        note='RAC volumes and penetration as per Avendus Spark consumer durables data. Connected load = units x ~1.2kW average rated input (illustrative); coincident peak impact is lower.')
    # ---------- Driver 5: corporate demand, captive / open access, new loads ----------
    hyp = {'Amazon': (1174, 3000), 'Apple': (0, 2762), 'Microsoft': (932, 1550), 'Google': (1306, 1105), 'Meta': (0, 1000)}
    B.slide('Demand Drivers', 'Demand',
        "Driver 5: Corporate Demand – a quarter of C&I power (209bn units) bypasses DISCOMs via captive/open access; hyperscalers' RE contracting is set to nearly triple to 9.4GW",
        [{'kind': 'bar', 'title': 'C&I Electricity Demand by Source of Supply, FY26 (bn units; total 823)', 'cats': ['Grid – conventional', 'Grid – green (embedded RE)', 'Captive & open access – conventional', 'Captive & open access – bilateral green'],
          'series': [('bn units', [518.8, 95.1, 157.9, 51.5])], 'fmt': '#,##0', 'gap': 80},
         {'kind': 'bar', 'title': 'Big-tech (Hyperscaler) Renewable Capacity Contracted in India, MW', 'cats': list(hyp),
          'series': [('2022–25 (contracted)', [v[0] for v in hyp.values()]), ('2025–30 (expected)', [v[1] for v in hyp.values()])], 'fmt': '#,##0', 'colors': ['A5A5A5', '336699']}],
        ["C&I consumers use ~823bn units a year (~half of India's consumption); 25% of it (209bn units) comes from captive plants or open access, not DISCOMs",
         "Rooftop solar (35GW, Oct'26) and C&I renewables further cut daytime grid demand – so grid data understates true daytime consumption and exaggerates the evening peak",
         "Data centres are the clearest new load: Amazon, Apple, Microsoft, Google and Meta contracted 3.4GW of RE in India in 2022–25 and are expected to contract 9.4GW in 2025–30",
         "EVs, green hydrogen and rail electrification are smaller today; we will size them in the demand forecast"],
        'Source: Central Electricity Authority, Company, Avendus Spark Research',
        note='C&I = industrial + commercial consumption. Hyperscaler figures are RE capacity contracted (procurement), a proxy for data-centre load, not measured demand. Data as used in Avendus Spark CleanMax initiation (Sep-26).')
