"""Solar manufacturing slides built from the user's model (Solar_Demand_Supply.xlsx, user format).
Values are read from a LibreOffice-recalculated copy (builder/cache/solar_mfg_recalc.xlsx) because the model's
FY27E-FY30E additions are external links to India_Power_Demand_Supply_Model.xlsx.
Call: mfg_demand_capacity(B); mfg_players(B)."""
import openpyxl
RECALC = '/home/user/Power/builder/cache/solar_mfg_recalc.xlsx'
SRC = 'Source: MNRE, ALMM (MNRE), company filings, Avendus Spark Research'
NAVY, LB, AMB, GRY, GRN, DG = '336699', '0EAFE2', 'FFC000', 'A5A5A5', '92D050', '4D4D4D'


def _wb():
    wb = openpyxl.load_workbook(RECALC, data_only=True)
    if wb['Demand']['J10'].value is None: raise RuntimeError('recalculate the solar model first')
    return wb['Demand'], wb['Supply']


def _row(ws, r, c0=4, c1=13): return [ws.cell(r, c).value or 0 for c in range(c0, c1 + 1)]


def mfg_demand_capacity(B):
    D, S = _wb()
    cats = [D.cell(2, c).value for c in range(4, 14)]            # FY21..FY30E
    seg = [('Utility scale', 10, NAVY), ('Rooftop', 11, AMB), ('C&I', 12, LB), ('Off-grid / KUSUM', 13, GRN)]
    add = {n: _row(D, r) for n, r, _ in seg}; tot = _row(D, 14)
    mdem, mcap, ccap = _row(D, 23), _row(D, 25), _row(D, 26); wcap = _row(S, 56)
    i = {c: k for k, c in enumerate(cats)}
    x27 = mcap[i['FY27E']] / mdem[i['FY27E']]
    B.slide('Manufacturing', 'Renewables',
        f"Solar Manufacturing – module capacity ({mcap[i['FY27E']]:.0f}GW in FY27E) is {x27:.1f}x India's demand; cells are still catching up and wafers stay short",
        [{'kind': 'bar', 'title': 'Module, Cell and Ingot-Wafer Capacity (year end) vs Module Demand (DC), GW', 'cats': cats,
          'series': [('Module capacity', mcap), ('Cell capacity', ccap), ('Ingot-wafer capacity', wcap), ('Module demand (DC)', mdem)],
          'fmt': '0;-0;;', 'colors': [NAVY, LB, DG, AMB]}],
        [f"Solar additions rise from {tot[i['FY26']]:.0f}GW in FY26 to {tot[i['FY27E']]:.0f}GW in FY27E and {tot[i['FY30E']]:.0f}GW in FY30E; at a 1.4x DC/AC ratio India needs {mdem[i['FY27E']]:.0f}–{mdem[i['FY30E']]:.0f}GW of modules a year",
         f"Module capacity rose from {mcap[i['FY24']]:.0f}GW (FY24) to {mcap[i['FY26']]:.0f}GW (FY26) and reaches {mcap[i['FY30E']]:.0f}GW by FY30E – about 3x domestic demand; module plants ran at an estimated 35–40% utilisation in Jun'26",
         f"Nameplate cell capacity rises from {ccap[i['FY26']]:.0f}GW (FY26) to {ccap[i['FY27E']]:.0f}GW (FY27E) and {ccap[i['FY28E']]:.0f}GW (FY28E); new lines take 6–12 months to ramp up",
         f"Ingot-wafer capacity is only {wcap[i['FY26']]:.1f}GW today and reaches {wcap[i['FY30E']]:.0f}GW by FY30E – wafers remain the import dependence"],
        SRC, layout='1',
        note="Solar_Demand_Supply.xlsx (user model): Demand rows 10-14 (FY27E-FY30E linked to India_Power_Demand_Supply_Model.xlsx 'Under Construction Power Plants' rows 224-229), "
             "row 23 module demand, rows 25-26 module and cell capacity; Supply row 56 ingot-wafer. Module utilisation: Saatvik Green Energy Nov-2026 filing p.3 (industry estimate).")


