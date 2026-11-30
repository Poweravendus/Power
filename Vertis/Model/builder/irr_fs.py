"""IRR and FinSumm sheets for the Vertis model (layout as the New Energy Infra Trust model)."""
import datetime as dt
from vstyle import *
from consol import R, FC, HC, H1, FY0, FYN

CS = 'Consolidated'


def build_irr(ws, exit_fy=2031):
    sheet_setup(ws, {'A': 2.7, 'B': 44, 'C': 10, **{L(k): 9.9 for k in range(4, 80)}})
    AS = R['as_hdr']
    label(ws, 2, 'Vertis Infrastructure Trust – HTM Returns', bold=True)
    label(ws, 3, 'Rs mn unless stated', italic=True)
    label(ws, 4, 'No. of units, mn', note='Linked: FY27E units (post Offer)')
    put(ws, 'C4', f'={CS}!{FC[FY0]}{R["units"]}', fmt=NUM1)
    label(ws, 5, 'Entry price, Rs./ unit', note='Linked: issue price assumption (DRHP [●]; placeholder = reported FV NAV at 30-Sep-26)')
    put(ws, 'C5', f'={CS}!$C${AS + 9}', fmt=NUM2)
    label(ws, 6, 'Entry value, Rs. mn')
    put(ws, 'C6', '=C4*C5', fmt=NUM)
    # AUM & NAV table
    label(ws, 8, 'Assets Under Management & Net Asset Value', bold=True, border_b=True)
    for j, (fy, c) in enumerate(FC.items()):
        col = L(3 + j)
        put(ws, f'{col}8', f'={CS}!{c}$3', bold=True, border_b=True)
        put(ws, f'{col}9', f'={CS}!{c}{R["aum"]}', fmt=NUM)
        put(ws, f'{col}10', f'={CS}!{c}{R["nav"]}', fmt=NUM)
        put(ws, f'{col}11', f'={CS}!{c}{R["navpu"]}', fmt=NUM2)
    label(ws, 9, 'AUM, Rs. mn')
    label(ws, 10, 'NAV, Rs. mn')
    label(ws, 11, 'NAV, Rs./ unit')

    # quarters: entry at valuation date, then quarter ends Sep-26 .. Mar-44
    qd, d = [], dt.date(2026, 12, 31)
    while d <= dt.date(FYN, 3, 31):
        qd.append(d)
        m = d.month + 3
        y = d.year + (m - 1) // 12
        m = (m - 1) % 12 + 1
        d = dt.date(y, m, [31, 29 if y % 4 == 0 else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1])
    ncol = len(qd)
    lastq = L(4 + ncol - 1)
    fyl = lambda d: f'FY{(d.year + 1 if d.month >= 4 else d.year) % 100}E'

    def block(top, title, exit_col=None, per_unit=False):
        label(ws, top, title, bold=True, border_b=True)
        label(ws, top + 1, 'Financial year')
        label(ws, top + 2, 'Date', note='Entry at valuation date 30-Sep-26; quarter-end dates thereafter (as IndiGrid)')
        label(ws, top + 3, 'Entry Price, Rs. mn' if not per_unit else 'Entry Price, Rs./ unit')
        label(ws, top + 4, 'Distribution, Rs. mn' if not per_unit else 'Distribution, Rs./ unit', note='Annual distribution ÷ 4; FY27E = Q2–Q4 FY27 paid after 30-Sep-26 ÷ 2')
        label(ws, top + 5, 'Exit NAV' + (', Rs./ unit' if per_unit else ', Rs. mn'))
        label(ws, top + 6, 'Total Cash', bold=True)
        label(ws, top + 7, 'IRR', bold=True)
        put(ws, f'C{top + 2}', f'={CS}!$C${AS + 1}', fmt=DATE)
        put(ws, f'C{top + 3}', '=-C5' if per_unit else '=-C6', fmt=NUM2 if per_unit else NUM)
        put(ws, f'C{top + 4}', 0, fmt=NUM, color=BLACK)
        put(ws, f'C{top + 5}', 0, fmt=NUM, color=BLACK)
        put(ws, f'C{top + 6}', f'=C{top + 3}+C{top + 4}+C{top + 5}', fmt=NUM2 if per_unit else NUM, bold=True)
        for k, d in enumerate(qd):
            col = L(4 + k)
            put(ws, f'{col}{top + 1}', fyl(d), color=BLACK)
            put(ws, f'{col}{top + 2}', d, fmt=DATE, color=BLACK)
            put(ws, f'{col}{top + 3}', 0, fmt=NUM, color=BLACK)
            dist = f'HLOOKUP({col}{top + 1},{CS}!$F$3:${list(FC.values())[-1]}${R["di_post"]},{R["di_post"] - 2},0)/IF({col}{top + 1}="FY27E",2,4)'
            if per_unit:
                dist = f'{dist}/HLOOKUP({col}{top + 1},{CS}!$F$3:${list(FC.values())[-1]}${R["units"]},{R["units"] - 2},0)'
            in_hold = exit_col is None or k <= exit_col
            put(ws, f'{col}{top + 4}', f'={dist}' if in_hold else 0, fmt=NUM2 if per_unit else NUM)
            if exit_col is not None and k == exit_col:
                ex = f'HLOOKUP({col}{top + 1},{CS}!$F$3:${list(FC.values())[-1]}${R["navpu"] if per_unit else R["nav"]},{(R["navpu"] if per_unit else R["nav"]) - 2},0)'
                put(ws, f'{col}{top + 5}', f'={ex}', fmt=NUM2 if per_unit else NUM)
            else:
                put(ws, f'{col}{top + 5}', 0, fmt=NUM, color=BLACK)
            put(ws, f'{col}{top + 6}', f'={col}{top + 3}+{col}{top + 4}+{col}{top + 5}', fmt=NUM2 if per_unit else NUM, bold=True)
        put(ws, f'C{top + 7}', f'=XIRR(C{top + 6}:{lastq}{top + 6},C{top + 2}:{lastq}{top + 2})', fmt=PCT1, bold=True, fill=KEY_FILL)

    block(13, 'IRR based on Distributions – hold to maturity (no exit value)')
    block(23, 'IRR based on Distributions, on a per unit basis – hold to maturity', per_unit=True)
    ex = [k for k, d in enumerate(qd) if d == dt.date(exit_fy, 3, 31)][0]
    block(33, f'IRR based on Distributions – exit at NAV at end of FY{exit_fy % 100}', exit_col=ex)
    block(43, f'IRR based on Distributions, per unit – exit at NAV at end of FY{exit_fy % 100}', exit_col=ex, per_unit=True)
    ws.freeze_panes = 'C1'


