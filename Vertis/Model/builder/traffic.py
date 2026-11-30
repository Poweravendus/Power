"""Traffic sheet (simple build): per toll SPV two assumption lines – traffic growth and toll-rate growth.
Toll revenue (full year) = prior year × (1 + traffic growth) × (1 + toll-rate growth), from FY26 actual;
model revenue = full-year revenue × share of the year in operation (FY27: after the valuation date; last year: to
concession end). Every assumption sits in the assumptions table / input cells at the top – no constants in formulas."""
import datetime as dt
from vstyle import *
from fmt import _fill_row, _box, _check_style

FY0, FYN = 2027, 2044
HY = ['FY19', 'FY20', 'FY21', 'FY22', 'FY23', 'FY24', 'FY25', 'FY26']
HCOL = {y: L(3 + i) for i, y in enumerate(HY)}                      # C = FY19 ... K = H1FY27
TC0 = 3 + len(HY)                                                     # L = FY27
TC = {fy: L(TC0 + fy - FY0) for fy in range(FY0, FYN + 1)}          # L = FY27 ... AC = FY44
SH = 'Traffic'
# code, name, history keys, revised end, original end (pending extension), fixed %, index share, index, FY27 traffic (VR, presentation),
# long-term traffic (FY28+; default = valuation report revenue CAGR FY28–FY35 ÷ toll-rate formula at WPI/CPI 5%), formula text
TOLL = [('NTEPL', 'North Telangana Expressway', ['NTEPL'], dt.date(2042, 1, 22), None, 0.03, 0.40, 'WPI', 0.036, 0.025, '3% + 40% WPI'),
        ('GEPL', 'Godhra Expressways', ['GEPL'], dt.date(2043, 9, 8), None, 0.03, 0.40, 'WPI', 0.062, 0.059, '3% + 40% WPI'),
        ('DBCPL', 'Dewas Bhopal Corridor', ['DBCPL'], dt.date(2033, 12, 2), None, 0.07, 0.00, 'WPI', 0.030, 0.051, '7% fixed'),
        ('GRICL', 'Gujarat Road & Infrastructure (AM + VH)', ['GRICL_AM', 'GRICL_VH'], dt.date(2038, 3, 31), None, 0.00, 1.00, 'CPI', 0.034, 0.045, '100% city CPI'),
        ('STPL', 'Swarna Tollway (TN + NI)', ['STPL_TN', 'STPL_NI'], dt.date(2031, 9, 26), None, 0.00, 1.00, 'WPI', 0.049, 0.042, '100% WPI'),
        ('UTPL', 'Udupi Tollway', ['UTPL'], dt.date(2036, 1, 14), None, 0.03, 0.40, 'WPI', 0.046, 0.052, '3% + 40% WPI'),
        ('JPEPL', 'Jodhpur Pali Expressway', ['JPEPL'], dt.date(2043, 11, 13), dt.date(2038, 9, 15), 0.03, 0.40, 'WPI', -0.013, 0.034, '3% + 40% WPI'),
        ('BNHPL', 'Bareilly Nainital Highways', ['BNHPL'], dt.date(2043, 3, 14), dt.date(2038, 3, 14), 0.03, 0.40, 'WPI', 0.044, 0.046, '3% + 40% WPI')]
# last FY of operation and months of operation in it (rounded to half months): revised end, original end (pending extension)
LASTFY = {'NTEPL': (2042, 9.5, None, None), 'GEPL': (2044, 5.5, None, None), 'DBCPL': (2034, 8.0, None, None), 'GRICL': (2038, 12.0, None, None),
          'STPL': (2032, 6.0, None, None), 'UTPL': (2036, 9.5, None, None), 'JPEPL': (2044, 7.5, 2039, 5.5), 'BNHPL': (2043, 11.5, 2038, 11.5)}
OFF = dict(hdr=0, pcu=1, tg_in=2, tg=3, rate=4, rev_fy=5, share=6, rev=7, vr=8, diff=9, mult=10)
BLK = 12