def _top(S, r0, r1, n=8):
    yrs = [S.cell(2, c).value for c in range(7, 14)]             # FY24..FY30E
    rows = [(S.cell(r, 2).value, [S.cell(r, c).value or 0 for c in range(7, 14)]) for r in range(r0, r1 + 1)]
    rows = [x for x in rows if x[0] and x[0].strip().lower() != 'others']
    tot = [sum(v[k] for _, v in rows) + 0 for k in range(7)]
    oth_row = next(([S.cell(r, c).value or 0 for c in range(7, 14)] for r in range(r0, r1 + 1) if str(S.cell(r, 2).value).strip().lower() == 'others'), [0] * 7)
    tot = [t + o for t, o in zip(tot, oth_row)]
    rows.sort(key=lambda x: -x[1][-1]); top = rows[:n]
    rest = [t - sum(v[k] for _, v in top) for k, t in enumerate(tot)]
    f = lambda v: '-' if abs(v) < 0.05 else (f'{v:.1f}' if v < 10 and abs(v - round(v)) >= 0.05 else f'{v:.0f}')
    out = [[nm.replace(' Ltd', '').replace(' Pvt', '').replace('Vikram solar', 'Vikram Solar').strip()] + [f(x) for x in v] + [f"{v[-1]/tot[-1]*100:.0f}%"] for nm, v in top]
    if any(abs(x) >= 0.05 for x in rest): out.append(['Others'] + [f(x) for x in rest] + [f"{rest[-1]/tot[-1]*100:.0f}%"])
    out.append(['Total India'] + [f(x) for x in tot] + ['100%'])
    return yrs, out, tot


def mfg_players(B):
    _, S = _wb()
    yrs, crow, ct = _top(S, 25, 42); _, irow, it = _top(S, 46, 55, n=10)
    head = ['GW'] + yrs + ['FY30E share']
    w = [2.6] + [1] * 7 + [1.1]
    B.slide('Manufacturing', 'Renewables',
        f"Cell and Wafer Players – cell capacity grows from {ct[2]:.0f}GW (FY26) to {ct[4]:.0f}GW by FY28E; ingot-wafer capacity is {it[2]:.1f}GW today and {it[6]:.0f}GW by FY30E",
        [{'kind': 'table', 'title': 'Cell Capacity – Top Players, GW (year end)', 'header': head, 'rows': crow, 'widths': w, 'font': 8, 'max_row': 0.05, 'bold_last': True},
         {'kind': 'table', 'title': 'Ingot & Wafer Capacity – Top Players, GW (year end)', 'header': head, 'rows': irow, 'widths': w, 'font': 8, 'max_row': 0.05, 'bold_last': True}],
        ["ALMM List-II (approved domestic cells) reached ~49GW in Nov'26; Avaada (7.1GW) is the largest enlisted maker",
         f"Cell capacity rises to {ct[6]:.0f}GW by FY30E, led by Reliance (20GW), Waaree (15GW), and Vikram and Avaada (12GW each)",
         "Adani (2GW) is the only operating ingot-wafer maker of scale today; Waaree, Reliance, Tata Power, Premier, Emmvee and Vikram are building",
         "Domestic-cell rules apply to open-access and net-metering projects from Jan'27 – supportive for integrated cell makers"],
        SRC, layout='2stack',
        note="Solar_Demand_Supply.xlsx Supply sheet (user model) rows 25-43 (cells) and 46-56 (ingot-wafer); updates logged in its Change_Log sheet (ALMM List-II Rev-15, 26-Nov-2026; company filings). "
             "ALMM-II for open access / net metering: MNRE OM 16-Dec-2026.")



