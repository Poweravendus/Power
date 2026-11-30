"""Assumptions sheet: toll traffic and toll-rate assumptions by asset (history FY19A–FY26A, forecast FY27E–FY44E).
Sections: global inputs · asset parameters · inflation · 1 Traffic (avg daily PCU) · 2 Traffic growth · 3 Toll-rate growth ·
4 Toll revenue (actual). These feed the Asset Level – Estimate sheet, where toll revenue is calculated."""
import datetime as dt
from vstyle import *
from fmt import _fill_row, _box, _check_style
from traffic import TOLL, LASTFY

FY0, FYN = 2027, 2044
SH = 'Assumptions'
HY = ['FY19', 'FY20', 'FY21', 'FY22', 'FY23', 'FY24', 'FY25', 'FY26']
HCOL = {y: L(3 + i) for i, y in enumerate(HY)}                       # C..J
TC0 = 3 + len(HY)                                                      # K = FY27
TC = {fy: L(TC0 + fy - FY0) for fy in range(FY0, FYN + 1)}           # K..AB
FY26C = HCOL['FY26']


def build_assumptions(ws, vr, hist, al_rev=None):
    """al_rev: {code: {fy: 'Asset Level cell ref'}} for the section-4 forecast links (filled after Asset Level is built)."""
    allc = list(HCOL.values()) + list(TC.values())
    sheet_setup(ws, {'A': 2.7, 'B': 46, **{c: 9.4 for c in allc}})
    label(ws, 2, 'Vertis Infrastructure Trust – Assumptions (toll assets)', bold=True, fill=None)
    label(ws, 3, 'Blue = input. Sections 2, 3 and 5 drive toll revenue on Asset Level – Estimate: '
                 'revenue = prior full-year revenue × (1 + traffic growth) × (1 + toll-rate growth) × months of operation ÷ 12.', italic=True, fill=None)
    r = 5
    label(ws, r, 'Global inputs', bold=True)
    put(ws, f'C{r}', 'Input', bold=True, color=BLACK)
    G = {}
    for k, t, v, fmt, note in [('wpi', 'WPI inflation, % p.a.', 0.05, PCT1, 'Valuation report: WPI 3.9%–6.1% p.a. (path not disclosed)'),
                               ('cpi', 'CPI inflation, % p.a.', 0.05, PCT1, 'GRICL toll rates indexed to city CPI'),
                               ('d_tr', 'Sensitivity: traffic growth change, % points (all toll SPVs)', 0.0, PCT1, 'Applied on Asset Level; base = 0'),
                               ('d_rate', 'Sensitivity: toll-rate growth change, % points (all toll SPVs)', 0.0, PCT1, 'Applied on Asset Level; base = 0'),
                               ('taxr', 'Tax rate on change in toll EBITDA vs valuation report', 0.286, PCT1, 'Valuation report: new-regime effective rate')]:
        r += 1
        label(ws, r, t, note=note)
        put(ws, f'C{r}', v, fmt=fmt)
        G[k] = f'{SH}!$C${r}'
    g_end = r
    A_ = (hist or {}).get('annual', {})
    Qh = (hist or {}).get('h1', {})
    hv = lambda key, y, f: ((A_.get(key) or {}).get(y) or {}).get(f)

    def yhdr(rr_, title):
        label(ws, rr_, title, bold=True, border_b=True)
        for y, c in HCOL.items():
            put(ws, f'{c}{rr_}', y + 'A', bold=True, border_b=True, color=BLACK)
        for fy, c in TC.items():
            put(ws, f'{c}{rr_}', f'FY{fy % 100}E', bold=True, border_b=True, color=BLACK)

    r += 2
    y0 = r
    yhdr(r, 'Inflation indices, % p.a.')
    label(ws, r + 1, 'WPI', note='Linked: global input')
    label(ws, r + 2, 'CPI', note='Linked: global input')
    for fy, c in TC.items():
        put(ws, f'{c}{r + 1}', f'={G["wpi"]}', fmt=PCT1)
        put(ws, f'{c}{r + 2}', f'={G["cpi"]}', fmt=PCT1)
    IW, IC = r + 1, r + 2
    secs = [(y0, r + 2)]
    n = len(TOLL)
    s1 = r + 4
    s2, s3, s4, s5 = (s1 + k * (n + 2) for k in (1, 2, 3, 4))
    yhdr(s1, '1. Traffic – average daily PCU (000)')
    yhdr(s2, '2. Traffic growth, %')
    yhdr(s3, '3. Toll-rate growth, %')
    put(ws, f'C{s3}', 'Fixed %', bold=True, border_b=True, color=BLACK)
    put(ws, f'D{s3}', 'Index share', bold=True, border_b=True, color=BLACK)
    yhdr(s4, '4. Toll revenue, Rs mn (FY27E–: Asset Level – Estimate)')
    yhdr(s5, '5. Months of operation in the year')
    rows = {}
    hcs = list(HCOL.items())
    for i, (code, name, hk, end, orig, fx, sh, idx, t27, tlt, ftxt) in enumerate(TOLL):
        rp, rt, rr_, rv, rm = (s + 1 + i for s in (s1, s2, s3, s4, s5))
        rows[code] = dict(pcu=rp, tg=rt, rg=rr_, rev=rv, mon=rm)
        nm = code + (' (AM + VH)' if code == 'GRICL' else ' (TN + NI)' if code == 'STPL' else '')
        label(ws, rp, nm, note='Investor presentation Historical Traffic Summary; forecast = prior × (1 + traffic growth)')
        label(ws, rt, nm, note=f'Forecast: input, pre-filled = implied by valuation report revenue. Memo: valuation report FY27 traffic {t27:.1%} (investor presentation)')
        label(ws, rr_, f'{nm} – {ftxt}', note=f'C = fixed %, D = share of {idx} (concession formula). History (FY23A–): (1 + revenue growth) ÷ (1 + traffic growth) − 1. FY27: H1 FY27 actual (input); FY28+: = C + D × {idx}')
        label(ws, rv, nm, note='Annual reports (asset pages; GRICL at 100%); UTPL FY25 per Trust table. Forecast: linked from Asset Level')
        label(ws, rm, nm, note=f'Concession end {end:%d-%b-%Y}' + (f' incl. pending traffic-clause extension (original {orig:%d-%b-%Y}); set months to 0 after the original end to exclude it' if orig else ''))
        for j, (y, c) in enumerate(hcs):
            pcus = [hv(k, y, 'pcu') for k in hk]
            revs = [hv(k, y, 'revenue_rs_mn') for k in hk]
            if all(p is not None for p in pcus):
                put(ws, f'{c}{rp}', round(sum(pcus) / 1000, 2), fmt=NUM1, color=BLACK)
            if all(v is not None for v in revs):
                put(ws, f'{c}{rv}', round(sum(revs), 2), fmt=NUM, color=BLACK)
            if j > 0:
                pc = hcs[j - 1][1]
                put(ws, f'{c}{rt}', f'=IF(AND(N({c}{rp})>0,N({pc}{rp})>0),{c}{rp}/{pc}{rp}-1,"")', fmt=PCT1)
                put(ws, f'{c}{rr_}', f'=IF(AND(N({c}{rv})>0,N({pc}{rv})>0,N({c}{rt})<>0),({c}{rv}/{pc}{rv})/(1+{c}{rt})-1,"")', fmt=PCT1)
        put(ws, f'C{rr_}', fx, fmt=PCT1)
        put(ws, f'D{rr_}', sh, fmt='0%')
        # H1 FY27 actual toll-rate growth (FY27 input)
        w = [hv(k, 'FY26', 'revenue_rs_mn') or 1 for k in hk]
        tg1 = [(Qh.get(k) or {}).get('traffic_growth_yoy') for k in hk]
        rg1 = [(Qh.get(k) or {}).get('revenue_growth_yoy') for k in hk]
        r1 = 0.0
        if all(x is not None for x in tg1) and all(x is not None for x in rg1):
            t1 = sum(a * b for a, b in zip(tg1, w)) / sum(w)
            r1 = round((1 + sum(a * b for a, b in zip(rg1, w)) / sum(w)) / (1 + t1) - 1, 4)
        lf, lm, of_, om = LASTFY[code]
        vrq = {q['fy']: q['revenue'] for q in vr[code]['rows']}
        fye_prev = sum(hv(k, 'FY26', 'revenue_rs_mn') for k in hk)
        for fy, c in TC.items():
            p = TC.get(fy - 1) or FY26C
            mon = 6.0 if fy == FY0 else (12.0 if fy < lf else (lm if fy == lf else 0.0))
            put(ws, f'{c}{rm}', mon, fmt='0.0')
            # toll rate
            if fy == FY0:
                put(ws, f'{c}{rr_}', r1, fmt=PCT1)
                rv_ = r1
            elif mon > 0:
                put(ws, f'{c}{rr_}', f'=$C{rr_}+$D{rr_}*{c}${IC if idx == "CPI" else IW}', fmt=PCT1)
                rv_ = fx + sh * 0.05
            # traffic growth input implied by valuation report revenue
            v = vrq.get(fy, 0.0)
            if v > 0 and mon > 0 and fye_prev > 0:
                fye = v / (mon / 12)
                put(ws, f'{c}{rt}', fye / fye_prev / (1 + rv_) - 1, fmt=PCT1)
                fye_prev = fye
            if fye_prev and hv(hk[0], 'FY26', 'pcu') is not None:
                put(ws, f'{c}{rp}', f'={p}{rp}*(1+{c}{rt})', fmt=NUM1)
    for a, b in [(s1, s1 + n), (s2, s2 + n), (s3, s3 + n), (s4, s4 + n), (s5, s5 + n)]:
        secs.append((a, b))
    for x in range(5, g_end + 1):
        _fill_row(ws, x, [2], [3], hist_black=False)
    hist_cols = [2] + list(range(3, TC0))
    fc_cols = list(range(TC0, TC0 + len(TC)))
    for a, b in secs:
        for x in range(a, b + 1):
            _fill_row(ws, x, hist_cols, fc_cols, hist_black=False)
        _box(ws, a, range(2, TC0 + len(TC)))
    ws.freeze_panes = 'C5'
    return rows, G


