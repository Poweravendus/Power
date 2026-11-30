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


def build_assumptions(ws, vr, hist):
    allc = list(HCOL.values()) + list(TC.values())
    sheet_setup(ws, {'A': 2.7, 'B': 52, **{c: 9.4 for c in allc}})
    label(ws, 2, 'Vertis Infrastructure Trust – Assumptions (toll assets)', bold=True, fill=None)
    label(ws, 3, 'Blue = input. Traffic growth and toll-rate growth by asset flow to Asset Level – Estimate, where toll revenue is calculated '
                 '(revenue = prior year × (1 + traffic growth) × (1 + toll-rate growth), from FY26 actual).', italic=True, fill=None)
    # ---------- global inputs ----------
    r = 5
    label(ws, r, 'Global inputs', bold=True)
    put(ws, f'C{r}', 'Input', bold=True, color=BLACK)
    G = {}
    for k, t, v, fmt, note in [('fy27m', 'Months of FY27 after the valuation date (30-Sep-26)', 6, '0.0', 'Oct-26 to Mar-27'),
                               ('wpi', 'WPI inflation, % p.a.', 0.05, PCT1, 'Valuation report: WPI 3.9%–6.1% p.a. (path not disclosed)'),
                               ('cpi', 'CPI inflation, % p.a.', 0.05, PCT1, 'GRICL toll rates indexed to city CPI'),
                               ('d_tr', 'Sensitivity: traffic growth change, % points (all toll SPVs)', 0.0, PCT1, 'Applied on Asset Level; base = 0'),
                               ('d_rate', 'Sensitivity: toll-rate growth change, % points (all toll SPVs)', 0.0, PCT1, 'Applied on Asset Level; base = 0'),
                               ('ext', 'Include pending traffic-clause extensions – JPEPL, BNHPL (1 = yes, 0 = no)', 1, '0', 'Valuation report includes them'),
                               ('taxr', 'Tax rate on change in toll EBITDA vs valuation report', 0.286, PCT1, 'Valuation report: new-regime effective rate')]:
        r += 1
        label(ws, r, t, note=note)
        put(ws, f'C{r}', v, fmt=fmt)
        G[k] = f'{SH}!$C${r}'
    g_end = r
    # ---------- asset parameters ----------
    r += 2
    a0 = r
    label(ws, r, 'Asset parameters', bold=True, border_b=True)
    heads = ['FY27 toll-rate growth', 'Toll rate FY28+: fixed %', 'Toll rate FY28+: index share', 'Index (WPI / CPI)', 'Last FY of operation',
             'Months in last FY', 'Original last FY (pending ext.)', 'Original months in last FY', 'Last FY – model', 'Months – model',
             'Memo: concession end', 'Memo: VR FY27 traffic', 'Memo: H1 FY27 actual traffic', 'Memo: H1 FY27 actual toll rate']
    from openpyxl.styles import Alignment
    for j, h in enumerate(heads):
        x = put(ws, f'{L(3 + j)}{r}', h, bold=True, border_b=True, color=BLACK, align='center')
        x.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.row_dimensions[r].height = 36
    A_ = (hist or {}).get('annual', {})
    Qh = (hist or {}).get('h1', {})
    hv = lambda key, y, f: ((A_.get(key) or {}).get(y) or {}).get(f)
    P = {}
    r1s = {}
    for code, name, hk, end, orig, fx, sh, idx, t27, tlt, ftxt in TOLL:
        r += 1
        lf, lm, of_, om = LASTFY[code]
        label(ws, r, f'{code} – {ftxt}', note='FY27 toll rate linked to H1 FY27 actual (memo); FY28+ = fixed % + index share × index')
        w = [hv(k, 'FY26', 'revenue_rs_mn') or 1 for k in hk]
        tg1 = [(Qh.get(k) or {}).get('traffic_growth_yoy') for k in hk]
        rg1 = [(Qh.get(k) or {}).get('revenue_growth_yoy') for k in hk]
        r1 = 0.0
        if all(x is not None for x in tg1) and all(x is not None for x in rg1):
            t1 = sum(a * b for a, b in zip(tg1, w)) / sum(w)
            r1 = round((1 + sum(a * b for a, b in zip(rg1, w)) / sum(w)) / (1 + t1) - 1, 4)
            put(ws, f'O{r}', round(t1, 4), fmt=PCT1, color=BLACK)
            put(ws, f'P{r}', r1, fmt=PCT1, color=BLACK)
        r1s[code] = r1
        put(ws, f'C{r}', f'=P{r}', fmt=PCT1)
        put(ws, f'D{r}', fx, fmt=PCT1)
        put(ws, f'E{r}', sh, fmt='0%')
        put(ws, f'F{r}', idx, color=BLUE, align='center')
        put(ws, f'G{r}', lf, fmt='0')
        put(ws, f'H{r}', lm, fmt='0.0')
        if of_:
            put(ws, f'I{r}', of_, fmt='0')
            put(ws, f'J{r}', om, fmt='0.0')
            put(ws, f'K{r}', f'=IF({G["ext"]}=1,G{r},I{r})', fmt='0')
            put(ws, f'L{r}', f'=IF({G["ext"]}=1,H{r},J{r})', fmt='0.0')
        else:
            put(ws, f'K{r}', f'=G{r}', fmt='0')
            put(ws, f'L{r}', f'=H{r}', fmt='0.0')
        put(ws, f'M{r}', end, fmt=DATE, color=BLACK)
        put(ws, f'N{r}', t27, fmt=PCT1, color=BLACK)
        P[code] = r
    a_end = r
    # ---------- year header + inflation ----------
    r += 2
    y0 = r

    def yhdr(rr_, title):
        label(ws, rr_, title, bold=True, border_b=True)
        for y, c in HCOL.items():
            put(ws, f'{c}{rr_}', y + 'A', bold=True, border_b=True, color=BLACK)
        for fy, c in TC.items():
            put(ws, f'{c}{rr_}', f'FY{fy % 100}E', bold=True, border_b=True, color=BLACK)

    yhdr(r, 'Inflation indices, % p.a.')
    label(ws, r + 1, 'Year', italic=True)
    for fy, c in TC.items():
        put(ws, f'{c}{r + 1}', fy, fmt='0', color=BLACK, italic=True)
    YR = r + 1
    label(ws, r + 2, 'WPI', note='Linked: global input')
    label(ws, r + 3, 'CPI', note='Linked: global input')
    for fy, c in TC.items():
        put(ws, f'{c}{r + 2}', f'={G["wpi"]}', fmt=PCT1)
        put(ws, f'{c}{r + 3}', f'={G["cpi"]}', fmt=PCT1)
    IW, IC = r + 2, r + 3
    secs = [(y0, r + 3)]
    # ---------- sections ----------
    n = len(TOLL)
    s1 = r + 5
    s2 = s1 + n + 2
    s3 = s2 + n + 2
    s4 = s3 + n + 2
    yhdr(s1, '1. Traffic – average daily PCU (000)')
    yhdr(s2, '2. Traffic growth, %')
    yhdr(s3, '3. Toll-rate growth, %')
    yhdr(s4, '4. Toll revenue (actual), Rs mn')
    rows = {}
    hcs = list(HCOL.items())
    for i, (code, name, hk, end, orig, fx, sh, idx, t27, tlt, ftxt) in enumerate(TOLL):
        rp, rt, rr_, rv = s1 + 1 + i, s2 + 1 + i, s3 + 1 + i, s4 + 1 + i
        rows[code] = dict(pcu=rp, tg=rt, rg=rr_, rev=rv, par=P[code])
        for rx, note in ((rp, 'Investor presentation Historical Traffic Summary; forecast = prior × (1 + traffic growth)'),
                         (rt, 'History: from PCU; forecast: input (base = implied by valuation report revenue)'),
                         (rr_, 'History: (1 + revenue growth) ÷ (1 + traffic growth) − 1; FY27: asset parameters; FY28+: fixed % + share × index'),
                         (rv, 'Annual reports (asset pages; GRICL at 100%); UTPL FY25 per Trust project-wise table')):
            label(ws, rx, f'{code}' + (' (AM + VH)' if code == 'GRICL' else ' (TN + NI)' if code == 'STPL' else ''), note=note)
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
        # forecast: traffic growth inputs implied by valuation report revenue (base ties to the valuation)
        lf, lm, of_, om = LASTFY[code]
        vrq = {q['fy']: q['revenue'] for q in vr[code]['rows']}
        fye_prev = sum(hv(k, 'FY26', 'revenue_rs_mn') for k in hk)
        for fy, c in TC.items():
            p = TC.get(fy - 1) or FY26C
            v = vrq.get(fy, 0.0)
            shv = 0.5 if fy == FY0 else (1.0 if fy < lf else (lm / 12 if fy == lf else 0.0))
            rv_ = r1s[code] if fy == FY0 else fx + sh * 0.05
            if v > 0 and shv > 0 and fye_prev > 0:
                fye = v / shv
                put(ws, f'{c}{rt}', fye / fye_prev / (1 + rv_) - 1, fmt=PCT1)
                fye_prev = fye
            put(ws, f'{c}{rp}', f'=IF(AND(N({p}{rp})>0,{c}${YR}<=$K${P[code]}),{p}{rp}*(1+N({c}{rt})),"")', fmt=NUM1)
            idxref = f'IF($F${P[code]}="CPI",{c}${IC},{c}${IW})'
            put(ws, f'{c}{rr_}', f'=IF({c}${YR}>$K${P[code]},"",IF({c}${YR}=${TC[FY0]}${YR},$C${P[code]},$D${P[code]}+$E${P[code]}*{idxref}))', fmt=PCT1)
    for a, b in [(s1, s1 + n), (s2, s2 + n), (s3, s3 + n), (s4, s4 + n)]:
        secs.append((a, b))
    # ---------- formatting ----------
    for x in range(5, g_end + 1):
        _fill_row(ws, x, [2], [3], hist_black=False)
    for x in range(a0, a_end + 1):
        _fill_row(ws, x, [2], list(range(3, 3 + len(heads))), hist_black=False)
    _box(ws, a0, range(2, 3 + len(heads)))
    hist_cols = [2] + list(range(3, TC0))
    fc_cols = list(range(TC0, TC0 + len(TC)))
    for a, b in secs:
        for x in range(a, b + 1):
            _fill_row(ws, x, hist_cols, fc_cols, hist_black=False)
        _box(ws, a, range(2, TC0 + len(TC)))
    ws.freeze_panes = 'C5'
    return rows, G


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
