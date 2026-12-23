"""Part B of Section 1: what is driving power demand."""
SRC_CEA = 'Source: Central Electricity Authority, Avendus Spark Research'
def pct(x, d=0): return f"{x*100:.{d}f}%"
def cagr(a, b, n): return (b / a) ** (1 / n) - 1

def part_drivers(B, o):
    # ---------- Driver 1: who consumes (India_Power_Sector_DataBase_v2 – Captive / S1_Consumption_Mix) ----------
    # FY19-FY24 CEA General Review actual; FY25 total CEA provisional + domestic at BEE residential growth, other segments at FY24 mix; FY26E estimate
    yrs = ['FY19', 'FY20', 'FY21', 'FY22', 'FY23', 'FY24', 'FY25', 'FY26E']
    seg = {'Industrial': [519.2, 532.8, 508.8, 556.5, 593.9, 640.6, 665.9, 683.6], 'Commercial': [98.2, 106.0, 87.0, 97.1, 117.2, 128.6, 134.3, 135.5],
           'Domestic': [288.2, 308.7, 330.8, 339.8, 353.2, 369.1, 402.5, 406.0], 'Agriculture': [213.4, 211.3, 221.3, 228.5, 243.9, 275.5, 287.7, 290.2],
           'Traction & others': [90.9, 89.1, 82.4, 94.9, 132.1, 126.8, 132.4, 133.5]}
    L = 6                                            # FY25 = latest actual year
    tot = [sum(v[i] for v in seg.values()) for i in range(len(yrs))]
    sh = {k: v[L] / tot[L] for k, v in seg.items()}
    incr = {k: v[L] - v[0] for k, v in seg.items()}; itot = tot[L] - tot[0]
    ish = {k: v / itot for k, v in incr.items()}
    B.slide('Demand Drivers', 'Demand',
        f"Demand Mix: Who Consumes – industry ({pct(ish['Industrial'],0)}) and homes ({pct(ish['Domestic'],0)}) drove most of the {itot:.0f}bn-unit rise in consumption over FY19–25; agriculture added another {pct(ish['Agriculture'],0)}",
        [{'kind': 'stacked', 'title': 'Electricity Consumption by Segment (after T&D losses), bn units', 'cats': yrs,
          'series': list(seg.items()), 'colors': ['336699', '0EAFE2', 'FFC000', '92D050', 'A5A5A5'], 'fmt': '#,##0',
          'label_series': ['Industrial', 'Domestic', 'Agriculture'], 'totals': True},
         {'kind': 'bar', 'title': f'Increase in Consumption by Segment, FY19–FY25 (bn units; total +{itot:.0f})', 'cats': sorted(incr, key=lambda k: -incr[k]),
          'series': [('Increase FY19–25, bn units', [incr[k] for k in sorted(incr, key=lambda k: -incr[k])])], 'fmt': '#,##0'}],
        [f"Consumption reached {tot[L]:,.0f}bn units in FY25 (CEA provisional), up {pct(tot[L]/tot[L-1]-1,1)}; industry is the largest consumer at {pct(sh['Industrial'],0)}, followed by domestic ({pct(sh['Domestic'],0)}) and agriculture ({pct(sh['Agriculture'],0)})",
         f"Of the {itot:.0f}bn-unit rise over FY19–25: industry +{incr['Industrial']:.0f} ({pct(ish['Industrial'],0)}), homes +{incr['Domestic']:.0f} ({pct(ish['Domestic'],0)}), agriculture +{incr['Agriculture']:.0f} ({pct(ish['Agriculture'],0)}), traction & others +{incr['Traction & others']:.0f} ({pct(ish['Traction & others'],0)}), commercial +{incr['Commercial']:.0f} ({pct(ish['Commercial'],0)})",
         f"Home consumption grew ~{pct(seg['Domestic'][L]/seg['Domestic'][L-1]-1,0)} in FY25, a year of record summer heat; homes and farms (~{pct(sh['Domestic']+sh['Agriculture'],0)} of use) swing with heat and rainfall, while industry is the steady base",
         f"Commercial ({pct(sh['Commercial'],0)}) and traction & others ({pct(sh['Traction & others'],0)}) make up the rest; commercial use has grown {pct((seg['Commercial'][L]/seg['Commercial'][0])**(1/6)-1,0)} a year since FY19"],
        'Source: CEA (General Review; FY25 provisional), BEE, Avendus Spark Research',
        note='Consumption basis (ex-losses), utilities + captive; differs from energy-requirement totals. FY19-FY24 CEA actual. FY25: total CEA provisional (1,623bn units); domestic grown at BEE residential growth (+9.1%); other segments split at FY24 mix (CEA FY25 category data not yet published). FY26E estimate. Source workbook: India_Power_Sector_DataBase_v2, Captive sheet.')
    # ---------- Driver 3: industry and economy ----------
    iip_y = ['FY12', 'FY13', 'FY14', 'FY15', 'FY16', 'FY17', 'FY18', 'FY19', 'FY20', 'FY21', 'FY22', 'FY23', 'FY24', 'FY25', 'FY26']
    iip = [100.0, 101.0, 100.9, 103.7, 107.2, 112.1, 117.1, 121.5, 120.5, 110.4, 123.0, 129.4, 136.9, 142.4, 148.2]
    ig = [None] + [iip[i] / iip[i - 1] - 1 for i in range(1, len(iip))]
    # FY19-FY26 from India_Power_Sector_DataBase_v2 (S1_Industrial_Captive -> Captive sheet); FY25-FY26 treated as actuals (Avendus Spark channel checks)
    ind = {'Grid – industry without captive plants': [264.0, 256.3, 229.3, 280.4, 282.8, 320.7, 337.1, 331.9],
           'Grid imports by captive users': [82.7, 80.8, 91.0, 100.8, 134.9, 129.5, 133.1, 142.3],
           'Captive self-generation': [172.5, 195.7, 188.6, 175.3, 176.2, 190.5, 195.8, 209.4]}
    iyrs = ['FY19', 'FY20', 'FY21', 'FY22', 'FY23', 'FY24', 'FY25', 'FY26']
    a22 = sum(ig[-4:]) / 4; a13 = sum(ig[1:9]) / 8   # FY23-26 vs pre-Covid FY13-20 (excludes FY21 slump and FY22 rebound)
    tind = [sum(v_[i] for v_ in ind.values()) for i in range(8)]          # FY19..FY26
    pg = [tind[i] / tind[i - 1] - 1 for i in range(1, 8)]                 # FY20..FY26
    pw, ou = cagr(tind[3], tind[7], 4), cagr(iip[10], iip[14], 4)        # post-Covid FY22 -> FY26
    cap_sh = ind['Captive self-generation'][7] / tind[7]
    grid_sh = ind['Grid imports by captive users'][7] / (ind['Grid imports by captive users'][7] + ind['Captive self-generation'][7])
    grid_sh19 = ind['Grid imports by captive users'][0] / (ind['Grid imports by captive users'][0] + ind['Captive self-generation'][0])
    B.slide('Demand Drivers', 'Demand',
        f"Driver 2: Industry – post-Covid, industrial power use has grown slightly faster than industrial output ({pct(pw,1)} vs {pct(ou,1)} a year, FY22–26); ~{pct(cap_sh,0)} of it is self-generated off-grid",
        [{'kind': 'bar', 'highlight': {'from': 'FY23', 'to': 'FY26', 'label': f"FY23–FY26: power use up {pct(pw,1)} a year vs output {pct(ou,1)}"}, 'title': 'Industrial Output (IIP) Growth vs Industrial Electricity Consumption Growth, YoY', 'cats': iyrs[1:],
          'series': [('IIP growth', ig[8:15]), ('Industrial electricity consumption growth', pg)], 'fmt': '0%', 'colors': ['A5A5A5', '336699']},
         {'kind': 'stacked', 'title': 'Industrial Electricity Consumption by Source, bn units', 'cats': iyrs[:-1] + ['FY26E'],
          'series': list(ind.items()), 'colors': ['336699', '0EAFE2', 'A5A5A5'], 'fmt': '#,##0', 'totals': True}],
        [f"FY22–FY26 (post-Covid): industrial power use grew {pct(pw,1)} a year vs {pct(ou,1)} for industrial output – power demand is keeping pace with, and slightly outgrowing, output",
         f"Growth was strongest in FY23–24 (~7% a year) and slowed to {pct(pg[5],0)} in FY25 and {pct(pg[6],0)} in FY26E, close to output ({pct(ig[13],0)}, {pct(ig[14],0)})",
         f"Including the Covid years (FY19–FY26), power held up better than output ({pct(cagr(tind[0],tind[7],7),1)} vs {pct(cagr(iip[7],iip[14],7),1)} a year) – likely as continuous-process plants kept running when output fell",
         f"~{pct(cap_sh,0)} of industrial power (~{ind['Captive self-generation'][7]:.0f}bn units) is self-generated in captive plants and never appears as grid demand; captive users now buy ~{pct(grid_sh,0)} from the grid ({pct(grid_sh19,0)} in FY19)"],
        'Source: MoSPI, Central Electricity Authority, Avendus Spark Research',
        note='IIP general index, old base 2011-12=100, compounded from published YoY growth. Industrial consumption by source: CEA General Review FY19-FY24; FY25-FY26 Avendus Spark Research (channel checks), India_Power_Sector_DataBase_v2.')
    # ---------- Driver 4: households and cooling ----------
    import openpyxl as _ox
    _M = _ox.load_workbook('/home/user/Power/New_Demand_Drivers_Model.xlsx', data_only=True)['Model']
    cm = dict(stock=_M['C36'].value, add=_M['D36'].value, en=_M['C40'].value, pct=_M['C41'].value, en_add=_M['D40'].value,
              sh=_M['D42'].value, pk=_M['C44'].value, pkp=_M['C45'].value)

    ry = ['FY12', 'FY13', 'FY14', 'FY15', 'FY16', 'FY17', 'FY18', 'FY19', 'FY20', 'FY21', 'FY22', 'FY23', 'FY24', 'FY25', 'FY26']
    rac = [3.2, 3.4, 4.0, 4.4, 5.0, 5.5, 6.2, 6.5, 7.0, 5.2, 6.4, 8.4, 9.5, 12.8, 11.3]
    rg = [0.02] + [rac[i] / rac[i - 1] - 1 for i in range(1, len(rac))]
    B.slide('Demand Drivers', 'Demand',
        f"Driver 3: Cooling – room-AC sales have more than doubled since FY16 to {rac[-1]:.1f}mn units; with only ~10% of homes owning an AC, cooling is a key structural driver of peak demand, day and night",
        [{'kind': 'barline', 'highlight': {'from': 'FY21', 'to': 'FY26', 'label': f"AC sales doubled: {rac[ry.index('FY21')]:.1f}mn (FY21) to {rac[-1]:.1f}mn (FY26)"}, 'title': 'India Room AC Sales Volume (mn units) and YoY Growth', 'cats': ry,
          'series': [('RAC volumes, mn units', rac), ('YoY growth, %', rg, 'line')], 'fmt': '0.0', 'line_min': -2.0, 'line_max': 0.6, 'vmax': 20},
         {'kind': 'bar', 'title': 'Air Conditioner Penetration – % of Households', 'cats': ['USA', 'China', 'India'],
          'series': [('AC penetration', [0.90, 0.80, 0.10])], 'fmt': '0%', 'gap': 150}],
        [f"Room-AC sales grew ~{pct(cagr(5.0,11.3,10),1)} a year over FY16–FY26 and {pct(cagr(5.2,11.3,5),0)} over FY21–FY26; weak-summer years (FY19, FY24, FY26) show up as slowdowns or dips",
         f"FY26 volumes fell {pct(-rg[-1],0)} on unseasonal rains – the same mild summer that flattened power demand, showing how closely the two move",
         f"~{cm['stock']:.0f}mn ACs in use consume ~{cm['en']:.0f}bn units ({pct(cm['pct'],0)} of demand); the ~{cm['add']:.0f}mn added since FY20 account for ~{cm['en_add']:.0f}bn units ({pct(cm['sh'],0)} of India's FY20–26 increase) and ~{cm['pk']:.0f}GW (~{pct(cm['pkp'],0)}) of the evening peak",
         "AC penetration is ~10% in India vs 80–90% in China and the US – a long runway that will keep pushing up the non-solar peak"],
        'Source: Industry data (Avendus Spark consumer durables research), IEA, Avendus Spark Research',
        note='RAC volumes and penetration as per Avendus Spark consumer durables data. Cooling demand from New_Demand_Drivers_Model.xlsx: ACs in use = last 10 years of sales; 1.2kW x 850h a year; 30% running at the evening peak. Room ACs only.')

    # ---------- Emerging loads: share of FY20 -> FY26 demand increase (New_Demand_Drivers_Model.xlsx, recalculated) ----------
    import openpyxl
    wbm = openpyxl.load_workbook('/home/user/Power/New_Demand_Drivers_Model.xlsx', data_only=True)
    M, R = wbm['Model'], wbm['DC_reference']
    g = lambda r, c: M.cell(r, c).value
    inc = g(10, 7); dc_add, dc_sh, ev_add, ev_sh, h2_add = g(11, 7), g(11, 8), g(12, 7), g(12, 8), g(13, 7)
    tot_add, tot_sh, dc_pipe, dc_x, h2_pipe = g(14, 7), g(14, 8), g(11, 10), g(11, 11), g(13, 10)
    tl = [(R.cell(r, 1).value, R.cell(r, 2).value) for r in range(4, 10)]
    cy25 = R.cell(11, 2).value
    g_dem, g_dc, g_ev = g(18, 2), g(19, 2), g(20, 2)
    ev_fy20, ev_fleet, ev_fy26 = g(23, 7), g(12, 3), g(29, 7)
    tbl = [['India power demand (energy requirement, bn units)', f"{g(10,2):,.0f}", f"{g(10,3):,.0f}", f"+{inc:,.0f}", pct(g_dem, 1), f"+{inc:,.0f}", '100%'],
           ['Data centre capacity (MW, IT)', f"{g(11,2):,.0f}", f"{g(11,3):,.0f}", f"+{g(11,4):,.0f}", pct(g_dc, 1), f"+{dc_add:.1f}", pct(dc_sh, 1)],
           ['EVs on the road (mn)', f"~{ev_fy20/1e6:.1f}", f"{ev_fleet/1e6:.1f}", f"+{g(12,4)/1e6:.1f}", '', f"+{ev_add:.1f}", pct(ev_sh, 1)],
           ['EV sales (mn a year)', f"~{ev_fy20/1e6:.1f}", f"{ev_fy26/1e6:.1f}", f"+{(ev_fy26-ev_fy20)/1e6:.1f}", pct(g_ev, 0), '', ''],
           ['Data centres + EVs', '', '', '', '', f"+{dc_add+ev_add:.1f}", pct(dc_sh + ev_sh, 1)]]
    B.slide('Demand Drivers', 'Demand',
        f"Emerging Loads – data centres (+{pct(g_dc,0)} a year) and EVs (+{pct(g_ev,0)}) are growing far faster than demand (+{pct(g_dem,0)}), but accounted for only ~{pct(dc_sh+ev_sh,0)} (~{dc_add+ev_add:.0f}bn units) of India's {inc:.0f}bn-unit demand increase over FY20–26",
        [{'kind': 'table', 'title': 'How demand moved, how emerging loads moved, and how much they added: FY20 vs FY26',
          'header': ['', 'FY20', 'FY26', 'Change', 'Growth (CAGR)', 'Added demand (bn units)', "Share of India's increase"],
          'rows': tbl, 'widths': [2.6, 1, 1, 1, 1.2, 1.4, 1.4], 'font': 9, 'align': [1, 3, 3, 3, 3, 3, 3], 'bold_last': True},
         {'kind': 'bar', 'title': 'Data-Centre IT Capacity, GW – the 3.9GW pipeline would more than triple today\'s base', 'cats': ['FY20', 'FY26', 'FY26 + pipeline'],
          'series': [('Data-centre IT capacity, GW', [g(11,2)/1000, g(11,3)/1000, g(11,3)/1000 + 3.9])], 'fmt': '0.0', 'gap': 120}],
        [f"Demand: rose from {g(10,2):,.0f} to {g(10,3):,.0f}bn units over FY20–26 (+{inc:.0f}bn units, {pct(g_dem,1)} a year)",
         f"Emerging loads: data-centre capacity rose ~{g(11,3)/g(11,2):.0f}x to {g(11,3):,.0f}MW; EV sales rose ~{ev_fy26/ev_fy20:.0f}x to {ev_fy26/1e6:.1f}mn a year, ~{ev_fleet/1e6:.0f}mn on the road, but still only 6% of 2W and 4% of car sales (FY26)",
         f"Contribution: ~{dc_add+ev_add:.0f}bn units, ~{pct(dc_sh+ev_sh,0)} of the increase – but the 3.9GW data-centre pipeline alone would add ~{dc_pipe:.0f}bn units of 24x7 load, ~{dc_x:.0f}x what data centres added in FY20–26 ({dc_add:.1f}bn units)",
         "So what: cooling, data centres and EVs all add evening/night load – exactly when shortages now occur (167 of 244 days in 8MFY27); new supply must serve the evening, not just add solar"],
        'Source: Cushman & Wakefield, PIB, Vahan, Autocar Pro, IESA, CEA, Avendus Spark Research',
        note="From New_Demand_Drivers_Model.xlsx. DC demand = IT MW x PUE 1.5 x 70% utilisation x 8,760h; FY20 DC base ~375MW (PIB 2020), FY26 = end-2025 (C&W). EV demand = vehicles sold FY21-26 x kWh/vehicle; FY20 EV fleet ~ FY20 sales (pre-FY20 fleet ignored); FY20 e3W, e-CV and e-bus sales approximate; e2W and e4W from Avendus Spark auto data. Green H2 negligible so far (8,000 t/yr).")
