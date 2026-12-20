"""Section 3 – Thermal power (coal & gas)."""
import csv, json, collections
S3 = '/tmp/claude-0/s/825975579187/scratchpad/s3data/'
def pct(x, d=0): return f"{x*100:.{d}f}%"
def rd(p): return list(csv.DictReader(open(S3 + p)))
SRC = 'Source: Central Electricity Authority, Avendus Spark Research'


def part_thermal(B, o):
    from data12 import F, M, MON
    plf_fy = F('PLFs', 9); mplf = M('PLFs', 9)
    def ytd(r, fy):  # Apr-Nov average of monthly PLF for FY 'fy' (e.g. 27)
        mm = M('PLFs', r); ks = [f'{m}-{fy-1:02d}' for m in ('Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov')]
        v = [mm[k] for k in ks if mm.get(k)]; return sum(v) / len(v)

    # ============ 1. Coal PLF over 20 years + peak demand vs coal capacity ============
    yrs = [f'FY{y:02d}' for y in range(6, 27)]
    official = {'FY26': 0.6518}                                     # CEA Annual Report 2025-26 (DB FY26 cell was wrong)
    plf_l = [official.get(y, plf_fy[y]) for y in yrs] + [ytd(9, 27)]
    cats1 = yrs + ['8MFY27']
    capm = M('India - Installed Capacity', 5); capf = F('India - Installed Capacity', 5); pk = F('Supply Demand', 5)
    def coalcap(y):
        k = f'Mar-{y % 100:02d}'
        return capm.get(k) if y >= 13 and capm.get(k) else capf[f'FY{y % 100:02d}']
    pkm = M('Supply Demand', 5)
    pk27 = max(pkm[k] for k in MON[MON.index('Apr-26'):MON.index('Nov-26') + 1])
    ratio = [pk[f'FY{y:02d}'] * 1000 / coalcap(2000 + y) for y in range(6, 27)] + [pk27 * 1000 / capm['Nov-26']]
    i21 = cats1.index('FY21'); i17 = cats1.index('FY17')
    B.slide('Thermal', 'Capacity',
        f"Coal PLF – back to ~{pct(plf_l[-1],0)} in 8MFY27 from a low of {pct(plf_l[i21],0)} in FY21, close to the levels of the FY06–FY10 shortage years; peak demand is again outgrowing coal capacity",
        [{'kind': 'bar', 'title': 'All-India Coal & Lignite PLF, %', 'cats': cats1, 'series': [('Coal PLF', plf_l)], 'fmt': '0%', 'gap': 40,
          'highlight': {'from': 'FY21', 'to': '8MFY27', 'label': f"Up from {pct(plf_l[i21],0)} in FY21 to {pct(plf_l[-1],0)} in 8MFY27"}},
         {'kind': 'bar', 'title': 'Peak Demand as a Multiple of Coal & Lignite Capacity, x', 'cats': cats1, 'series': [('Peak demand / coal capacity', ratio)],
          'fmt': '0.00', 'gap': 40, 'vmin': 0, 'vmax': 1.7,
          'highlight': {'from': 'FY17', 'to': '8MFY27', 'label': f"Up from {ratio[i17]:.2f}x in FY17 to {ratio[-1]:.2f}x in 8MFY27"}}],
        [f"Coal PLF was {pct(min(plf_l[:5]),0)}–{pct(max(plf_l[:5]),0)} in FY06–FY10, when India ran power shortages; it fell to {pct(plf_l[i21],0)} by FY21 as coal capacity outran demand",
         f"It has recovered to {pct(plf_fy['FY25'],0)} in FY25, {pct(official['FY26'],0)} in mild FY26 and ~{pct(plf_l[-1],0)} in 8MFY27",
         f"Peak demand was {ratio[0]:.2f}x coal capacity in FY06, fell to {ratio[i17]:.2f}x in FY17 after the coal building boom, and is back to {ratio[-1]:.2f}x",
         "The daytime peak is now met partly by solar, so the ratio overstates daytime stress – but after sunset coal is what meets it"],
        SRC, note="Coal PLF: PLFs sheet (FY06-FY25), CEA Annual Report 2025-26 for FY26 (65.18%), 8MFY27 = average of Apr-Nov 2026 monthly PLFs. Coal capacity at March of each year (Nov-26 for 8MFY27); peak = highest monthly peak of the year.")

    json.dump({'cats': cats1, 'plf': plf_l, 'ratio': ratio, 'coalcap_mw': [coalcap(2000 + y) for y in range(6, 27)] + [capm['Nov-26']],
               'peak_gw': [pk[f'FY{y:02d}'] for y in range(6, 27)] + [pk27]}, open(S3 + 'own/slide1.json', 'w'))
    # ============ 2. PLF by sector: 8MFY27 vs 8MFY26 + monthly pattern ============
    secs = [('All-India', 9), ('Central', 5), ('State', 6), ('Private IPPs', 7)]
    y26 = [ytd(r, 26) for _, r in secs]; y27 = [ytd(r, 27) for _, r in secs]
    mons = ['Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec', 'Jan', 'Feb', 'Mar']
    def fys(fy):
        return [mplf.get(f'{m}-{(fy - 1) % 100 if i < 9 else fy % 100:02d}') or None for i, m in enumerate(mons)]
    bps = [(b - a) * 10000 for a, b in zip(y26, y27)]
    B.slide('Thermal', 'Capacity',
        f"PLF by Sector – coal PLF is up {bps[0]:.0f}bps to {pct(y27[0],0)} in 8MFY27; private IPPs ({pct(y27[3],0)}) run hottest, state gencos ({pct(y27[2],0)}) lag",
        [{'kind': 'bar', 'title': 'Coal & Lignite PLF by Sector: 8MFY26 vs 8MFY27 (Apr–Nov), %', 'cats': [s for s, _ in secs],
          'series': [('8MFY26', y26), ('8MFY27', y27)], 'fmt': '0%', 'colors': ['A5A5A5', '336699'], 'vmin': 0, 'vmax': 0.95},
         {'kind': 'line', 'title': 'All-India Coal & Lignite PLF by Month, %', 'cats': mons,
          'series': [('FY25', fys(25)), ('FY26', fys(26)), ('FY27', fys(27))], 'fmt': '0%', 'colors': ['BFBFBF', '0EAFE2', 'C00000'],
          'clean': True, 'show_vaxis': True, 'vmin': 0.5, 'vmax': 0.8}],
        [f"8MFY27 vs 8MFY26: all-India +{bps[0]:.0f}bps, central +{bps[1]:.0f}bps, state +{bps[2]:.0f}bps, private IPPs +{bps[3]:.0f}bps",
         f"Private IPPs ({pct(y27[3],0)}) now run ahead of central plants ({pct(y27[1],0)}); state gencos ({pct(y27[2],0)}) remain the least utilised, with older and costlier units",
         f"FY27 has run above FY26 in every month since April, peaking at {pct(max(v for v in fys(27) if v),0)}; the usual dip in the monsoon months (Jul–Sep) was shallower as hydro output fell",
         "PLF follows demand and hydro: the hot, dry months push coal plants hardest, which is when evening shortages occur"],
        SRC, note='Monthly PLFs from CEA (PLFs sheet: Central row 5, State row 6, Private IPP row 7, All-India row 9). 8M = simple average of Apr-Nov monthly PLFs.')

    # ============ 3. Who owns coal and gas ============
    oc = rd('T4/owner_capacity_coal_gas_nov2026.csv')
    nm = lambda s: s.replace('State: ', '').replace(' (incl. JVs)', '').replace('JVs/subsidiaries', 'JVs/subs')
    coal = sorted([x for x in oc if 'Others' not in x['owner_group'] and 'Other' not in x['owner_group']], key=lambda x: -float(x['coal_plus_lignite_MW'] or 0))[:12]
    tot_c = sum(float(x['coal_plus_lignite_MW'] or 0) for x in oc); tot_g = sum(float(x['gas_MW'] or 0) for x in oc)
    sec_c = collections.defaultdict(float); sec_g = collections.defaultdict(float)
    for x in oc: sec_c[x['sector']] += float(x['coal_plus_lignite_MW'] or 0); sec_g[x['sector']] += float(x['gas_MW'] or 0)
    def by_sector(rows, key):
        rows = list(reversed(rows))
        return [(s, [float(x[key]) / 1000 if x['sector'] == s else 0 for x in rows]) for s in ('Central', 'State', 'Private')], [nm(x['owner_group']) for x in rows]
    cser, ccat = by_sector(coal, 'coal_plus_lignite_MW')
    gas = sorted([x for x in oc if float(x['gas_MW'] or 0) >= 500 and 'Other' not in x['owner_group']], key=lambda x: -float(x['gas_MW']))[:10]
    gser, gcat = by_sector(gas, 'gas_MW')
    ntpc = sum(float(x['coal_plus_lignite_MW']) for x in oc if x['owner_group'].startswith('NTPC'))
    adani = next(float(x['coal_plus_lignite_MW']) for x in oc if x['owner_group'] == 'Adani Power')
    gplf = {(x['FY'], x['sector']): float(x['ytd_PLF_pct']) / 100 for x in rd('T4/gas_plf_by_sector_FY12_FY27YTD.csv')}
    torrent_g = next(float(x['gas_MW']) for x in oc if x['owner_group'] == 'Torrent Power')
    B.slide('Thermal', 'Capacity',
        f"Who Owns Thermal – NTPC group holds {pct(ntpc/tot_c,0)} of India's {tot_c/1000:.0f}GW of coal; capacity is split almost equally between central ({pct(sec_c['Central']/tot_c,0)}), state ({pct(sec_c['State']/tot_c,0)}) and private ({pct(sec_c['Private']/tot_c,0)}) owners",
        [{'kind': 'hstacked', 'title': "Coal & Lignite Capacity by Owner, Nov'26, GW (12 largest)", 'cats': ccat, 'series': cser, 'colors': ['336699', '0EAFE2', 'FFC000'],
          'fmt': '0.0;;', 'gap': 40},
         {'kind': 'hstacked', 'title': "Gas Capacity by Owner, Nov'26, GW", 'cats': gcat, 'series': gser, 'colors': ['336699', '0EAFE2', 'FFC000'], 'fmt': '0.0;;', 'gap': 40}],
        [f"NTPC (incl. JVs) owns {ntpc/1000:.0f}GW of coal; Adani Power is the largest private owner at {adani/1000:.1f}GW ({pct(adani/tot_c,0)}), ahead of Tata Power, Reliance Power and JSW Energy",
         f"State gencos own {sec_c['State']/1000:.0f}GW; Maharashtra (MAHAGENCO), UP and Rajasthan are the largest",
         f"Of {tot_g/1000:.0f}GW of gas capacity, central owners hold {pct(sec_g['Central']/tot_g,0)}; Torrent Power ({torrent_g/1000:.1f}GW) is the largest private owner",
         f"Gas plants ran at {pct(gplf[('FY27 YTD','All India')] if ('FY27 YTD','All India') in gplf else gplf[('FY26','All India')],0)} PLF in FY27 so far ({pct(gplf[('FY12','All India')],0)} in FY12) – most gas capacity sits idle for lack of affordable fuel"],
        SRC, note="Owner totals from CEA station-wise generation report (Nov-26), reconciled to CEA all-India totals (coal & lignite 231.4GW, gas 19.1GW). Owner attribution of acquired plants by Avendus Spark Research (Adani incl. Mahan, Korba, Coastal Energen). Captive plants excluded; Adani Godda (exports to Bangladesh) not in CEA utility list.")

    # ============ 4. PLF by developer ============
    big = sorted([x for x in oc if 'Other' not in x['owner_group'] and x['coal_lig_PLF_AprNov26_pct']], key=lambda x: -float(x['coal_plus_lignite_MW'] or 0))[:14]
    big.sort(key=lambda x: float(x['coal_lig_PLF_AprNov26_pct']))
    pser = [(s, [float(x['coal_lig_PLF_AprNov26_pct']) / 100 if x['sector'] == s else 0 for x in big]) for s in ('Central', 'State', 'Private')]
    cp = json.load(open(S3 + 'own/central_plf.json'))['plf']
    cy = ['FY23', 'FY24', 'FY25', 'FY26']
    t4p = {x['owner_group']: float(x['coal_lig_PLF_AprNov26_pct']) / 100 for x in oc if x['coal_lig_PLF_AprNov26_pct']}
    allind = next(float(x['PLF_pct']) for x in rd('T4/owner_monthly_plf_Apr-Nov2026.csv') if x['owner_group'] == 'ALL INDIA' and x['fuel'] == 'Coal+Lignite' and x['month'] == '2026-11')
    top = big[-1]; bot = big[0]
    priv = [x for x in big if x['sector'] == 'Private']
    B.slide('Thermal', 'Capacity',
        f"PLF by Owner – among the 14 largest coal owners, {nm(top['owner_group'])} ({float(top['coal_lig_PLF_AprNov26_pct']):.0f}%) ran hottest in 8MFY27 and {nm(bot['owner_group'])} ({float(bot['coal_lig_PLF_AprNov26_pct']):.0f}%) the least; NTPC ran at {float(next(x for x in oc if x['owner_group']=='NTPC (parent)')['coal_lig_PLF_AprNov26_pct']):.0f}%",
        [{'kind': 'hstacked', 'title': 'Coal & Lignite PLF by Owner, 8MFY27 (Apr–Nov), % – 14 largest owners', 'cats': [nm(x['owner_group']) for x in big],
          'series': pser, 'colors': ['336699', '0EAFE2', 'FFC000'], 'fmt': '0%;;', 'gap': 30},
         {'kind': 'line', 'title': 'Central Sector Coal PLF by Owner, FY23–FY26, %', 'cats': cy,
          'series': [(k, [cp[k].get(y) for y in cy]) for k in ('NTPC (standalone)', 'NTPC JVs & subsidiaries', 'DVC', 'NLC (incl. JVs)')],
          'fmt': '0%', 'colors': ['336699', '0EAFE2', 'FFC000', 'A5A5A5'], 'clean': True, 'show_vaxis': True, 'vmin': 0.4, 'vmax': 0.85}],
        [f"Across all owners with 2GW+, the hottest-running are mostly private plants with long-term PPAs: {', '.join(f'{nm(x['owner_group'])} {float(x['coal_lig_PLF_AprNov26_pct']):.0f}%' for x in sorted([y for y in oc if y['sector'] == 'Private' and 'Other' not in y['owner_group'] and y['coal_lig_PLF_AprNov26_pct'] and float(y['coal_plus_lignite_MW'] or 0) >= 2000], key=lambda x: -float(x['coal_lig_PLF_AprNov26_pct']))[:4])}",
         f"NTPC ran at {pct(t4p['NTPC (parent)'],0)} in 8MFY27 after {pct(cp['NTPC (standalone)']['FY26'],0)} in FY26 and {pct(cp['NTPC (standalone)']['FY25'],0)} in FY25; DVC at {pct(t4p['DVC'],0)}; NLC's lignite plants lag at {pct(t4p['NLC India (incl. JVs)'],0)}",
         f"Most state gencos run at 50–65%, well below central and private plants – the main pool of under-used coal capacity",
         "The spread between owners reflects plant age, fuel cost and contracts more than demand"],
        SRC, note="8MFY27 PLF by owner: CEA station-wise generation report Apr-Nov 2026 (generation / capacity x hours). Central trend FY23-FY26: India_Power_Sector_DataBase (Central plant-wise sheet), coal plants only. Owner attribution of acquired plants by Avendus Spark Research.")

    # ============ 5. Merchant exposure ============
    t3 = rd('T3/company_thermal_merchant.csv')
    def g(c, m):
        return next((x['value'] for x in t3 if x['company'] == c and x['metric'].startswith(m)), None)
    cos = ['Torrent Power', 'JSW Energy', 'CESC', 'Tata Power', 'Adani Power']
    base = [float(g(c, 'Thermal merchant share (2023 baseline)')) / 100 if g(c, 'Thermal merchant share (2023 baseline)') else None for c in cos]
    now = {'Torrent Power': 0.33, 'JSW Energy': 0.055, 'CESC': 0.17, 'Tata Power': 0.0, 'Adani Power': 0.05}
    B.slide('Thermal', 'Capacity',
        "Merchant Exposure – private thermal capacity is now almost fully tied up in long-term PPAs; merchant volumes are falling even as merchant prices stay high (~Rs7/kWh)",
        [{'kind': 'bar', 'title': 'Untied / Merchant Share of Thermal Capacity: 2023 vs Q2FY27, %', 'cats': cos,
          'series': [('2023', base), ('Q2FY27', [now[c] for c in cos])], 'fmt': '0%', 'colors': ['A5A5A5', '336699'], 'vmin': 0, 'vmax': 0.65},
         {'kind': 'bar', 'title': 'Short-term / Merchant Sales, Q2FY26 vs Q2FY27, bn units', 'cats': ['Adani Power', 'JSW Energy (thermal)'],
          'series': [('Q2FY26', [5.6, 1.442]), ('Q2FY27', [3.2, 0.999])], 'fmt': '0.0', 'colors': ['A5A5A5', '336699'], 'gap': 150}],
        ["Adani Power has 95% of operating capacity tied up in long- and medium-term PPAs, JSW Energy ~95% and Tata Power all of its thermal fleet; in 2023 JSW had 26% and Torrent 52% untied",
         "Merchant volumes fell as capacity moved to PPAs: Adani 3.2bn units in Q2FY27 vs 5.6bn a year ago (12% of sales vs 24%); JSW thermal 1.0bn vs 1.4bn",
         "Merchant prices are still high: Adani realised Rs7.2/kWh (+33% YoY) and JSW Rs6.9/kWh vs a day-ahead market average of Rs5.7",
         "Torrent's gas fleet (~1.5GW untied) is the main merchant exposure left, but high LNG prices limit how much it can sell"],
        'Source: Company filings, Avendus Spark Research',
        note="2023: Avendus Spark Sector Update (Sep-23). Q2FY27 shares from company presentations and annual reports; JSW (5,632/5,958MW) and CESC (non-long-term 353/2,125MW) derived from disclosed MW; Torrent ~1.5GW untied of 4.5GW thermal. Tata Power FY26 annual report classifies no thermal capacity as merchant.")

    # ============ 6. Execution track record ============
    ta = [x for x in rd('T1/thermal_target_vs_actual_allindia.csv') if x['fy'] != 'FY27']
    tn = [x for x in rd('T1/thermal_target_vs_actual_ntpc.csv') if x['fy'] != 'FY27']
    fyx = [x['fy'] for x in ta]
    t_a = [float(x['cea_target_mw']) / 1000 for x in ta]; a_a = [float(x['cea_actual_total_mw']) / 1000 for x in ta]
    t_n = [float(x['ntpc_group_target_mw']) / 1000 for x in tn]; a_n = [float(x['ntpc_group_actual_total_mw']) / 1000 for x in tn]
    miss_a = sum(a < t for a, t in zip(a_a, t_a)); miss_n = sum(a < t for a, t in zip(a_n, t_n))
    i18 = fyx.index('FY18'); miss18 = sum(a < t for a, t in zip(a_a[i18:], t_a[i18:]))
    ach18 = sum(a_a[i18:]) / sum(t_a[i18:]); achall = sum(a_a) / sum(t_a)
    fy27 = next(x for x in rd('T1/thermal_target_vs_actual_allindia.csv') if x['fy'] == 'FY27')
    B.slide('Thermal', 'Capacity',
        f"Execution Track Record – India missed its thermal capacity target in {miss_a} of the last {len(fyx)} years; since FY18 it has added only {pct(ach18,0)} of what was targeted",
        [{'kind': 'barline', 'title': 'India – Thermal Capacity: Target vs Actual Additions, GW, and Achievement (%)', 'cats': fyx,
          'series': [('Target', t_a), ('Actual', a_a), ('Achievement, %', [a / t for a, t in zip(a_a, t_a)], 'line')], 'fmt': '0', 'colors': ['A5A5A5', '336699'],
          'line_min': 0, 'line_max': 3.5, 'line_labels': False,
          'highlight': {'from': 'FY18', 'to': 'FY26', 'label': f"FY18–FY26: {sum(a_a[i18:]):.0f}GW added vs {sum(t_a[i18:]):.0f}GW targeted"}},
         {'kind': 'barline', 'title': 'NTPC Group – Thermal Capacity: Target vs Actual Additions, GW, and Achievement (%)', 'cats': fyx,
          'series': [('Target', t_n), ('Actual', a_n), ('Achievement, %', [a / t if t else None for a, t in zip(a_n, t_n)], 'line')], 'fmt': '0.0',
          'colors': ['A5A5A5', '336699'], 'line_min': 0, 'line_max': 3.5, 'line_labels': False}],
        [f"All-India: the target was missed in {miss_a} of {len(fyx)} years (FY08–FY26); India added {pct(achall,0)} of the targeted thermal capacity overall, and {pct(ach18,0)} since FY18 ({miss18} misses in {len(fyx)-i18} years)",
         f"The FY12–FY16 boom is the exception: additions beat targets as private IPPs commissioned plants in quick succession – many later became stressed assets",
         f"NTPC group missed its target in {miss_n} of {len(fyx)} years; it added {a_n[-1]:.1f}GW in FY26 against {t_n[-1]:.1f}GW targeted, after nothing in FY25",
         f"FY26 additions of {a_a[-1]:.1f}GW were the highest since FY17; FY27 has added {float(fy27['cea_actual_total_mw'])/1000:.1f}GW so far against a {float(fy27['cea_target_mw'])/1000:.1f}GW target – delays to the new build are the norm, not the exception"],
        SRC, note="CEA Broad Status of Thermal Power Projects, March/April issues FY08-FY26 (target vs actual, coal, lignite and gas, gross additions). NTPC group = NTPC + coal JVs/subsidiaries (NSPCL, APCPL, NTECL, KBUNL, BRBCL, NPGC, MUNL, PVUNL). FY27 achievement to 31-Oct-2026.")

    # ============ 7. The new coal build ============
    uc = rd('T1/thermal_UC_units_CEA_Oct2026.csv')
    ucu = [x for x in uc if x['cea_status'].startswith('Under construction')]
    dev = collections.defaultdict(float)
    for x in ucu:
        g_ = x['developer_group']
        if x['sector'] == 'State': g_ = 'State gencos'
        dev[g_] += float(x['mw']) / 1000
    devs = sorted(dev.items(), key=lambda kv: kv[1])
    fyl = ['FY27', 'FY28', 'FY29', 'FY30', 'FY31', 'FY32', 'FY33']
    sch = {s: [sum(float(x['mw']) for x in ucu if x['anticipated_fy'] == f and x['sector'] == s) / 1000 for f in fyl] for s in ('Central', 'State', 'Private')}
    tot_uc = sum(float(x['mw']) for x in ucu) / 1000
    pre30 = sum(sum(sch[s][i] for s in sch) for i in range(3)); fy30 = sum(sch[s][3] for s in sch)
    seen = {}
    for x in uc:
        if x['project_latest_cost_cr'] and x['cea_status'].startswith('Under construction'): seen[x['project']] = float(x['project_latest_cost_cr'])
    import statistics
    cpm = sorted(seen[p] / sum(float(y['mw']) for y in uc if y['project'] == p) for p in seen)
    med = statistics.median(cpm); q1, q3 = cpm[len(cpm) // 4], cpm[3 * len(cpm) // 4]
    nclt = sum(float(x['mw']) for x in uc if x['cea_status'].startswith('NCLT')) / 1000
    B.slide('Thermal', 'Capacity',
        f"The New Coal Build – {tot_uc:.1f}GW under construction, led by Adani ({dev['Adani Power']:.1f}GW) and NTPC ({dev['NTPC group']:.1f}GW); only {pre30:.0f}GW is due before FY30 and {fy30:.0f}GW lands in FY30 alone",
        [{'kind': 'hbar', 'title': "Coal Capacity Under Construction by Developer, GW (CEA, Oct'26)", 'cats': [k for k, _ in devs],
          'series': [('Under construction, GW', [v for _, v in devs])], 'fmt': '0.0', 'gap': 40},
         {'kind': 'stacked', 'title': 'Expected Commissioning of Under-construction Coal Capacity, GW', 'cats': fyl,
          'series': [(s, sch[s]) for s in ('Central', 'State', 'Private')], 'colors': ['336699', '0EAFE2', 'FFC000'], 'fmt': '0.0', 'totals': True,
          'label_series': [], 'highlight': {'from': 'FY30', 'to': 'FY30', 'label': f"{fy30:.0f}GW due in FY30"}}],
        [f"Central {sum(sch['Central']):.1f}GW, state {sum(sch['State']):.1f}GW, private {sum(sch['Private']):.1f}GW; another {nclt:.1f}GW of stalled plants revived through insolvency is not counted",
         f"Government target: 105GW of new coal by FY36 – 21GW commissioned since Apr'23, 47.5GW building, 16GW awarded, 22.8GW identified (Jul'26)",
         f"New plants cost a median Rs{med:.0f}cr/MW (middle half Rs{q1:.0f}–{q3:.0f}cr/MW); recent state PPAs are at ~Rs5.8/kWh (Adani's Anuppur, MP)",
         f"Only {pre30:.0f}GW is due in FY27–FY29 while the evening peak grows ~10GW a year; most new coal arrives around FY30 – and history says it will slip"],
        SRC, note="CEA Broad Status of Thermal Power Projects (as on 31-Oct-2026): 51,780MW under construction; excludes 4,845MW NCLT-resolved projects and 2,260MW on hold. Expected year = CEA anticipated trial-run date. Cost = latest project cost / project MW. Plan status: Lok Sabha Q.783 (23-Jul-2026). Anuppur tariff: Adani Power release on the MPPMCL award.")

    # ============ 8. Coal supply and fuel cost ============
    import datetime
    ad_ = {x['fy']: x for x in rd('T2/allindia_coal_production_despatch.csv')}
    im_ = {x['fy']: x for x in rd('T2/india_coal_imports.csv')}
    fy8 = ['FY21', 'FY22', 'FY23', 'FY24', 'FY25', 'FY26']
    dom = [float(ad_[f]['allindia_despatch_to_power_mt']) for f in fy8]
    imp = [float(im_[f]['power_sector_import_mt']) for f in fy8]
    blend = [float(im_[f]['power_blending_dcb_plants_mt']) for f in fy8]
    pr = [x for x in rd('T2/intl_thermal_coal_prices_monthly.csv') if x['wb_australia_newcastle_6000_usd_t']]
    pcats = [datetime.date(int(x['month'][:4]), int(x['month'][5:7]), 1) for x in pr]
    aus = [float(x['wb_australia_newcastle_6000_usd_t']) for x in pr]; sa = [float(x['wb_south_africa_richards_bay_6000_usd_t']) for x in pr]
    pm_ = {x['month']: x for x in pr}
    a25, a26 = float(pm_['2025-11']['wb_australia_newcastle_6000_usd_t']), float(pm_['2026-11']['wb_australia_newcastle_6000_usd_t'])
    s25, s26 = float(pm_['2025-11']['wb_south_africa_richards_bay_6000_usd_t']), float(pm_['2026-11']['wb_south_africa_richards_bay_6000_usd_t'])
    peak_a = max(aus); peak_m = pr[aus.index(peak_a)]['month']
    cil = {x['fy']: x for x in rd('T2/cil_annual_production_offtake.csv')}
    B.slide('Thermal', 'Capacity',
        f"Coal Supply and Cost – domestic coal now meets ~{pct(dom[-1]/(dom[-1]+imp[-1]),0)} of power plants' needs and imports have fallen; but seaborne prices are up {pct(a26/a25-1,0)} YoY (Newcastle ${a26:.0f}/t), raising costs for imported-coal plants",
        [{'kind': 'stacked', 'title': 'Coal Supplied to Power Plants: Domestic Despatch + Imports, mn tonnes', 'cats': fy8,
          'series': [('Domestic despatch to power', dom), ('Imports by power plants', imp)], 'colors': ['336699', '0EAFE2'], 'fmt': '0', 'totals': True,
          'highlight': {'from': 'FY24', 'to': 'FY26', 'label': f"Imports for power down from {imp[3]:.0f}MT (FY24) to {imp[-1]:.0f}MT (FY26)"}},
         {'kind': 'line', 'title': 'Seaborne Thermal Coal Prices, USD/tonne (monthly)', 'cats': pcats,
          'series': [('Australia (Newcastle)', aus), ('South Africa (Richards Bay)', sa)], 'fmt': '0', 'colors': ['336699', 'FFC000'],
          'clean': True, 'show_vaxis': True, 'vmin': 0, 'vmax': 450, 'date_major': 12,
          'highlight': {'from': str(datetime.date(2025, 11, 1)), 'to': str(pcats[-1]), 'label': f"Newcastle ${a25:.0f} (Nov'25) to ${a26:.0f} (Nov'26)"}}],
        [f"Domestic coal despatched to power plants rose from {dom[0]:.0f}MT in FY21 to {max(dom):.0f}MT in FY25, then dipped to {dom[-1]:.0f}MT in mild FY26; Apr–Nov'26 despatch is {float(ad_['FY27']['allindia_despatch_to_power_mt']):.0f}MT",
         f"Power-plant imports fell from {imp[3]:.0f}MT in FY24 to {imp[-1]:.0f}MT in FY26 as the blending mandate eased (blending imports {blend[3]:.0f}MT to {blend[-1]:.0f}MT); the rest feeds plants built for imported coal",
         f"Seaborne prices are far below the {datetime.date(int(peak_m[:4]), int(peak_m[5:]), 1).strftime("%b'%y")} peak (${peak_a:.0f}/t) but rising: Newcastle ${a25:.0f} to ${a26:.0f}/t and Richards Bay ${s25:.0f} to ${s26:.0f}/t in the past year",
         "Imported-coal plants (Mundra, Udupi, Ratnagiri) face higher fuel costs; most pass them through under PPAs"],
        'Source: Ministry of Coal, CEA, World Bank, Avendus Spark Research',
        note="Domestic despatch to power: Ministry of Coal monthly statistics (utilities; FY26 provisional). Imports by power plants: CEA monthly import reports (FY24 onward) and Ministry of Coal Annual Report 2025-26 (FY21-FY23). Prices: World Bank Pink Sheet (6,000kcal), monthly averages.")