def build_traffic(ws, vr, hist, grid=None, val_link='=Consolidated!$C$1'):
    sheet_setup(ws, {'A': 2.7, 'B': 52, **{c: 9.4 for c in list(HCOL.values()) + list(TC.values())}})
    label(ws, 2, 'Vertis Infrastructure Trust – Toll traffic and toll rate build', bold=True, fill=None)
    label(ws, 3, 'Toll revenue = prior-year revenue × (1 + traffic growth) × (1 + toll-rate growth), from FY26 actual. '
                 'All assumptions are in the input cells / assumptions table below (blue); everything else is linked.', italic=True, fill=None)
    # ---------- global inputs ----------
    r = 5
    label(ws, r, 'Global inputs', bold=True)
    put(ws, f'C{r}', 'Input', bold=True, color=BLACK)
    G = {}
    for k, t, v, fmt, note in [('fy27m', 'Months of FY27 after the valuation date (30-Sep-26)', 6, '0.0', 'Oct-26 to Mar-27'),
                               ('wpi', 'WPI inflation, % p.a.', 0.05, PCT1, 'Valuation report: WPI 3.9%–6.1% p.a. (path not disclosed)'),
                               ('cpi', 'CPI inflation, % p.a.', 0.05, PCT1, 'GRICL toll rates indexed to city CPI'),
                               ('d_tr', 'Sensitivity: traffic growth change, % points (all toll SPVs)', 0.0, PCT1, 'Base = 0'),
                               ('d_rate', 'Sensitivity: toll-rate growth change, % points (all toll SPVs)', 0.0, PCT1, 'Base = 0'),
                               ('ext', 'Include pending traffic-clause extensions – JPEPL, BNHPL (1 = yes, 0 = no)', 1, '0', 'Valuation report includes them'),
                               ('taxr', 'Tax rate on change in toll EBITDA vs valuation report', 0.286, PCT1, 'Valuation report: new-regime effective rate')]:
        r += 1
        label(ws, r, t, note=note)
        put(ws, f'C{r}', v, fmt=fmt)
        G[k] = f'{SH}!$C${r}'
    g_end = r
    # ---------- assumptions table ----------
    r += 2
    a0 = r
    label(ws, r, 'Assumptions by toll SPV', bold=True, border_b=True)
    heads = ['Memo: FY27 traffic (base)', 'Memo: avg traffic FY28+ (base)', 'FY27 toll-rate growth', 'Toll rate FY28+: fixed %', 'Toll rate FY28+: index share',
             'Index (WPI / CPI)', 'Last FY of operation', 'Months in last FY', 'Original last FY (pending ext.)', 'Original months in last FY',
             'Last FY – model', 'Months – model', 'Memo: concession end', 'Memo: VR FY27 traffic', 'Memo: H1 FY27 actual traffic', 'Memo: H1 FY27 actual toll rate']
    for j, h in enumerate(heads):
        put(ws, f'{L(3 + j)}{r}', h, bold=True, border_b=True, color=BLACK, align='center')
    A = {}
    for code, name, hk, end, orig, fx, sh, idx, t27, tlt, ftxt in TOLL:
        r += 1
        label(ws, r, f'{code} – {ftxt}', note='Traffic: year-by-year inputs in each asset block (base = implied by valuation report revenue); FY27 toll rate linked to H1 FY27 actual')
        put(ws, f'F{r}', fx, fmt=PCT1)
        put(ws, f'G{r}', sh, fmt='0%')
        put(ws, f'H{r}', idx, color=BLUE, align='center')
        lf, lm, of_, om = LASTFY[code]
        put(ws, f'I{r}', lf, fmt='0')
        put(ws, f'J{r}', lm, fmt='0.0')
        if of_:
            put(ws, f'K{r}', of_, fmt='0')
            put(ws, f'L{r}', om, fmt='0.0')
            put(ws, f'M{r}', f'=IF({G["ext"]}=1,I{r},K{r})', fmt='0')
            put(ws, f'N{r}', f'=IF({G["ext"]}=1,J{r},L{r})', fmt='0.0')
        else:
            put(ws, f'M{r}', f'=I{r}', fmt='0')
            put(ws, f'N{r}', f'=J{r}', fmt='0.0')
        put(ws, f'O{r}', end, fmt=DATE, color=BLACK)
        put(ws, f'P{r}', t27, fmt=PCT1)
        A[code] = r
    a_end = r
    # ---------- year header / dates ----------
    r += 2
    d0 = r
    label(ws, r, 'Financial year', bold=True, border_b=True)
    for y, c in HCOL.items():
        put(ws, f'{c}{r}', y + ('A' if y != 'H1FY27' else ''), bold=True, border_b=True, color=BLACK)
    for fy, c in TC.items():
        put(ws, f'{c}{r}', fy, fmt='"FY"00"E"' if False else '0', bold=True, border_b=True, color=BLACK)
    label(ws, r + 1, 'Index inflation – WPI')
    label(ws, r + 2, 'Index inflation – CPI')
    for fy, c in TC.items():
        put(ws, f'{c}{r + 1}', f'={G["wpi"]}', fmt=PCT1)
        put(ws, f'{c}{r + 2}', f'={G["cpi"]}', fmt=PCT1)
    IW, IC = r + 1, r + 2
    d_end = r + 2
    # ---------- per SPV ----------
    rows, blocks = {}, []
    b0 = d_end + 2
    for i, (code, name, hk, end, orig, fx, sh, idx, t27, tlt, ftxt) in enumerate(TOLL):
        rr = lambda k: b0 + i * BLK + OFF[k]
        ar = A[code]
        label(ws, rr('hdr'), f'{code} – {name}', bold=True, border_b=True)
        for y, c in HCOL.items():
            put(ws, f'{c}{rr("hdr")}', y + ('A' if y != 'H1FY27' else ''), bold=True, border_b=True, color=BLACK)
        for fy, c in TC.items():
            put(ws, f'{c}{rr("hdr")}', f'FY{fy % 100}E', bold=True, border_b=True, color=BLACK)
        lab = [('pcu', 'Traffic – avg daily PCU (000)', 'History: investor presentation Historical Traffic Summary; forecast: prior × (1 + traffic growth)'),
               ('tg_in', 'Traffic growth – base assumption (input)', 'Pre-filled = implied by valuation report revenue, so base ties to the valuation; overwrite with own view'),
               ('tg', 'Traffic growth, %', 'History: actual; forecast: base assumption + sensitivity'),
               ('rate', 'Toll-rate growth, %', 'History: (1 + revenue growth) ÷ (1 + traffic growth) − 1; forecast: fixed % + index share × index + sensitivity'),
               ('rev_fy', 'Toll revenue – full year, Rs mn', 'History: annual reports (GRICL 100%); forecast: prior × (1 + traffic) × (1 + toll rate)'),
               ('share', 'Share of year in operation', 'FY27: months after valuation date ÷ 12; last FY: months in last FY ÷ 12 (assumptions table)'),
               ('rev', 'Toll revenue – model, Rs mn (→ Asset Level)', 'Full-year revenue × share of year'),
               ('vr', 'Memo: toll revenue – valuation report, Rs mn', 'Valuation report 30-Sep-26 Appendix 2.x'),
               ('diff', 'Memo: model vs valuation report, %', None),
               ('mult', 'Cost multiplier vs valuation report (extension switch)', 'Share with switch ÷ share to revised end; scales O&M, MMR, capex, WC, tax')]
        if not orig:
            lab = lab[:-1]
        for k, t, note in lab:
            label(ws, rr(k), t, note=note, bold=k in ('tg', 'rate', 'rev'), italic=k in ('vr', 'diff', 'mult'))
        A_ = (hist or {}).get('annual', {})
        Qh = (hist or {}).get('h1', {})
        hv = lambda key, y, f: ((A_.get(key) or {}).get(y) or {}).get(f)
        hcs = list(HCOL.items())
        for j, (y, c) in enumerate(hcs):
            pc = hcs[j - 1][1] if j > 0 else None
            if y != 'H1FY27':
                pcus = [hv(k, y, 'pcu') for k in hk]
                revs = [hv(k, y, 'revenue_rs_mn') for k in hk]
                if all(p is not None for p in pcus):
                    put(ws, f'{c}{rr("pcu")}', round(sum(pcus) / 1000, 2), fmt=NUM1, color=BLACK)
                if all(v is not None for v in revs):
                    put(ws, f'{c}{rr("rev_fy")}', round(sum(revs), 2), fmt=NUM, color=BLACK)
                if pc:
                    put(ws, f'{c}{rr("tg")}', f'=IF(AND(N({c}{rr("pcu")})>0,N({pc}{rr("pcu")})>0),{c}{rr("pcu")}/{pc}{rr("pcu")}-1,"")', fmt=PCT1)
                    put(ws, f'{c}{rr("rate")}', (f'=IF(AND(N({c}{rr("rev_fy")})>0,N({pc}{rr("rev_fy")})>0,N({c}{rr("tg")})<>0),'
                                                 f'({c}{rr("rev_fy")}/{pc}{rr("rev_fy")})/(1+{c}{rr("tg")})-1,"")'), fmt=PCT1)
            else:
                w = [hv(k, 'FY26', 'revenue_rs_mn') or 1 for k in hk]
                tg = [(Qh.get(k) or {}).get('traffic_growth_yoy') for k in hk]
                rg = [(Qh.get(k) or {}).get('revenue_growth_yoy') for k in hk]
                if all(x is not None for x in tg):
                    put(ws, f'{c}{rr("tg")}', round(sum(a * b for a, b in zip(tg, w)) / sum(w), 4), fmt=PCT1, color=BLACK)
                    if all(x is not None for x in rg):
                        put(ws, f'{c}{rr("rate")}', round((1 + sum(a * b for a, b in zip(rg, w)) / sum(w)) / (1 + sum(a * b for a, b in zip(tg, w)) / sum(w)) - 1, 4),
                            fmt=PCT1, color=BLACK)
        prev_hist = HCOL['FY26']
        w = [hv(k, 'FY26', 'revenue_rs_mn') or 1 for k in hk]
        tg1 = [(Qh.get(k) or {}).get('traffic_growth_yoy') for k in hk]
        rg1 = [(Qh.get(k) or {}).get('revenue_growth_yoy') for k in hk]
        if all(x is not None for x in tg1) and all(x is not None for x in rg1):
            t1 = sum(a * b for a, b in zip(tg1, w)) / sum(w)
            r1 = (1 + sum(a * b for a, b in zip(rg1, w)) / sum(w)) / (1 + t1) - 1
            put(ws, f'Q{ar}', round(t1, 4), fmt=PCT1, color=BLACK)
            put(ws, f'R{ar}', round(r1, 4), fmt=PCT1, color=BLACK)
        put(ws, f'E{ar}', f'=R{ar}', fmt=PCT1)
        r1v = round(r1, 4) if (all(x is not None for x in tg1) and all(x is not None for x in rg1)) else 0.0
        lf, lm, of_, om = LASTFY[code]
        vrq = vr[code]
        # base traffic inputs implied so that model revenue = valuation report revenue every year
        fye_prev = sum(hv(k, 'FY26', 'revenue_rs_mn') for k in hk)
        for fy, c in TC.items():
            v = vrq.get(fy, (0.0, 0.0))[0]
            shv = 0.5 if fy == FY0 else (1.0 if fy < lf else (lm / 12 if fy == lf else 0.0))
            rv = r1v if fy == FY0 else fx + sh * 0.05
            if v > 0 and shv > 0 and fye_prev > 0:
                fye = v / shv
                put(ws, f'{c}{rr("tg_in")}', fye / fye_prev / (1 + rv) - 1, fmt=PCT1)
                fye_prev = fye
        put(ws, f'C{ar}', f'={TC[FY0]}{rr("tg_in")}', fmt=PCT1)
        put(ws, f'D{ar}', f'=AVERAGE({TC[FY0 + 1]}{rr("tg_in")}:{TC[FYN]}{rr("tg_in")})', fmt=PCT1)
        for fy, c in TC.items():
            p = TC.get(fy - 1) or prev_hist
            idxref = f'IF($H${ar}="CPI",{c}${IC},{c}${IW})'
            first = f'{c}${d0}=${TC[FY0]}${d0}'
            put(ws, f'{c}{rr("tg")}', f'=N({c}{rr("tg_in")})+{G["d_tr"]}', fmt=PCT1, bold=True)
            put(ws, f'{c}{rr("rate")}', f'=IF({first},$E${ar},$F${ar}+$G${ar}*{idxref})+{G["d_rate"]}', fmt=PCT1, bold=True)
            put(ws, f'{c}{rr("pcu")}', f'=IF(N({p}{rr("pcu")})>0,{p}{rr("pcu")}*(1+{c}{rr("tg")}),"")', fmt=NUM1)
            put(ws, f'{c}{rr("rev_fy")}', f'={p}{rr("rev_fy")}*(1+{c}{rr("tg")})*(1+{c}{rr("rate")})', fmt=NUM)
            first = f'{c}${d0}=${TC[FY0]}${d0}'
            shf = lambda lfy, lm: f'IF({first},{G["fy27m"]}/12,IF({c}${d0}<{lfy},1,IF({c}${d0}={lfy},{lm}/12,0)))'
            put(ws, f'{c}{rr("share")}', '=' + shf(f'$M${ar}', f'$N${ar}'), fmt='0.00')
            if orig:
                put(ws, f'{c}{rr("mult")}', f'=IFERROR({c}{rr("share")}/({shf(f"$I${ar}", f"$J${ar}")}),0)', fmt='0.00')
            put(ws, f'{c}{rr("rev")}', f'={c}{rr("rev_fy")}*{c}{rr("share")}', fmt=NUM, bold=True)
            v, _ = vrq.get(fy, (0.0, 0.0))
            put(ws, f'{c}{rr("vr")}', round(v, 2), fmt=NUM)
            put(ws, f'{c}{rr("diff")}', f'=IFERROR({c}{rr("rev")}/{c}{rr("vr")}-1,"")', fmt=PCT1, italic=True)
        rows[code] = {k: rr(k) for k in OFF if k != 'mult' or orig}
        blocks.append((rr('hdr'), rr('mult') if orig else rr('diff')))
    # ---------- totals ----------
    s0 = b0 + len(TOLL) * BLK
    label(ws, s0, 'Toll SPVs – total', bold=True, border_b=True)
    for fy, c in TC.items():
        put(ws, f'{c}{s0}', f'FY{fy % 100}E', bold=True, border_b=True, color=BLACK)
    for j, (k, t) in enumerate([('rev', 'Toll revenue – model, Rs mn'), ('vr', 'Toll revenue – valuation report, Rs mn')]):
        label(ws, s0 + 1 + j, t, bold=k == 'rev')
        for fy, c in TC.items():
            put(ws, f'{c}{s0 + 1 + j}', '=' + '+'.join(f'{c}{rows[x[0]][k]}' for x in TOLL), fmt=NUM, bold=k == 'rev')
    label(ws, s0 + 3, 'Model vs valuation report, %', italic=True)
    for fy, c in TC.items():
        put(ws, f'{c}{s0 + 3}', f'=IFERROR({c}{s0 + 1}/{c}{s0 + 2}-1,"")', fmt=PCT1, italic=True)
    # ---------- static sensitivity grid ----------
    gblocks = []
    if grid:
        g0 = s0 + 6
        trs, wps = grid['_axes']['tr'], grid['_axes']['rate']
        label(ws, g0, 'Sensitivity – full model recalculated per case (static values; re-run builder to refresh)', bold=True, border_b=True)
        rr_ = g0 + 1
        for key, t, fmt in [('ev', 'EV of SPVs at 30-Sep-26 (attributable), Rs mn', NUM), ('dpu28', 'FY28E DPU, Rs', NUM2), ('nav27', 'FY27E NAV per unit, Rs', NUM2),
                            ('irr', 'IRR – hold to maturity', PCT1), ('irr_exit', 'IRR – exit at NAV FY31', PCT1)]:
            label(ws, rr_, t, bold=True)
            put(ws, f'C{rr_}', 'Toll rate Δ →', bold=True, color=BLACK)
            for j, dw in enumerate(wps):
                put(ws, f'{L(4 + j)}{rr_}', dw, fmt='+0.0%;-0.0%;0.0%', bold=True, color=BLACK)
            for k_, dtr in enumerate(trs):
                r2 = rr_ + 1 + k_
                label(ws, r2, f'  Traffic growth Δ {dtr:+.1%}' + ('  (base)' if dtr == 0 else ''))
                for j, dw in enumerate(wps):
                    v = grid.get(f'{dtr:+.3f}|{dw:+.3f}', {}).get(key)
                    if v is not None:
                        put(ws, f'{L(4 + j)}{r2}', v, fmt=fmt, color=BLACK, bold=(dtr == 0 and dw == 0))
            gblocks.append((rr_, rr_ + len(trs)))
            rr_ += len(trs) + 2
    # ---------- formatting ----------
    hist_cols = [2] + list(range(3, TC0))
    fc_cols = list(range(TC0, TC0 + len(TC)))
    for a, b in [(5, g_end)]:
        for x in range(a, b + 1):
            _fill_row(ws, x, [2], [3], hist_black=False)
    for x in range(a0, a_end + 1):
        _fill_row(ws, x, [2], list(range(3, 19)), hist_black=False)
    _box(ws, a0, range(2, 19))
    for a, b in [(d0, d_end)] + blocks + [(s0, s0 + 3)]:
        for x in range(a, b + 1):
            _fill_row(ws, x, hist_cols, fc_cols, hist_black=False)
        _box(ws, a, range(2, TC0 + len(TC)))
    for a, b in gblocks:
        for x in range(a, b + 1):
            _fill_row(ws, x, [2, 3], [4, 5, 6, 7, 8], hist_black=False)
        _box(ws, a, range(2, 9))
    ws.freeze_panes = 'C5'
    return rows, G
