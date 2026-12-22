"""Solar manufacturing demand-supply slides (section 'Manufacturing').
Numbers come from /home/user/Power/Solar_Mfg_Demand_Supply_Model.xlsx (recalculated values).
Call: mfg_dcr(B); mfg_players(B); mfg_capacity(B)."""
import openpyxl

MODEL = '/home/user/Power/Solar_Mfg_Demand_Supply_Model.xlsx'
SRC = 'Source: MNRE, NISE, company filings, Avendus Spark Research'
NAVY, LB, AMB, GRY, GRN, ORG, DG = '336699', '0EAFE2', 'FFC000', 'A5A5A5', '92D050', 'ED7D31', '4D4D4D'
YRS = ['FY25', 'FY26', 'FY27E', 'FY28E', 'FY29E', 'FY30E']


def _load():
    wb = openpyxl.load_workbook(MODEL, data_only=True)
    x = wb['DCR_Demand_Supply']; sp = wb['Supply_PlayerWise']
    if x['C27'].value is None:
        raise RuntimeError('Model has no cached values - recalculate with LibreOffice first')
    X = {}
    for r in range(3, 46):
        k = x.cell(r, 1).value
        if k and k.strip() not in X: X[k.strip()] = [x.cell(r, c).value for c in range(2, 8)]
    act = {x.cell(r, 1).value: (x.cell(r, 2).value, x.cell(r, 3).value) for r in range(49, 56)}
    blocks, cur = {}, None
    hdr = [sp.cell(3, c).value for c in range(2, 15)]          # FY18..FY30E
    for r in range(3, sp.max_row + 1):
        a = sp.cell(r, 1).value
        if a and sp.cell(r, 2).value == 'FY18':
            cur = a.split(' –')[0].strip()
            if cur in blocks: cur = cur + ' (2)'
            blocks[cur] = {}; continue
        if cur and a:
            blocks[cur][a.strip()] = [sp.cell(r, c).value for c in range(2, 15)]
    return X, act, blocks, hdr


def _f(v, d=0):
    if v is None or abs(v) < 0.05: return '-'
    if d == 0 and abs(v) < 10 and abs(v - round(v)) >= 0.05: d = 1
    return f'{v:,.{d}f}' if v >= 0 else f'({abs(v):,.{d}f})'


