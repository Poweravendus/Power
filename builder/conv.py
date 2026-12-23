import sys; sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad')
from data12 import M, F, MON, idx, ytd_sum, OUT
SRC_CEA = 'Source: Central Electricity Authority, Avendus Spark Research'

def fy_plf(sheet, r, fys, ytd_months=8):
    """FY PLF = average of monthly PLFs (DB FY26 annual cells don't match monthly data)."""
    m = M(sheet, r); out = []
    for y in fys:
        n = 12 if y != 27 else ytd_months
        ks = MON[idx(f"Apr-{y-1:02d}"):idx(f"Apr-{y-1:02d}") + n]
        v = [m[k] for k in ks if isinstance(m.get(k), (int, float))]
        out.append(sum(v) / len(v) if v else None)
    return out

def pct(x, d=0): return f"{x*100:.{d}f}%"

def part_conv(B):
    fys = list(range(17, 28)); cats = [f"FY{y}" for y in fys[:-1]] + ['8MFY27']
    L24 = MON[idx('Dec-24'):idx('Nov-26') + 1]
    sec = {'Central': 5, 'State': 6, 'Private IPP': 7, 'All India': 9}
    P = {k: fy_plf('PLFs', r, fys) for k, r in sec.items()}
    PM = {k: [M('PLFs', r)[x] for x in L24] for k, r in sec.items()}
    B.slide('Thermal', 'Capacity',
        f"Coal PLFs – recovering to {pct(P['All India'][-1],0)} in 8MFY27 from {pct(P['All India'][-2],0)} in FY26; private IPPs ({pct(P['Private IPP'][-1],0)}) now run hotter than Central plants",
        [{'kind': 'line', 'title': 'Coal & Lignite PLF by Sector, % (FY)', 'cats': cats,
          'series': [(k, v) for k, v in P.items()], 'fmt': '0%', 'colors': ['336699', 'A5A5A5', 'FFC000', 'C00000'], 'clean': True, 'show_vaxis': True, 'vmin': 0.4, 'vmax': 0.8},
         {'kind': 'line', 'title': 'Coal & Lignite PLF by Sector, % (Monthly)', 'cats': L24,
          'series': [(k, v) for k, v in PM.items()], 'fmt': '0%', 'colors': ['336699', 'A5A5A5', 'FFC000', 'C00000'], 'clean': True, 'show_vaxis': True, 'vmin': 0.4, 'vmax': 0.85}],
        [f"All-India coal PLF dropped to {pct(P['All India'][-2],0)} in FY26 (FY25: {pct(P['All India'][-3],0)}) as demand stalled and hydro/RE output was strong",
         f"8MFY27 PLF has recovered to {pct(P['All India'][-1],0)} on the demand rebound – Central {pct(P['Central'][-1],0)}, private IPPs {pct(P['Private IPP'][-1],0)}, State {pct(P['State'][-1],0)}",
         "Private IPPs have overtaken Central plants since Apr'26, helped by merchant sales into high evening prices",
         "State gencos remain the least utilised (~60%), reflecting older, costlier units"],
        SRC_CEA, note='FY PLF = average of monthly CEA PLFs (DB FY26 annual cells do not match the monthly data). 8MFY27 = Apr-Nov 2026.')
    # coal generation
    cm = [ (M('Generation', 9)[k] or 0) + (M('Generation', 10)[k] or 0) for k in MON]
    cmap = dict(zip(MON, cm))
    gy = [cmap[k] / cmap[MON[idx(k) - 12]] - 1 for k in L24]
    th = {'Central': [14], 'State': [15], 'Private': [16, 17]}
    tf = [f"FY{y}" for y in range(17, 27)]
    TH = {k: [sum(F('Generation', r)[y] for r in rs) / 1000 for y in tf] for k, rs in th.items()}
    for k, rs in th.items(): TH[k].append(sum(ytd_sum(M('Generation', r))[0] for r in rs) / 1000)
    c, p = ytd_sum(cmap)
    B.slide('Thermal', 'Capacity',
        f"Coal Generation – up {pct(c/p-1,0)} YoY in 8MFY27 after falling {pct(1-OUT['gen']['Coal & Lignite'][-1]/OUT['gen']['Coal & Lignite'][-2],0)} in FY26",
        [{'kind': 'barline', 'title': 'Monthly Coal & Lignite Generation, bn units', 'cats': L24,
          'series': [('Coal & lignite generation', [cmap[k] / 1000 for k in L24]), ('YoY growth, %', gy, 'line')], 'line_min': -0.6, 'line_max': 0.5},
         {'kind': 'stacked', 'title': 'Thermal Generation by Sector, bn units', 'cats': tf + ['8MFY27'],
          'series': [(k, v) for k, v in TH.items()], 'colors': ['336699', 'A5A5A5', 'FFC000'], 'label_series': ['Central', 'State', 'Private']}],
        [f"Coal generation fell in FY26 for the first time since FY21, as demand growth slowed to <1%",
         f"8MFY27 coal generation is up {pct(c/p-1,0)} YoY – coal is still meeting the bulk of incremental demand, especially in evening hours",
         f"Private sector share of thermal generation is {TH['Private'][-1]/sum(v[-1] for v in TH.values())*100:.0f}% in 8MFY27 vs {TH['Private'][0]/sum(v[0] for v in TH.values())*100:.0f}% in FY17; Central {TH['Central'][-1]/sum(v[-1] for v in TH.values())*100:.0f}%",
         "Thermal generation includes coal, lignite, gas and diesel"],
        SRC_CEA, note='Coal & lignite = Generation rows 9+10. Thermal by sector = rows 14-17.')
    # gas
    gp = fy_plf('PLFs', 17, fys); gc = [OUT['cap']['Gas'][i] for i in range(1, 11)] + [OUT['cap']['Gas'][-1]]
    gmon = M('Generation', 11); gpm = M('PLFs', 17)
    B.slide('Thermal', 'Capacity',
        f"Gas-based Power – ~20GW of capacity running at ~{pct(gp[-2],0)} PLF; used mainly as peak support in summer months",
        [{'kind': 'barline', 'title': 'Gas Capacity (GW) and PLF (%)', 'cats': cats,
          'series': [('Gas capacity, GW', gc), ('PLF, %', gp, 'line')], 'fmt': '0.0', 'line_min': -0.5, 'line_max': 0.3},
         {'kind': 'barline', 'title': 'Monthly Gas Generation (bn units) and PLF (%)', 'cats': L24,
          'series': [('Gas generation, bn units', [gmon[k] / 1000 for k in L24]), ('PLF, %', [gpm[k] for k in L24], 'line')], 'fmt': '0.0', 'line_min': -0.4, 'line_max': 0.3}],
        [f"Gas PLF has stayed in a 13–15% range since FY23, versus ~23% in FY17–FY21, as expensive LNG keeps plants idle",
         "CEA's capacity list dropped ~5GW of gas capacity in Apr'25, taking the total to ~20GW",
         f"Gas generation rises in peak months (Apr–Jun, Sep) when the government directs plants to run; Sep'26 PLF was {pct(gpm['Sep-26'],0)}",
         "Gas remains a swing resource – useful in tight months but not a structural part of the supply mix"],
        SRC_CEA, note='Gas PLF from CEA (PLFs row 17), FY = average of monthly values.')
    # hydro
    hy = F('Generation', 19); hm = M('Generation', 19)
    hf = [f"FY{y}" for y in range(15, 27)]
    hv = [hy[y] / 1000 for y in hf]; hg = [hy[y] / hy[f"FY{int(y[2:])-1:02d}"] - 1 for y in hf]
    c, p = ytd_sum(hm); hv.append(c / 1000); hg.append(c / p - 1)
    mos = ['Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec', 'Jan', 'Feb', 'Mar']
    def fyser(y):
        return [hm.get(f"{mm}-{(y-1 if i < 9 else y):02d}") / 1000 if hm.get(f"{mm}-{(y-1 if i < 9 else y):02d}") else None for i, mm in enumerate(mos)]
    RAIN = {'FY15': 0.88, 'FY16': 0.86, 'FY17': 0.97, 'FY18': 0.95, 'FY19': 0.91, 'FY20': 1.10, 'FY21': 1.09, 'FY22': 0.99, 'FY23': 1.06, 'FY24': 0.94, 'FY25': 1.08, 'FY26': 1.08, '8MFY27': 0.87}
    hcats = hf + ['8MFY27']
    B.slide('Hydro', 'Renewables',
        f"Hydro Generation – a weak 2026 monsoon (87% of normal, worst since 2015) cut 8MFY27 hydro output {pct(-hg[-1],0)}; reservoirs are at 59% vs a 75% normal",
        [{'kind': 'barline', 'title': 'Hydro Generation (bn units) and Monsoon Rainfall (% of long-period average)', 'cats': hcats,
          'series': [('Hydro generation, bn units', hv), ('Monsoon rainfall, % of LPA', [RAIN[c] for c in hcats], 'line')], 'line_min': -0.9, 'line_max': 1.2, 'vmax': 320,
          'highlight': {'from': '8MFY27', 'to': '8MFY27', 'label': 'Monsoon 87% of normal'}},
         {'kind': 'bar', 'title': 'Monthly Hydro Generation – FY25 vs FY26 vs FY27, bn units', 'cats': mos,
          'series': [('FY25', fyser(25)), ('FY26', fyser(26)), ('FY27', fyser(27))], 'fmt': '0.0', 'colors': ['A5A5A5', '0EAFE2', '336699'], 'label_series': ['FY27']}],
        [f"India has ~48GW of large hydro and its output follows the monsoon: FY24 (2023 monsoon 94% of normal) fell {pct(-hg[-4],0)}, FY26 (108%) set a record {hv[-2]:.0f}bn units, and 8MFY27 (87%) is down {pct(-hg[-1],0)}",
         "The 2026 monsoon delivered 759mm against a normal of 869mm; June was ~40% short, and the South, East and Northeast were hit hardest (Karnataka –30%, Andhra –25%, Arunachal –44%)",
         "Reservoirs hold 59% of capacity (Dec-26) vs a 75% 10-year normal; southern reservoirs are at 36% of capacity (51% of their normal), so hydro stays weak until the 2027 monsoon",
         "Lower hydro is partly why coal ran at ~69% in 8MFY27 and evening shortages rose (167 days in 8MFY27 vs 96 a year earlier)"],
        'Source: Central Electricity Authority, IMD, Central Water Commission, Avendus Spark Research',
        note="Large hydro (>25MW) as reported by CEA. Monsoon rainfall: IMD end-of-season statements (Jun-Sep, all-India, % of LPA); FY = monsoon of that year (FY27 = 2026). Reservoirs: CWC bulletin via Avendus Spark Strategy (Dec-26).")
    # nuclear
    ny = F('Generation', 18); nm = M('Generation', 18); npl = M('PLFs', 13)
    nf = [f"FY{y}" for y in range(16, 27)]
    c, p = ytd_sum(nm)
    nplf = fy_plf('PLFs', 13, list(range(16, 28)))
    B.slide('Nuclear', 'Capacity',
        f"Nuclear – {OUT['cap']['Nuclear'][-1]:.1f}GW running at ~{pct(nplf[-1],0)} PLF in 8MFY27; generation up {pct(c/p-1,0)} YoY",
        [{'kind': 'barline', 'title': 'Nuclear Generation (bn units) and PLF (%)', 'cats': nf + ['8MFY27'],
          'series': [('Generation, bn units', [ny[y] / 1000 for y in nf] + [c / 1000]), ('PLF, %', nplf, 'line')], 'fmt': '0', 'line_min': -1.0, 'line_max': 1.0},
         {'kind': 'bar', 'title': 'Nuclear Installed Capacity, GW', 'cats': OUT['cap']['cats'],
          'series': [('Nuclear capacity, GW', OUT['cap']['Nuclear'])], 'fmt': '0.0'}],
        [f"India's nuclear capacity is {OUT['cap']['Nuclear'][-1]:.1f}GW (~2% of capacity) but contributes ~3% of generation thanks to high PLFs",
         f"~2GW of new 700MW PHWR units were added in FY24–FY26; generation rose {pct(c/p-1,0)} in 8MFY27 as new units stabilised",
         "The fleet is 24 reactors at seven sites (Tarapur, Rawatbhata, Kalpakkam, Narora, Kakrapar, Kaiga, Kudankulam); NPCIL hit a record ~8.1GW running at once in 2026",
         "Nuclear runs round the clock, so it is available at the evening peak, unlike solar",
         "The project pipeline (under construction / sanctioned units) is not yet in our database"],
        'Source: Central Electricity Authority, NPCIL, Avendus Spark Research', note='Nuclear PLF from CEA (PLFs row 13), FY = average of monthly values.')