def link_revenue(ws, rows, al_cells):
    """Section 4 forecast = toll revenue calculated on Asset Level – Estimate."""
    for code, d in al_cells.items():
        for fy, ref in d.items():
            put(ws, f'{TC[fy]}{rows[code]["rev"]}', f"='Asset Level - Estimate'!{ref}", fmt=NUM)


def build_sensitivity(ws, grid, G):
    sheet_setup(ws, {'A': 2.7, 'B': 50, 'C': 14, 'D': 12, 'E': 12, 'F': 12})
    label(ws, 2, 'Vertis Infrastructure Trust – Sensitivity (toll traffic and toll rate)', bold=True, fill=None)
    label(ws, 3, 'Full model recalculated for each case (static values; re-run the builder / sens_grid script to refresh). '
                 'Live sensitivity inputs are on the Assumptions sheet (global inputs).', italic=True, fill=None)
    label(ws, 5, 'Live inputs (linked)', bold=True)
    label(ws, 6, 'Traffic growth change, % points')
    put(ws, 'C6', f'={G["d_tr"]}', fmt=PCT1)
    label(ws, 7, 'Toll-rate growth change, % points')
    put(ws, 'C7', f'={G["d_rate"]}', fmt=PCT1)
    blocks = [(5, 7)]
    if grid:
        trs, wps = grid['_axes']['tr'], grid['_axes']['rate']
        rr_ = 9
        for key, t, fmt in [('ev', 'EV of SPVs at 30-Sep-26 (attributable), Rs mn', NUM), ('dpu28', 'FY28E DPU, Rs', NUM2),
                            ('nav27', 'FY27E NAV per unit, Rs', NUM2), ('irr', 'IRR – hold to maturity', PCT1), ('irr_exit', 'IRR – exit at NAV FY31', PCT1)]:
            label(ws, rr_, t, bold=True, border_b=True)
            put(ws, f'C{rr_}', 'Toll rate Δ →', bold=True, color=BLACK, border_b=True)
            for j, dw in enumerate(wps):
                put(ws, f'{L(4 + j)}{rr_}', dw, fmt='+0.0%;-0.0%;0.0%', bold=True, color=BLACK, border_b=True)
            for k_, dtr in enumerate(trs):
                r2 = rr_ + 1 + k_
                label(ws, r2, f'  Traffic growth Δ {dtr:+.1%}' + ('  (base)' if dtr == 0 else ''))
                for j, dw in enumerate(wps):
                    v = grid.get(f'{dtr:+.3f}|{dw:+.3f}', {}).get(key)
                    if v is not None:
                        put(ws, f'{L(4 + j)}{r2}', v, fmt=fmt, color=BLACK, bold=(dtr == 0 and dw == 0))
            blocks.append((rr_, rr_ + len(trs)))
            rr_ += len(trs) + 2
    for a, b in blocks:
        for x in range(a, b + 1):
            _fill_row(ws, x, [2, 3], [4, 5, 6], hist_black=False)
    ws.freeze_panes = 'C5'