def mfg_dcr(B):
    X, act, _, _ = _load()
    g = lambda k: X[k]
    a, c, d = g('Total DCR demand – DC (a)'), g('Effective N-type cell supply (c)'), g('Net deficit (a – c); negative = surplus')
    rows = [['DCR demand – AC'] + [''] * 6,
            ['  Rooftop & PM KUSUM'] + [_f(v) for v in g('Rooftop & PM KUSUM')],
            ['  C&I'] + [_f(v) for v in g('C&I')],
            ['  Utility scale'] + [_f(v) for v in g('Utility scale')],
            ['Total DCR demand – AC'] + [_f(v) for v in g('Total')],
            ['Conversion factor (AC to DC)'] + [f'{v:.1f}' for v in g('Conversion factor (DC/AC)')],
            ['Total DCR demand – DC (a)'] + [_f(v) for v in a],
            ['Cell capacity, year end'] + [''] * 6,
            ['  TOPCon / HJT'] + [_f(v) for v in g('N-type (TOPCon / HJT)')],
            ['  PERC & others'] + [_f(v) for v in g('PERC & others')],
            ['Total cell capacity (b)'] + [_f(v) for v in g('Total cell capacity (b)')],
            ['Effective supply'] + [''] * 6,
            ['  Opening capacity'] + [_f(v) for v in g('Opening capacity')],
            ['  Closing capacity'] + [_f(v) for v in g('Closing capacity')],
            ['  Average capacity'] + [_f(v) for v in g('Average capacity available')],
            ['  Utilisation'] + [f'{v*100:.0f}%' for v in g('Utilisation')],
            ['Effective TOPCon / HJT supply (c)'] + [_f(v) for v in c],
            ['Net deficit (a – c)'] + [_f(v) for v in d]]
    sec = {0: 'ADC1D6', 7: 'ADC1D6', 11: 'ADC1D6'}
    dfy = dict(zip(YRS, d)); cfy = dict(zip(YRS, c)); afy = dict(zip(YRS, a))
    cs, ms = act['DCR cells sold (NISE)'], act['DCR modules sold (NISE)']
    B.slide('Manufacturing', 'Renewables',
        f"DCR Cells – domestic-cell demand rises to {afy['FY28E']:.0f}GW DC by FY28E against {cfy['FY28E']:.0f}GW of effective TOPCon/HJT supply; the gap closes to ~{dfy['FY30E']:.0f}GW by FY30E",
        [{'kind': 'table', 'title': 'DCR Demand–Supply, GW', 'header': ['GW'] + YRS, 'rows': rows, 'font': 7.5, 'max_row': 0.04,
          'widths': [3.2, 1, 1, 1, 1, 1, 1], 'bold_rows': (4, 6, 10, 16, 17), 'fill_rows': sec, 'bold_last': True},
         {'kind': 'bar', 'title': 'DCR Demand (DC) vs Effective TOPCon/HJT Cell Supply, GW', 'cats': YRS,
          'series': [('DCR demand – DC', a), ('Effective TOPCon/HJT supply', c)],
          'fmt': '0', 'colors': [NAVY, AMB],
          'highlight': {'from': 'FY27E', 'to': 'FY28E', 'label': f"~{(dfy['FY27E']+dfy['FY28E'])/2:.0f}GW a year short"}}],
        [f"DCR demand (DC) rises from {afy['FY26']:.0f}GW in FY26 to {afy['FY27E']:.0f}GW in FY27E and {afy['FY28E']:.0f}GW in FY28E: C&I and open-access projects need domestic cells from Jan-27, utility projects bid after Aug-25 from FY28E",
         f"Effective TOPCon/HJT cell supply grows from {cfy['FY26']:.0f}GW (FY26) to {cfy['FY28E']:.0f}GW (FY28E) and {cfy['FY30E']:.0f}GW (FY30E) as Adani, Waaree, Reliance, Avaada, Vikram and Premier add lines",
         f"The shortfall is ~{dfy['FY27E']:.0f}GW in FY27E and ~{dfy['FY28E']:.0f}GW in FY28E, and narrows to {dfy['FY29E']:.0f}GW in FY29E; DCR modules sold at Rs24.6–26.5/Wp vs Rs14.2/Wp for non-DCR (Jun-26)",
         f"NISE data: DCR cell sales {cs[0]:.1f}GW in FY26 and {cs[1]:.1f}GW in 7MFY27; DCR module sales {ms[0]:.1f}GW and {ms[1]:.1f}GW"],
        SRC, layout='2side',
        note="Model: Solar_Mfg_Demand_Supply_Model.xlsx, DCR_Demand_Supply sheet. DCR demand = solar additions (FY24-26 MNRE; FY27E-30E RE Model rows 38-42) x DCR share by segment (Assumptions sheet) x 1.4 DC/AC. "
             "Effective supply = average of opening and closing TOPCon/HJT capacity x 70% utilisation (user Dec-25 page 33 method). DCR premium: Saatvik Green Energy Nov-2026 filing p.3. "
             "ALMM List-II rules: MNRE OM 16-Dec-2026 (net-metering/open access after 31-12-2026); bid cut-off 31-Aug-2025 per MNRE OM reported by Saur Energy 5-Aug-2026. NISE cell sales exclude captive cells of integrated makers.")