def _dcr_head(d, dem):
    """Headline for the DCR cell slide, written from the sheet's net deficit/(surplus) row."""
    if d['FY26'] < 0 and d['FY27E'] < 0 and d['FY28E'] > 0 and d['FY30E'] < 0:
        return (f"Domestic Cell Demand–Supply – cells are in surplus in FY26–FY27E; demand jumps to {dem['FY28E']:.0f}GW in FY28E, leaving a small ~{d['FY28E']:.0f}GW "
                f"shortfall, then a ~{abs(d['FY29E']):.0f}–{abs(d['FY30E']):.0f}GW surplus in FY29E–FY30E")
    pk = max(x for x in d.values() if x is not None)
    return (f"Domestic Cell Demand–Supply – demand jumps to {dem['FY28E']:.0f}GW in FY28E; the shortfall peaks at ~{pk:.0f}GW and "
            + (f"turns into a ~{abs(d['FY30E']):.0f}GW surplus by FY30E" if d['FY30E'] < 0 else f"closes to ~{d['FY30E']:.0f}GW by FY30E"))


def _dcr_comments(d, dem, sup):
    """Two plain cause-and-effect comments for the DCR cell slide, from the sheet's demand (a), supply (b) and net rows."""
    def bal(y):
        return f"~{abs(d[y]):.0f}GW {'short' if d[y] > 0 else 'surplus'}"
    c1 = (f"Supply exceeds demand in FY27E: {sup['FY27E']:.0f}GW vs {dem['FY27E']:.0f}GW ({bal('FY27E')}); "
          f"in FY28E, when C&I and utility projects join, demand rises to {dem['FY28E']:.0f}GW against supply of {sup['FY28E']:.0f}GW ({bal('FY28E')})")
    c2 = (f"As Reliance, Waaree, Vikram and Avaada ramp up, supply rises to {sup['FY30E']:.0f}GW by FY30E against demand of {dem['FY30E']:.0f}GW "
          f"({bal('FY29E')} in FY29E, {bal('FY30E')} in FY30E)")
    return [c1, c2]

