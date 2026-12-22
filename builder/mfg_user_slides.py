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
        f"Solar Manufacturing – module capacity of {mcap[i['FY27E']]:.0f}GW in FY27E is {x27:.1f}x India's module demand of {mdem[i['FY27E']]:.0f}GW; cell capacity catches up with demand by end-FY27E, wafers stay short",
        [{'kind': 'stacked', 'totals': True, 'title': 'India Solar Capacity Additions by Segment, GW (AC)', 'cats': cats,
          'series': [(n, add[n]) for n, _, _ in seg], 'colors': [c for _, _, c in seg], 'fmt': '0;-0;;'},
         {'kind': 'bar', 'title': 'Module, Cell and Ingot-Wafer Capacity (year end) vs Module Demand (DC), GW', 'cats': cats,
          'series': [('Module capacity', mcap), ('Cell capacity', ccap), ('Ingot-wafer capacity', wcap), ('Module demand (DC)', mdem)],
          'fmt': '0;-0;;', 'colors': [NAVY, LB, DG, AMB]}],
        [f"Solar additions rise from {tot[i['FY26']]:.0f}GW in FY26 to {tot[i['FY27E']]:.0f}GW in FY27E and {tot[i['FY30E']]:.0f}GW in FY30E; at a 1.4x DC/AC ratio India needs {mdem[i['FY27E']]:.0f}–{mdem[i['FY30E']]:.0f}GW of modules a year",
         f"Module capacity rose from {mcap[i['FY24']]:.0f}GW (FY24) to {mcap[i['FY26']]:.0f}GW (FY26) and reaches {mcap[i['FY30E']]:.0f}GW by FY30E – about 3x domestic demand; module plants ran at an estimated 35–40% utilisation in Jun'26",
         f"Cell capacity rises from {ccap[i['FY26']]:.0f}GW (FY26) to {ccap[i['FY27E']]:.0f}GW (FY27E) and {ccap[i['FY28E']]:.0f}GW (FY28E), in line with module demand by end-FY27E and well above it from FY28E; new lines take 6–12 months to ramp up",
         f"Ingot-wafer capacity is only {wcap[i['FY26']]:.1f}GW today and reaches {wcap[i['FY30E']]:.0f}GW by FY30E – wafers remain the import dependence"],
        SRC, layout='2stack',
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
    w = [2.4] + [1] * 7 + [1.2]
    B.slide('Manufacturing', 'Renewables',
        f"Cell and Wafer Players – cell capacity grows from {ct[2]:.0f}GW (FY26) to {ct[4]:.0f}GW by FY28E; ingot-wafer capacity is {it[2]:.1f}GW today and {it[6]:.0f}GW by FY30E",
        [{'kind': 'table', 'title': 'Cell Capacity – Top Players, GW (year end)', 'header': head, 'rows': crow, 'widths': w, 'font': 8, 'max_row': 0.05, 'bold_last': True},
         {'kind': 'table', 'title': 'Ingot & Wafer Capacity – Top Players, GW (year end)', 'header': head, 'rows': irow, 'widths': w, 'font': 8, 'max_row': 0.05, 'bold_last': True}],
        ["ALMM List-II (approved domestic cells) reached ~49GW in Nov'26; Avaada (7.1GW) is the largest enlisted maker",
         f"Cell capacity rises to {ct[6]:.0f}GW by FY30E, led by Reliance (20GW), Waaree (15GW), and Vikram and Avaada (12GW each)",
         "Adani (2GW) is the only operating ingot-wafer maker of scale today; Waaree, Reliance, Tata Power, Premier, Emmvee and Vikram are building",
         "Domestic-cell rules apply to open-access and net-metering projects from Jan'27 – supportive for integrated cell makers"],
        SRC, layout='2side',
        note="Solar_Demand_Supply.xlsx Supply sheet (user model) rows 25-43 (cells) and 46-56 (ingot-wafer); updates logged in its Change_Log sheet (ALMM List-II Rev-15, 26-Nov-2026; company filings). "
             "ALMM-II for open access / net metering: MNRE OM 16-Dec-2026.")