def _top(block, keys, hdr, n_share='FY30E'):
    ix = {h: i for i, h in enumerate(hdr)}
    cols = ['FY24', 'FY25', 'FY26', 'FY27E', 'FY28E', 'FY29E', 'FY30E']
    tot = [sum((v[ix[c]] or 0) for k, v in block.items() if k != 'Total') for c in cols]
    rows, used = [], 0
    for lab, names in keys:
        vals = [sum((block[nm][ix[c]] or 0) for nm in names) for c in cols]
        used = [u + v for u, v in zip(used or [0] * 7, vals)]
        rows.append([lab] + [_f(v) for v in vals] + [f"{vals[-1]/tot[-1]*100:.0f}%"])
    oth = [t - u for t, u in zip(tot, used)]
    if any(abs(v) > 0.05 for v in oth):
        rows.append(['Others'] + [_f(v) for v in oth] + [f"{oth[-1]/tot[-1]*100:.0f}%"])
    rows.append(['Total India'] + [_f(v) for v in tot] + ['100%'])
    return rows, tot


def mfg_players(B):
    _, _, BL, hdr = _load()
    cell = BL['Cell']; ing = BL['Ingot & Wafer']
    ck = [('Reliance', ['Reliance']), ('Waaree Energies', ['Waaree Energies']), ('Vikram Solar', ['Vikram Solar']), ('Avaada Electro', ['Avaada']),
          ('Premier Energies', ['Premier Energies Ltd']), ('Adani (Mundra)', ['Adani Enterprises Ltd']), ('Jupiter', ['Jupiter International Ltd']),
          ('Emmvee', ['Emmvee Solar']), ('Grew', ['Grew Solar']), ('ReNew', ['Renew Power']), ('Saatvik', ['Saatvik Green Energy']), ('Tata Power', ['Tata Power Solar Systems Ltd'])]
    ik = [('Waaree Energies', ['Waaree Energies']), ('Indosolar', ['Indosolar']), ('Reliance', ['Reliance']), ('Agastya', ['Agastya']), ('Vikram Solar', ['Vikram solar']),
          ('Adani (Mundra)', ['Adani Enterprises Ltd']), ('Tata Power', ['Tata Power']), ('Premier Energies', ['Premier']), ('Emmvee', ['Emmvee']), ('ReNew', ['Renew'])]
    crow, ct = _top(cell, ck, hdr); irow, it = _top(ing, ik, hdr)
    head = ['GW', 'FY24', 'FY25', 'FY26', 'FY27E', 'FY28E', 'FY29E', 'FY30E', 'FY30E share']
    w = [2.6, 1, 1, 1, 1, 1, 1, 1, 1.3]
    B.slide('Manufacturing', 'Renewables',
        f"Cell and Wafer Players – cell capacity grows from {ct[2]:.0f}GW (FY26) to {ct[4]:.0f}GW by FY28E; ingot-wafer capacity is only {it[2]:.1f}GW today and reaches {it[6]:.0f}GW by FY30E",
        [{'kind': 'table', 'title': 'Cell Capacity – Top Players, GW (year end)', 'header': head, 'rows': crow, 'widths': w, 'font': 8, 'max_row': 0.05, 'bold_last': True},
         {'kind': 'table', 'title': 'Ingot & Wafer Capacity – Top Players, GW (year end)', 'header': head, 'rows': irow, 'widths': w, 'font': 8, 'max_row': 0.05, 'bold_last': True}],
        [f"ALMM List-II (domestic cells) reached 49GW enlisted in Nov-26 from 13GW in the first list (Jul-25); Avaada (7.1GW), Waaree (5.3GW) and Tata Power (4.8GW) are the largest",
         f"Cell capacity rises to {ct[6]:.0f}GW by FY30E; Reliance (20GW), Waaree (15.4GW), Vikram (12GW) and Avaada (12GW) together hold ~{sum(float(r[7]) for r in crow[:4])/ct[6]*100:.0f}%",
         f"Adani's 2GW plant and a Reliance pilot line are the only ingot-wafer capacity today; Waaree (10GW Nagpur, FY28), Tata Power (10GW), Vikram (9GW, FY29) and Emmvee (9GW, FY29–30) are building",
         f"ALMM List-III extends the domestic rule to wafers from Jun-28; wafer capacity covers {it[2]/ct[2]*100:.0f}% of cell capacity in FY26 and {it[6]/ct[6]*100:.0f}% by FY30E"],
        SRC, layout='2side',
        note="Supply_PlayerWise sheet of Solar_Mfg_Demand_Supply_Model.xlsx (base: user's Solar_Equipment_Mfg.xlsx 'India' sheet; Premier Energies numbers are the user's model, unchanged). "
             "ALMM-II: MNRE List-II Rev-15 PDF (26-Nov-2026), unit-wise latest enlisted capacity; total 49,007MW per Energetica/Mercom. ALMM List-III date per Saatvik AR FY26 p.33. "
             "Ingot-wafer: Waaree Q2FY27 PPT p.19; Tata Power Apr-2026 filing; Vikram Oct-2026 filing; Emmvee Oct-2026 filing. Indosolar 0.5GW (FY24-25) and 5GW (FY27E+) are user numbers not supported by Waaree filings – flagged for review; FY26 set to 0.")


