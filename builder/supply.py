"""Section 2 – Supply position: capacity, additions, ownership, generation, PLF, fuel, firm capacity vs evening peak."""
import csv, collections, datetime
S2 = '/tmp/claude-0/s/825975579187/scratchpad/s2data/'
def pct(x, d=0): return f"{x*100:.{d}f}%"
def rd(p): return list(csv.DictReader(open(S2 + p)))
SRC_CEA_MNRE = 'Source: Central Electricity Authority, MNRE, Avendus Spark Research'


def part_supply(B, o):
    from data12 import M, MON
    # ---------------- CEA monthly installed capacity (sector x fuel), MW ----------------
    cea = {(x['date'], x['sector'], x['fuel']): float(x['MW']) for x in rd('A/cea_installed_capacity_sector_fuel.csv')}
    def ai(d, f): return cea[(d, 'All India', f)]
    N26, M26, M25 = '2026-11-end', '2026-03-end', '2025-03-end'
    res_br = collections.defaultdict(float)
    for x in rd('A/cea_res_breakup_allindia.csv'):
        if x.get('MW'): res_br[(x['date'], x.get('type') or x.get('fuel') or x.get('category'))] = float(x['MW'])
    mn = {x['subcategory'] or x['category']: float(x['MW']) for x in rd('A/mnre_re_installed.csv') if x['date'] == '2026-11-30' and x['MW']}
    solar_n = mn['Solar Total']
    wind_n = mn['Wind']
    rooftop_n = mn.get('Rooftop Solar (incl. PM Surya Ghar)', 38505.73)
    nov = {'Coal & Lignite': (ai(N26, 'Coal') + ai(N26, 'Lignite')) / 1000, 'Gas & Diesel': (ai(N26, 'Gas') + ai(N26, 'Diesel')) / 1000,
           'Hydro': ai(N26, 'Hydro_large_incl_PSP') / 1000, 'Nuclear': ai(N26, 'Nuclear') / 1000, 'Solar': solar_n / 1000, 'Wind': wind_n / 1000}
    nov['Other RE'] = ai(N26, 'RES_MNRE') / 1000 - nov['Solar'] - nov['Wind']
    nov['Total'] = ai(N26, 'Grand_Total') / 1000
    nf_n = (nov['Hydro'] + nov['Nuclear'] + ai(N26, 'RES_MNRE') / 1000) / nov['Total']

    from data12 import F as _F
    _cap = _F('India - Installed Capacity', 5); _pk = _F('Supply Demand', 5)
    _g = lambda d, a, b: (d[b] / d[a]) ** (1 / (int(b[2:]) - int(a[2:]))) - 1
    ph = dict(c1=_g(_cap, 'FY07', 'FY17'), d1=_g(_pk, 'FY07', 'FY17'), c2=_g(_cap, 'FY17', 'FY26'), d2=_g(_pk, 'FY17', 'FY26'))
    # ============ 1. Installed capacity ============
    c = o['cap']; cats = c['cats'][:-1] + ['Nov-26']
    ser = {k: c[k][:-1] + [nov[k]] for k in ['Coal & Lignite', 'Gas & Diesel', 'Hydro', 'Nuclear', 'Solar', 'Wind', 'Other RE', 'Total']}
    keys = [('Coal & Lignite', '336699'), ('Gas & Diesel', 'A5A5A5'), ('Hydro', '0A83A9'), ('Nuclear', '4D4D4D'), ('Solar', 'FFC000'), ('Wind', '0EAFE2'), ('Other RE', '92D050')]
    sel = [cats.index(x) for x in ('FY16', 'FY21', 'FY26', 'Nov-26')]
    nf = o['nonfossil'][:-1] + [nf_n]
    B.slide('Capacity', 'Capacity',
        f"Installed Capacity – India's capacity has nearly doubled to {nov['Total']:.0f}GW (Nov'26); solar is now {pct(nov['Solar']/nov['Total'],0)} and non-fossil sources {pct(nf_n,0)}",
        [{'kind': 'stacked', 'title': 'India Installed Capacity by Source, GW', 'cats': cats, 'series': [(k, ser[k]) for k, _ in keys],
          'colors': [x for _, x in keys], 'label_series': ['Coal & Lignite', 'Solar'], 'totals': True, 'fmt': '#,##0'},
         {'kind': 'stacked100', 'title': 'Capacity Mix by Source, % of total', 'cats': cats,
          'series': [(k, [ser[k][i] / ser['Total'][i] for i in range(len(cats))]) for k, _ in keys], 'colors': [x for _, x in keys], 'fmt': '0%',
          'label_series': ['Coal & Lignite', 'Solar'], 'gap': 40,
          'highlight': {'from': 'FY21', 'to': 'Nov-26', 'label': f"Since FY21: coal down from {pct(ser['Coal & Lignite'][cats.index('FY21')]/ser['Total'][cats.index('FY21')],0)} to {pct(nov['Coal & Lignite']/nov['Total'],0)}, solar up from {pct(ser['Solar'][cats.index('FY21')]/ser['Total'][cats.index('FY21')],0)} to {pct(nov['Solar']/nov['Total'],0)}"}}],
        [f"Two phases: in FY07–17 coal capacity grew {pct(ph['c1'],1)} a year vs {pct(ph['d1'],1)} for peak demand, building a surplus; in FY17–26 coal grew only {pct(ph['c2'],1)} a year vs {pct(ph['d2'],1)} for demand",
         f"Solar is up {nov['Solar']/ser['Solar'][0]:.0f}x to {nov['Solar']:.0f}GW (incl. {rooftop_n/1000:.0f}GW rooftop); coal & lignite at {nov['Coal & Lignite']:.0f}GW ({pct(nov['Coal & Lignite']/nov['Total'],0)}) is still the largest single source",
         f"Non-fossil sources are {pct(nf_n,0)} of capacity (from {pct(nf[0],0)} in FY16) – the 50% target for 2030 was met early, in FY26",
         "The ~7GW fall in coal and gas capacity in Apr'25 was CEA taking long-idle plants off its list – not retirements"],
        SRC_CEA_MNRE, note="FY-end = March (FY25 = Mar-25 CEA report). Nov-26: CEA Installed Capacity Report and MNRE. Other RE = small hydro, bio-power, waste-to-energy. Hydro = large hydro incl. 7.4GW pumped storage.")

    # ============ 2. Additions ============
    ad = o['add']
    add_cats = ad['cats'] + ['8MFY27']
    # 8MFY27 (Mar-26 -> Nov-26) from CEA, adding back the Aug-26 temporary removal (370MW coal/lignite)
    ytd8 = {'Coal & Lignite': (ai(N26, 'Coal') + ai(N26, 'Lignite') - ai(M26, 'Coal') - ai(M26, 'Lignite') + 370) / 1000,
            'Hydro': (ai(N26, 'Hydro_large_incl_PSP') - ai(M26, 'Hydro_large_incl_PSP')) / 1000, 'Nuclear': (ai(N26, 'Nuclear') - ai(M26, 'Nuclear')) / 1000,
            'Solar': 30276.72 / 1000, 'Wind': 3674.18 / 1000}
    ytd8['Other RE'] = (ai(N26, 'RES_MNRE') - ai(M26, 'RES_MNRE')) / 1000 - ytd8['Solar'] - ytd8['Wind']
    k2 = [('Coal & Lignite', '336699'), ('Hydro', '0A83A9'), ('Nuclear', '4D4D4D'), ('Solar', 'FFC000'), ('Wind', '0EAFE2'), ('Other RE', '92D050')]
    ev = collections.defaultdict(float)
    for x in rd('C/capacity_events_by_fy_fuel.csv'):
        if x['fuel'] in ('coal', 'lignite', 'coal+lignite', 'gas', 'hydro', 'nuclear', 'diesel'): ev[(x['period'], x['metric'])] += float(x['value'])
    efy = ['FY20', 'FY21', 'FY22', 'FY23', 'FY24', 'FY25', 'FY26', 'FY27YTD_Apr-Nov26']
    g_add = [ev[(p, 'gross_mw_addition')] / 1000 for p in efy]
    g_ret = [-ev[(p, 'gross_mw_retirement')] / 1000 for p in efy]
    g_rem = [-(ev[(p, 'gross_mw_temp_removal')] + ev[(p, 'gross_mw_reclass_out')]) / 1000 for p in efy]
    tot_add = sum(g_add[:7]); tot_out = -sum(g_ret[:7]) - sum(g_rem[:7])
    fy26_tot = sum(ad[k][-1] for k, _ in k2)
    allv = {k: ad[k] + [ytd8[k]] for k, _ in k2}
    tot_y = [sum(max(0, allv[k][i]) for k, _ in k2) for i in range(len(add_cats))]
    sol_sh = [allv['Solar'][i] / tot_y[i] for i in range(len(add_cats))]
    i20 = add_cats.index('FY20')
    firm_sh = sum(max(0, allv[k][i]) for k in ('Coal & Lignite', 'Hydro', 'Nuclear') for i in range(i20, len(add_cats) - 1)) / sum(tot_y[i20:-1])
    B.slide('Capacity', 'Capacity',
        f"Capacity Additions – a record {fy26_tot:.0f}GW added in FY26, ~{pct(ad['Solar'][-1]/fy26_tot,0)} of it solar; coal, hydro and nuclear were only {pct(firm_sh,0)} of what India added in FY20–26",
        [{'kind': 'stacked', 'title': 'Net Capacity Additions by Source, GW', 'cats': add_cats, 'series': [(k, ad[k] + [ytd8[k]]) for k, _ in k2],
          'colors': [x for _, x in k2], 'fmt': '0', 'label_series': ['Coal & Lignite', 'Solar'], 'totals': True,
          'highlight': {'from': 'FY23', 'to': 'FY26', 'label': f"Additions up from {tot_y[add_cats.index('FY23')]:.0f}GW in FY23 to {fy26_tot:.0f}GW in FY26"}},
         {'kind': 'stacked100', 'title': 'Share of Net Additions by Source, %', 'cats': add_cats,
          'series': [(k, [max(0, v) / t for v, t in zip(ad[k] + [ytd8[k]], tot_y)]) for k, _ in k2], 'colors': [x for _, x in k2], 'fmt': '0%',
          'label_series': ['Coal & Lignite', 'Solar'], 'gap': 40,
          'highlight': {'from': 'FY22', 'to': '8MFY27', 'label': f"Solar is {pct(min(sol_sh[5:]),0)}–{pct(max(sol_sh[5:]),0)} of additions since FY22"}}],
        [f"FY26 additions: solar {ad['Solar'][-1]:.0f}GW, coal {ad['Coal & Lignite'][-1]:.1f}GW net, wind {ad['Wind'][-1]:.1f}GW, hydro {ad['Hydro'][-1]:.1f}GW; 8MFY27: solar {ytd8['Solar']:.0f}GW, coal {ytd8['Coal & Lignite']:.1f}GW net (3.7GW commissioned)",
         f"Solar has been {pct(min(sol_sh[5:]),0)}–{pct(max(sol_sh[5:]),0)} of each year's additions since FY22; coal, hydro and nuclear together were only {pct(firm_sh,0)} of FY20–26 additions",
         "The government's coal target has been raised twice: from 80GW by FY32, to 97GW by FY35 and now 105GW by FY36",
         "51.8GW of thermal is under construction (CEA, Oct'26): ~15GW is scheduled in FY27–FY29 and ~20GW in FY30; we expect ~26GW by FY30E"],
        SRC_CEA_MNRE, note="Net additions = change in installed capacity; FY26 and 8MFY27 exclude CEA's temporary removal of long-outage units (Apr-25, Aug-26). 8MFY27 = Apr-Nov 2026. Plans: PIB, Lok Sabha (Jul-26), CEA Broad Status (Oct-26).")

    # ============ 3. Ownership ============
    own = o['own']
    def ceatot(d, sec): return cea[(d, sec, 'Grand_Total')] / 1000
    from data12 import F
    ocats = [f'FY{i}' for i in range(16, 27)] + ['Nov-26']
    def dbo(r): return [(F('India - Installed Capacity', r).get(f'FY{i}') or 0) / 1000 for i in range(16, 25)]
    oc = {sec: dbo(r) + [ceatot(M25, sec), ceatot(M26, sec), ceatot(N26, sec)] for sec, r in (('Central', 47), ('State', 48), ('Private', 49))}
    def share(rows, fl):
        hist = [dbo(rows[2])[i] / (dbo(rows[0])[i] + dbo(rows[1])[i] + dbo(rows[2])[i]) for i in range(9)]
        return hist + [sum(cea[(d, 'Private', f)] for f in fl) / sum(cea[(d, 'All India', f)] for f in fl) for d in (M25, M26, N26)]
    ps_tot = share((47, 48, 49), ('Grand_Total',)); ps_coal = share((19, 20, 21), ('Coal', 'Lignite')); ps_re = share((43, 44, 45), ('RES_MNRE',))
    tot_o = [sum(oc[s][i] for s in oc) for i in range(len(ocats))]
    fuels = [('Coal & lignite', ('Coal', 'Lignite')), ('Gas', ('Gas',)), ('Hydro', ('Hydro_large_incl_PSP',)), ('Nuclear', ('Nuclear',)), ('Renewables', ('RES_MNRE',)), ('Total', ('Grand_Total',))]
    psh = [sum(cea[(N26, 'Private', f)] for f in fl) / sum(cea[(N26, 'All India', f)] for f in fl) for _, fl in fuels]
    priv_re = cea[(N26, 'Private', 'RES_MNRE')] / cea[(N26, 'Private', 'Grand_Total')]
    gov_coal = 1 - psh[0]
    B.slide('Capacity', 'Capacity',
        f"Ownership – private players own {pct(psh[-1],0)} of India's capacity, {pct(priv_re,0)} of it renewables; coal is still ~{pct(gov_coal,0)} owned by central and state utilities",
        [{'kind': 'stacked', 'title': 'Installed Capacity by Owner, GW', 'cats': ocats, 'series': [(s, oc[s]) for s in ('Central', 'State', 'Private')],
          'colors': ['336699', '0EAFE2', 'FFC000'], 'fmt': '#,##0', 'totals': True, 'gap': 40, 'label_series': ['Private'],
          'highlight': {'from': 'FY21', 'to': 'Nov-26', 'label': f"Private capacity up from {oc['Private'][ocats.index('FY21')]:.0f}GW (FY21) to {oc['Private'][-1]:.0f}GW (Nov'26), led by renewables"}},
         {'kind': 'line', 'title': 'Private Share of Capacity, %', 'cats': ocats,
          'series': [('Renewables', ps_re), ('Total', ps_tot), ('Coal & lignite', ps_coal)], 'fmt': '0%', 'colors': ['FFC000', '336699', 'A5A5A5'],
          'clean': True, 'show_vaxis': True, 'vmin': 0, 'vmax': 1}],
        [f"Private capacity rose from {oc['Private'][0]:.0f}GW (FY16) to {oc['Private'][-1]:.0f}GW (Nov'26) – from {pct(oc['Private'][0]/tot_o[0],0)} to {pct(psh[-1],0)} of the total – almost entirely through renewables",
         f"Renewables are {pct(psh[4],0)} private; coal & lignite is {pct(psh[0],0)} private and hydro {pct(psh[2],0)} – firm capacity is still mostly government-owned",
         "New coal is again led by central and state utilities (CEA: of 51.8GW under construction, 30GW is central/state and 21.6GW private)",
         "CEA's renewables owner split is provisional: central and state renewables jumped in Aug'25 and Jan'26 through reclassification, not new plants"],
        SRC_CEA_MNRE, note="FY16/FY20: India - Installed Capacity sheet; FY25, FY26, Nov-26: CEA Installed Capacity Report, utilities (captive excluded). Central includes NTPC/NHPC/NPCIL/DVC etc.; state = state gencos.")

    # ============ 4. Generation mix ============
    g = o['gen']; gy = o['gen_ytd']
    keys = [('Coal & Lignite', '336699'), ('Gas', 'A5A5A5'), ('Hydro', '0A83A9'), ('Nuclear', '4D4D4D'), ('Solar', 'FFC000'), ('Wind', '0EAFE2'), ('Other RE', '92D050')]
    i20 = g['cats'].index('FY20')
    inc = {k: g[k][-1] - g[k][i20] for k, _ in keys}; inct = sum(inc.values())
    growth = [(k, gy[k][0] / gy[k][1] - 1) for k in ['Coal & Lignite', 'Gas', 'Hydro', 'Nuclear', 'RE', 'Total']]
    def mix_row(i):
        v = [g['Coal & Lignite'][i], g['Gas'][i], g['Hydro'][i], g['Nuclear'][i], g['Solar'][i] + g['Wind'][i] + g['Other RE'][i]]; t = sum(v); return [x / t for x in v]
    yv = [gy['Coal & Lignite'][0], gy['Gas'][0], gy['Hydro'][0], gy['Nuclear'][0], gy['RE'][0]]; yt_ = sum(yv)
    rows_ = [mix_row(i) for i in range(len(g['cats']))] + [[x / yt_ for x in yv]]
    mix_ser = [(n, [r[j] for r in rows_]) for j, n in enumerate(['Coal & Lignite', 'Gas', 'Hydro', 'Nuclear', 'Renewables'])]
    re_sh = lambda i: mix_ser[4][1][i if i >= 0 else len(g['cats']) + i]
    B.slide('Capacity', 'Capacity',
        f"Generation Mix – coal still generates {pct(mix_ser[0][1][len(g['cats'])-1],0)} of India's power and met {pct(inc['Coal & Lignite']/inct,0)} of the rise in generation since FY20; renewables met {pct((inc['Solar']+inc['Wind']+inc['Other RE'])/inct,0)}",
        [{'kind': 'stacked', 'title': 'Power Generation by Source, bn units', 'cats': g['cats'], 'series': [(k, g[k]) for k, _ in keys],
          'colors': [x for _, x in keys], 'fmt': '#,##0', 'label_series': ['Coal & Lignite'], 'totals': True},
         {'kind': 'stacked100', 'title': 'Generation Mix by Source, % of total', 'cats': g['cats'] + ['8MFY27'],
          'series': mix_ser, 'colors': ['336699', 'A5A5A5', '0A83A9', '4D4D4D', '92D050'], 'fmt': '0%', 'label_series': ['Coal & Lignite', 'Renewables'], 'gap': 40,
          'highlight': {'from': 'FY21', 'to': '8MFY27', 'label': f"Renewables up from {pct(mix_ser[4][1][g['cats'].index('FY21')],0)} (FY21) to {pct(mix_ser[4][1][-1],0)} (8MFY27) of generation; coal {pct(mix_ser[0][1][-1],0)} in 8MFY27"}}],
        [f"Coal is {pct(mix_ser[0][1][len(g['cats'])-1],0)} of generation (FY26) but ~{pct(o['cap']['Coal & Lignite'][-2]/o['cap']['Total'][-2],0)} of capacity; renewables rose from {pct(re_sh(0),0)} (FY16) to {pct(re_sh(-1),0)} of generation",
         f"Of the {inct:.0f}bn-unit rise in generation over FY20–26, coal supplied {inc['Coal & Lignite']:.0f}bn units ({pct(inc['Coal & Lignite']/inct,0)}) and solar {inc['Solar']:.0f}bn ({pct(inc['Solar']/inct,0)})",
         f"8MFY27: renewables +{pct(growth[4][1],0)}, nuclear +{pct(growth[3][1],0)} and coal +{pct(growth[0][1],0)} met the demand rebound; hydro fell {pct(-growth[2][1],0)} on a weaker monsoon",
         "At the evening peak coal does even more of the work: ~189GW, about 75% of generation at the 2026 summer non-solar peak (Lok Sabha, Jul'26)"],
        'Source: Central Electricity Authority, MNRE, Lok Sabha (Parliament replies), Avendus Spark Research', note='Generation: CEA (Generation sheet; solar/wind from Renewables sheet). 8MFY27 = Apr-Nov 2026 vs Apr-Nov 2025. Evening-peak figure: Lok Sabha Starred Q.73, 23-Jul-2026.')

    # ============ 5. PLF ============
    plf = {x['period']: {} for x in rd('C/thermal_PAF_PLF_annual.csv')}
    for x in rd('C/thermal_PAF_PLF_annual.csv'):
        if x['metric'] == 'PLF_pct': plf[x['period']][x['sector_or_fuel']] = float(x['value']) / 100
    pyrs = ['FY19', 'FY20', 'FY21', 'FY22', 'FY23', 'FY24', 'FY25', 'FY26']
    def ytd(r): mm = M('PLFs', r); ks = MON[MON.index('Apr-26'):MON.index('Nov-26') + 1]; return sum(mm[k] for k in ks) / len(ks)
    ser_p = [('All-India', [plf[y]['All India'] for y in pyrs] + [ytd(9)]), ('Central', [plf[y]['Central'] for y in pyrs] + [ytd(5)]),
             ('State', [plf[y]['State'] for y in pyrs] + [ytd(6)]), ('Private IPP', [plf[y]['Private IPP'] for y in pyrs] + [ytd(7)])]
    cap = o['cap']
    re_cap = [r / t for r, t in zip(cap['RE'][:-1], cap['Total'][:-1])]
    p = o['plf']
    B.slide('Capacity', 'Capacity',
        f"Plant Load Factors – coal PLF dipped to {pct(plf['FY26']['All India'],0)} in FY26 and is back to ~{pct(ser_p[0][1][-1],0)} in 8MFY27; renewables are {pct(re_cap[-1],0)} of capacity but {pct(o['re_share_gen'][-1],0)} of generation",
        [{'kind': 'line', 'title': 'Coal & Lignite PLF by Sector, %', 'cats': pyrs + ['8MFY27'], 'series': ser_p, 'fmt': '0%',
          'colors': ['336699', '0EAFE2', 'A5A5A5', 'FFC000'], 'clean': True, 'show_vaxis': True, 'vmin': 0.4, 'vmax': 0.8,
          'highlight': {'from': 'FY21', 'to': 'FY25', 'label': f"Demand-led recovery: {pct(min(plf['FY21']['All India'], 0.544),0)} in FY21 to {pct(plf['FY25']['All India'],0)} in FY25"}},
         {'kind': 'line', 'title': 'Renewables: Share of Capacity vs Share of Generation, %', 'cats': o['gen']['cats'],
          'series': [('Share of capacity', re_cap), ('Share of generation', o['re_share_gen'])], 'fmt': '0%', 'colors': ['FFC000', '336699'], 'show_vaxis': True, 'vmin': 0, 'vmax': 0.5}],
        [f"Coal PLF tracks demand: {pct(plf['FY25']['All India'],0)} in FY25, {pct(plf['FY26']['All India'],0)} in FY26 (mild year, strong hydro) and ~{pct(ser_p[0][1][-1],0)} in 8MFY27",
         f"Private IPPs ({pct(plf['FY26']['Private IPP'],0)} in FY26) now run close to central plants ({pct(plf['FY26']['Central'],0)}) and well above state plants ({pct(plf['FY26']['State'],0)}) – up from {pct(plf['FY21']['Private IPP'],0)} in FY21",
         f"In FY26 nuclear ran at ~{pct(p['Nuclear'][-1],0)} and hydro at ~{pct(p['Hydro'][-1],0)} (monsoon-driven); solar CUF on CEA data is ~{pct(p['Solar'][-1],0)} and wind ~{pct(p['Wind'][-1],0)}",
         f"Because solar runs only ~{pct(p['Solar'][-1],0)} of the time, renewables at {pct(re_cap[-1],0)} of capacity produce only {pct(o['re_share_gen'][-1],0)} of power – each GW of solar replaces far less than a GW of coal"],
        SRC_CEA_MNRE, note="Coal PLF FY19-FY26: CEA Annual Reports (official); 8MFY27 = average of monthly PLFs Apr-Nov 2026 (PLFs sheet). CEA has not published plant availability (PAF) since FY18 (70.7%). Solar CUF understated as rooftop capacity is not fully captured in generation.")

    # ============ 6. Fuel position ============
    cs = collections.defaultdict(dict)
    for x in rd('B/coal_stock_cea_monthend.csv'):
        if x['value']: cs[x['date']][x['metric']] = float(x['value'])
    cdates = sorted(cs)
    clab = [datetime.date.fromisoformat(d).replace(day=1) for d in cdates]
    gas = {}
    for x in rd('B/gas_consumption_power_ppac.csv'):
        if x['unit'].startswith('MMSCMD') and x['value']: gas[(x['date'], x['metric'])] = float(x['value'])
    gfy = ['FY20', 'FY21', 'FY22', 'FY23', 'FY24', 'FY25 (P)', 'FY26 (P)']
    m27 = [f'2026-{m:02d}' for m in range(4, 11)]
    def gavg(met): return sum(gas[(m, met)] for m in m27) / len(m27)
    gdom = [gas[(f, 'ng_consumption_power_domestic')] for f in gfy] + [gavg('ng_consumption_power_domestic')]
    grl = [gas[(f, 'ng_consumption_power_rlng')] for f in gfy] + [gavg('ng_consumption_power_rlng')]
    gtot = [a + b for a, b in zip(gdom, grl)]
    gas_gw = gtot[-1] / 4.5
    def at(d, m): return cs[d].get(m)
    lo = min(cdates[-8:], key=lambda d: cs[d]['days_of_stock_derived'])
    B.slide('Capacity', 'Capacity',
        f"Fuel Position – coal stocks at plants fell to {at(lo,'days_of_stock_derived'):.1f} days in {datetime.date.fromisoformat(lo).strftime("%b'%y")} – the lowest since at least Mar'22; gas supply can run only ~{gas_gw:.0f}GW of India's ~{nov['Gas & Diesel']:.0f}GW of gas plants",
        [{'kind': 'line', 'title': 'Coal Stock at Power Plants, Days of Requirement (month-end)', 'cats': clab,
          'series': [('Days of stock', [cs[d]['days_of_stock_derived'] for d in cdates])], 'fmt': '0', 'colors': ['336699'], 'clean': True, 'show_vaxis': True, 'vmin': 0, 'vmax': 24, 'legend': False, 'date_major': 12,
          'highlight': {'from': str(datetime.date(2026, 3, 1)), 'to': str(clab[-1]), 'label': f"2026 drawdown: {at('2026-03-31','days_of_stock_derived'):.0f} days in Mar'26, {at(lo,'days_of_stock_derived'):.1f} in Oct'26"}},
         {'kind': 'stacked', 'title': 'Natural Gas Supplied to Power Plants, MMSCMD', 'cats': ['FY20', 'FY21', 'FY22', 'FY23', 'FY24', 'FY25', 'FY26', '7MFY27'],
          'series': [('Domestic gas', gdom), ('Imported LNG', grl)], 'colors': ['336699', '0EAFE2'], 'fmt': '0.0', 'totals': True, 'label_series': ['Domestic gas']}],
        [f"Coal stock at plants fell from {at('2026-03-31','coal_stock_total'):.0f}MT ({at('2026-03-31','days_of_stock_derived'):.0f} days) in Mar'26 to {at(lo,'coal_stock_total'):.0f}MT ({at(lo,'days_of_stock_derived'):.1f} days) in {datetime.date.fromisoformat(lo).strftime("%b'%y")}, with {at(lo,'plants_critical_stock_count'):.0f} plants critical – below the FY23 crisis low ({at('2022-04-30','days_of_stock_derived'):.0f} days)",
         f"The drawdown came as coal plants ran hard through a hot, dry 2026 with weak hydro – the same months as the evening shortages; stocks are rebuilding ({at(cdates[-1],'days_of_stock_derived'):.0f} days by mid-Dec'26)",
         f"Gas to power has fallen from {gtot[0]:.0f} to ~{gtot[-1]:.0f} MMSCMD since FY20 – enough to run only ~{gas_gw:.0f}GW at full load, so most gas capacity is stranded for lack of affordable fuel",
         "Fuel, not just capacity, limits how much firm power is actually available on a peak evening"],
        'Source: CEA (daily coal stock report), PPAC, Avendus Spark Research',
        note="Days of stock = stock / daily requirement at 85% PLF (CEA prints no all-India days figure). Critical = stock below 25% of normative. Gas: PPAC sectoral consumption; FY25-26 provisional; 7MFY27 = Apr-Oct 2026 average. Full-load conversion assumes ~4.5 MMSCMD per GW.")

    # ============ 7. Firm capacity vs evening peak ============
    def mon(k, label): return M('India - Installed Capacity', k)[label]
    pts = [('FY20', 'Mar-20'), ('FY21', 'Mar-21'), ('FY22', 'Mar-22'), ('FY23', 'Mar-23'), ('FY24', 'Mar-24'), ('FY25', 'Mar-25'), ('FY26', 'Mar-26'), ('8MFY27', 'Nov-26')]
    firm = [sum(mon(r, m) for r in (5, 6, 8, 9)) / 1000 for _, m in pts]
    gasc = [mon(6, m) / 1000 for _, m in pts]
    evening = [182.591, 179.382, 190.417, 201.724, 221.037, 235.679, 237.813, 255.952]
    gas_mm = [gas[(f, 'ng_consumption_power_total')] for f in gfy] + [gavg('ng_consumption_power_total')]
    firm_adj = [f - gc + min(gc, gm / 4.5) for f, gc, gm in zip(firm, gasc, gas_mm)]
    r_n = [f / e for f, e in zip(firm, evening)]; r_a = [f / e for f, e in zip(firm_adj, evening)]
    sp_n = [f - e for f, e in zip(firm, evening)]; sp_a = [f - e for f, e in zip(firm_adj, evening)]
    gf = (firm[-1] / firm[0]) ** (1 / 6.67) - 1; ge = (evening[-1] / evening[0]) ** (1 / 7) - 1
    B.slide('Capacity', 'Capacity',
        f"Supply Position at Peak – plants that can run after sunset grew {pct(gf,1)} a year since FY20 vs {pct(ge,0)} for the evening peak; the spare firm capacity above the evening peak has shrunk from {sp_n[0]:.0f}GW to {sp_n[-1]:.0f}GW",
        [{'kind': 'bar', 'title': 'Firm Capacity (Coal, Gas, Hydro, Nuclear) vs Evening (Non-solar) Peak Demand, GW', 'cats': [p_ for p_, _ in pts],
          'series': [('Firm capacity', firm), ('Evening peak demand', evening)], 'fmt': '0', 'colors': ['336699', 'C00000'], 'neg_red': False},
         {'kind': 'bar', 'title': 'Spare Firm Capacity above the Evening Peak (firm capacity less evening peak), GW', 'cats': [p_ for p_, _ in pts],
          'series': [('Spare firm capacity, GW', sp_n)], 'fmt': '0', 'colors': ['336699'], 'neg_red': False, 'legend': False,
          'highlight': {'from': 'FY20', 'to': '8MFY27', 'label': f"Spare capacity down from {sp_n[0]:.0f}GW in FY20 to {sp_n[-1]:.0f}GW in 8MFY27"}}],
        [f"Firm capacity rose from {firm[0]:.0f}GW to {firm[-1]:.0f}GW since FY20, while the evening peak rose from {evening[0]:.0f}GW to {evening[-1]:.0f}GW",
         f"The spare margin has fallen from {sp_n[0]:.0f}GW ({pct(sp_n[0]/evening[0],0)} of the peak) to {sp_n[-1]:.0f}GW ({pct(sp_n[-1]/evening[-1],0)}); counting only the gas plants that gas supply can actually run, it is ~{sp_a[-1]:.0f}GW – before plant breakdowns and low coal stocks",
         f"In the daytime India has spare capacity – {nov['Solar']:.0f}GW of solar covers the midday peak; after sunset the cushion is thin, hence evening shortages on 167 of 244 days in 8MFY27",
         "Pumped storage (7.4GW operating, 16.8GW under construction) and ~17GWh of batteries help, but are still small relative to a 256GW evening peak"],
        SRC_CEA_MNRE.replace('MNRE', 'Grid-India, PPAC'),
        note="Firm capacity = coal & lignite + gas + large hydro (incl. pumped storage) + nuclear, nameplate, at March of each FY (Nov-26 for 8MFY27). Evening peak = highest non-solar-hour demand of the year (Grid-India daily data). Gas-adjusted: gas capacity limited to what PPAC gas supply can run (4.5 MMSCMD/GW). No plant-availability adjustment (CEA has not published PAF since FY18). From Apr-25 CEA temporarily removed ~7.3GW of long-idle units.")