def mfg_dcr_p33(B, wide=False):
    """Dec-25 report page-33 format: DCR demand-supply table + top cell and ingot-wafer players."""
    wb = openpyxl.load_workbook(RECALC, data_only=True); X = wb['DCR Demand Supply']
    v = lambda r, c: X.cell(r, c).value
    f1 = lambda x: '-' if x is None or abs(x) < 0.05 else (f'{x:.0f}' if abs(x) >= 10 else f'{x:.1f}')
    cols = range(3, 9)                                     # FY25..FY30E
    rows, bold, fill = [], [], {}
    def add(label, r, fmt=f1, b=False, fl=None):
        rows.append([label] + [fmt(v(r, c)) if v(r, c) is not None else '' for c in cols])
        if b: bold.append(len(rows) - 1)
        if fl: fill[len(rows) - 1] = fl
    rows.append(['DCR demand – AC'] + [''] * 6); fill[0] = 'ADC1D6'; bold.append(0)
    add('  Rooftop & PM-KUSUM', 9); add('  C&I', 10); add('  Utility scale', 11); add('Total', 12, b=True)
    add('Conversion factor (DC/AC)', 14, fmt=lambda x: f'{x:.1f}x')
    add('Total India demand – DC (a)', 20, b=True, fl='ADC1D6')
    rows.append(['Supply – end of year'] + [''] * 6); fill[len(rows) - 1] = 'ADC1D6'; bold.append(len(rows) - 1)
    add('  Cell capacity (year end)', 24); add('  Avg capacity available', 25); add('  Utilisation', 26, fmt=lambda x: f'{x*100:.0f}%')
    add('Total India supply (b)', 27, b=True)
    add('Net deficit / (surplus) (a – b)', 29, b=True, fl='FFC000')
    d = {y: v(29, c) for y, c in zip(['FY25', 'FY26', 'FY27E', 'FY28E', 'FY29E', 'FY30E'], cols)}
    dem = {y: v(20, c) for y, c in zip(['FY25', 'FY26', 'FY27E', 'FY28E', 'FY29E', 'FY30E'], cols)}
    sup = {y: v(27, c) for y, c in zip(['FY25', 'FY26', 'FY27E', 'FY28E', 'FY29E', 'FY30E'], cols)}
    # players table (right)
    def block(r0, title):
        out = [[title, 'FY25', 'FY26', 'FY27E', 'FY28E', 'FY29E', 'FY30E', 'Share']]
        r = r0 + 1
        while X.cell(r, 2).value:
            nm = str(X.cell(r, 2).value).replace(' Ltd', '').replace(' Enterprises', '').replace(' International', '').replace('Vikram solar', 'Vikram Solar').replace('Renew Power', 'ReNew').strip()
            out.append([nm] + [f1(X.cell(r, c).value) for c in range(4, 10)] + [f"{(X.cell(r, 10).value or 0)*100:.0f}%"]); r += 1
        return out
    cell_b = block(38, 'Cell makers'); r_w = 38 + len(cell_b) + 1
    wafer_b = block(r_w, 'Wafer makers')
    prow = cell_b[1:] ; wrow = wafer_b[1:]
    right = prow + [wafer_b[0]] + wrow
    hdr2 = cell_b[0]
    fills2 = {len(prow) - 1: '336699', len(prow): '336699', len(right) - 1: '336699'}
    if wide:
        B.slide('Manufacturing', 'Renewables',
            _dcr_head(d, dem),
            [{'kind': 'table', 'title': 'Domestic Content Requirement (DCR) Cell Demand–Supply, GW', 'header': ['GW', 'FY25', 'FY26', 'FY27E', 'FY28E', 'FY29E', 'FY30E'], 'rows': rows,
              'widths': [3.2, 1, 1, 1, 1, 1, 1], 'font': 9, 'max_row': 0.042, 'bold_rows': tuple(bold), 'fill_rows': fill}],
            ["Domestic cells (ALMM List-II) are required today for rooftop and PM-KUSUM, and for C&I and utility projects commissioning from FY28E (bids after Jun'26)",
             *_dcr_comments(d, dem, sup),
             "Reliance leads both cells and ingot-wafers by FY30E (20GW each)"],
            SRC, layout='1',
            note="Solar_Demand_Supply.xlsx sheet 'DCR Demand Supply': demand (a) row 20; supply (b) row 27 = average of opening and closing total cell capacity (rows 23-25, TOPCon and PERC) x 70% utilisation (row 26); net row 29. Assumption: ALMM List-II effective for C&I and utility from FY28E.")
        return
    B.slide('Manufacturing', 'Renewables',
        _dcr_head(d, dem),
        [{'kind': 'table', 'title': 'Domestic Content Requirement (DCR) Cell Demand–Supply, GW', 'header': ['GW', 'FY25', 'FY26', 'FY27E', 'FY28E', 'FY29E', 'FY30E'], 'rows': rows,
          'widths': [2.6, 0.8, 0.8, 0.8, 0.8, 0.8, 0.8], 'font': 9, 'max_row': 0.045, 'bold_rows': tuple(bold), 'fill_rows': fill},
         {'kind': 'table', 'title': 'Top Cell and Ingot-Wafer Makers, GW (year end; share = FY30E)', 'header': hdr2, 'rows': right,
          'widths': [1.75] + [0.66] * 6 + [0.62], 'font': 8, 'max_row': 0.045, 'bold_rows': (len(prow) - 1, len(prow), len(right) - 1), 'fill_rows': fills2}],
        ["Domestic cells (ALMM List-II) are required today for rooftop and PM-KUSUM, and for C&I and utility projects commissioning from FY28E (bids after Jun'26)",
         *_dcr_comments(d, dem, sup),
         "Reliance leads both cells and ingot-wafers by FY30E (20GW each)"],
        SRC, layout='2side',
        note="Solar_Demand_Supply.xlsx sheet 'DCR Demand Supply' (linked to its Demand and Supply sheets): demand (a) row 20; supply (b) row 27 = average of opening and closing total cell capacity (rows 23-25, TOPCon and PERC) x 70% utilisation (row 26); net row 29. "
             "Rooftop includes residential and C&I rooftop; PM-KUSUM in off-grid. Assumption: ALMM List-II effective for C&I and utility from FY28E.")