def mfg_capacity(B):
    X, _, BL, hdr = _load()
    g = lambda k: X[k]
    mcap, mdem = g('Module capacity, year end'), g('Module demand – DC (all solar additions x 1.4)')
    ccap, iw, dcr = g('Cell capacity, year end'), g('Ingot & wafer capacity, year end'), g('Total DCR demand – DC (a)')
    mx = dict(zip(YRS, g('Capacity / demand, x'))); m = dict(zip(YRS, mcap)); md = dict(zip(YRS, mdem))
    B.slide('Manufacturing', 'Renewables',
        f"Capacity vs Demand – module capacity of {m['FY27E']:.0f}GW in FY27E is {mx['FY27E']:.1f}x domestic demand of {md['FY27E']:.0f}GW DC; cells and wafers remain the constraint",
        [{'kind': 'bar', 'title': 'Module Capacity (year end) vs Domestic Module Demand (DC), GW', 'cats': YRS,
          'series': [('Module capacity, year end', mcap), ('Module demand – DC', mdem)], 'fmt': '0', 'colors': [NAVY, AMB]},
         {'kind': 'bar', 'title': 'Cell and Ingot-Wafer Capacity (year end) vs DCR Demand (DC), GW', 'cats': YRS,
          'series': [('Cell capacity', ccap), ('Ingot-wafer capacity', iw), ('DCR demand – DC', dcr)], 'fmt': '0', 'colors': [LB, DG, AMB],
          'highlight': {'from': 'FY28E', 'to': 'FY30E', 'label': 'Wafer plants come up'}}],
        [f"ALMM List-I module capacity rose from 173GW (Mar-26) to 234GW (Nov-26); year-end capacity reaches {m['FY28E']:.0f}GW by FY28E against {md['FY28E']:.0f}GW of domestic demand",
         "Module plants ran at an estimated 35–40% utilisation in Jun-26; stand-alone module makers without cells are the most exposed",
         f"Cell capacity of {ccap[1]:.0f}GW (FY26) rises to {ccap[3]:.0f}GW by FY28E – above DCR demand on paper, but older PERC lines and ramp-up keep effective supply short until FY29E",
         f"Ingot-wafer capacity of {iw[1]:.1f}GW in FY26 reaches {iw[5]:.0f}GW by FY30E, still below cell capacity of {ccap[5]:.0f}GW"],
        SRC, layout='2stack',
        note="DCR_Demand_Supply sheet rows 34-45 of Solar_Mfg_Demand_Supply_Model.xlsx. Module demand = all solar additions x 1.4 (exports excluded). "
             "ALMM-I totals: Energetica India 3-Mar-2026 (173,144MW) and 30-Nov-2026 (234,218MW). Module utilisation estimate: Saatvik Green Energy Nov-2026 filing p.3 (industry estimate).")