def build_finsumm(ws):
    sheet_setup(ws, {'A': 2.9, 'B': 40, 'C': 10.9, 'D': 10.9, 'E': 10.9, **{L(k): 10 for k in range(6, 25)}})
    cols = list(HC.values()) + [H1] + list(FC.values())
    label(ws, 1, 'Abridged Financial Statements – Consolidated (Rs. mn)', bold=True)
    label(ws, 2, 'Rs. mn', bold=True, border_b=True)
    for c in cols:
        put(ws, f'{c}2', f'={CS}!{c}$3', bold=True, border_b=True)
    lines = [(4, 'Profit & Loss', None, None), (5, 'Revenue', 'rev', NUM), (6, 'EBITDA', 'ebitda', NUM), (7, 'Depreciation', 'da', NUM),
             (8, 'EBIT', 'ebit', NUM), (9, 'Other Income', 'oi', NUM), (10, 'Interest expense', 'fin', NUM), (11, 'PBT', 'pbt', NUM),
             (12, 'Tax', 'ttax', NUM), (13, 'Reported PAT', 'pat', NUM), (14, 'PAT attributable to unitholders', 'pat_u', NUM),
             (15, 'No. of units, mn', 'units', NUM1), (16, 'Distribution, Rs. mn', 'dist', NUM), (17, 'DPU, Rs./ unit', 'dpu', NUM2),
             (19, 'Balance Sheet', None, None), (20, 'Net Worth (incl. NCI)', 'teq', NUM), (21, 'Total debt', 'debt', NUM),
             (22, 'Cash and bank balances', 'cash', NUM), (23, 'Net debt', 'netdebt', NUM), (24, 'Intangible assets (toll rights)', 'intang', NUM),
             (25, 'HAM / annuity financial assets', 'hamfa', NUM), (27, 'Cash Flow', None, None), (28, 'Cash flows from operations', 'cfo', NUM),
             (29, 'Capex', 'cf_capex', NUM), (30, 'Cash flows from financing', 'cff', NUM), (31, 'NDCF', 'ndcf', NUM),
             (33, 'Key ratios', None, None)]
    for r, t, k, fmt in lines:
        label(ws, r, t, bold=k is None)
        if k is None:
            continue
        for c in cols:
            put(ws, f'{c}{r}', f'={CS}!{c}{R[k]}', fmt=fmt)
    ratios = [(34, 'EBITDA margin', lambda c: f'=IFERROR({c}6/{c}5,0)', PCT1), (35, 'Revenue growth', None, PCT1),
              (36, 'Net debt / EBITDA (x)', lambda c: f'=IFERROR({c}23/{c}6,0)', NUM1), (37, 'Interest cover (x)', lambda c: f'=IFERROR({c}6/{c}10,0)', NUM1),
              (38, 'Net debt / AUM', lambda c: f'={CS}!{c}{R["ndaum"]}', PCT1), (39, 'NAV, Rs./ unit', lambda c: f'={CS}!{c}{R["navpu"]}', NUM2),
              (40, 'Distribution yield on issue price', lambda c: f'=IFERROR({c}17/{CS}!$C${R["as_hdr"] + 9},0)', PCT1),
              (41, 'Price to NAV (x)', lambda c: f'=IFERROR({CS}!$C${R["as_hdr"] + 9}/{c}39,0)', NUM2),
              (42, 'Distribution / NDCF', lambda c: f'=IFERROR({c}16/{c}31,0)', PCT1)]
    for r, t, fn, fmt in ratios:
        label(ws, r, t)
        for j, c in enumerate(cols):
            if c == H1 and r in (35, 36, 40):
                continue
            if fn is None:
                if j == 0:
                    continue
                p = 'E' if c == FC[FY0] else cols[j - 1]
                put(ws, f'{c}{r}', f'=IFERROR({c}5/{p}5-1,0)', fmt=fmt)
            elif r in (38, 39, 40, 41) and c in HC.values() and r != 40:
                continue
            else:
                put(ws, f'{c}{r}', fn(c), fmt=fmt)
    ws.freeze_panes = 'C3'