def mfg_module_tables(B):
    """Module demand-supply table + top module makers (Dec-25 page-33 style tables)."""
    D, S = _wb()
    cats = [D.cell(2, c).value for c in range(4, 14)]
    keep = cats[1:]                                                   # FY22..FY30E
    ix = [cats.index(y) for y in keep]
    f = lambda x: '-' if x is None or abs(x) < 0.05 else (f'{x:.0f}' if abs(x) >= 10 else f'{x:.1f}')
    R = lambda r: [_row(D, r)[k] for k in ix]
    rows, bold, fill = [], [], {}
    def add(lab, vals, b=False, fl=None, fmt=f):
        rows.append([lab] + [fmt(v) for v in vals]); k = len(rows) - 1
        if b: bold.append(k)
        if fl: fill[k] = fl
    rows.append(['Solar additions – AC'] + [''] * len(keep)); bold.append(0); fill[0] = 'ADC1D6'
    for lab, r in (('  Utility scale', 10), ('  Rooftop', 11), ('  C&I', 12), ('  Off-grid / KUSUM', 13)): add(lab, R(r))
    add('Total', R(14), b=True)
    add('DC/AC conversion factor', R(16), fmt=lambda x: f'{x:.1f}x')
    add('Module demand – DC (a)', R(23), b=True, fl='ADC1D6')
    add('Module capacity, year end (b)', R(25), b=True)
    md, mc = R(23), R(25)
    add('Capacity / demand (b / a)', [c / d if d else None for c, d in zip(mc, md)], fmt=lambda x: f'{x:.1f}x' if x else '-')
    add('Surplus capacity (b – a)', [c - d for c, d in zip(mc, md)], b=True, fl='FFC000')
    yrs, mrow, mt = _top(S, 3, 21, n=8)
    i = {c: k for k, c in enumerate(keep)}
    B.slide('Manufacturing', 'Renewables',
        f"Module Demand–Supply – module capacity of {mc[i['FY27E']]:.0f}GW in FY27E is {mc[i['FY27E']]/md[i['FY27E']]:.1f}x India's need of {md[i['FY27E']]:.0f}GW; the surplus stays above {min(c - d for c, d in zip(mc[i['FY27E']:], md[i['FY27E']:])):.0f}GW to FY30E",
        [{'kind': 'table', 'title': 'Solar Module Demand–Supply, GW', 'header': ['GW'] + keep, 'rows': rows,
          'widths': [2.6] + [0.85] * len(keep), 'font': 8, 'max_row': 0.03, 'bold_rows': tuple(bold), 'fill_rows': fill},
         {'kind': 'table', 'title': 'Module Capacity – Top Players, GW (year end)', 'header': ['GW'] + yrs + ['FY30E share'], 'rows': mrow,
          'widths': [2.6] + [1] * 7 + [1.1], 'font': 8, 'max_row': 0.03, 'bold_last': True}],
        [f"Solar additions go from {R(14)[i['FY26']]:.0f}GW (FY26) to {R(14)[i['FY27E']]:.0f}GW (FY27E) and {R(14)[i['FY30E']]:.0f}GW (FY30E); at 1.4x DC/AC, module demand is {min(md[i['FY27E']:]):.0f}–{max(md[i['FY27E']:]):.0f}GW a year",
         f"Module capacity rose from {mc[i['FY24']]:.0f}GW (FY24) to {mc[i['FY26']]:.0f}GW (FY26) and reaches {mc[i['FY30E']]:.0f}GW by FY30E – {mc[i['FY30E']]/md[i['FY30E']]:.1f}x that year's domestic demand",
         "Module plants ran at an estimated 35–40% utilisation in Jun'26; the surplus keeps module prices under pressure",
         f"The top eight makers hold ~{100 - float(mrow[-2][-1].rstrip('%')):.0f}% of FY30E capacity; Waaree is the largest at 24GW"],
        SRC, layout='2stack',
        note="Solar_Demand_Supply.xlsx (user model): Demand rows 10-16, 23, 25 (FY27E-FY30E additions linked to India_Power_Demand_Supply_Model.xlsx 'Under Construction Power Plants' rows 224-229); Supply rows 3-22 (module players). "
             "Module utilisation: Saatvik Green Energy Nov-2026 filing p.3 (industry estimate).")
