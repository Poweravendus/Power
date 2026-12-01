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
TC0 = 3 + len(HY)                                                      # K = FY27 (only VR expected traffic growth shown)
TC = {fy: L(TC0 + fy - FY0) for fy in range(FY0, FYN + 1)}           # K..AB
# FY27 traffic growth as per valuation report (Q2 FY27 investor presentation); split stretches PCU-weighted (FY26 PCU)
VR27 = {'NTEPL': {'NTEPL': 0.036}, 'GEPL': {'GEPL': 0.062}, 'DBCPL': {'DBCPL': 0.030},
        'GRICL': {'GRICL_AM': 0.056, 'GRICL_VH': 0.011}, 'STPL': {'STPL_TN': 0.052, 'STPL_NI': 0.046},
        'UTPL': {'UTPL': 0.046}, 'JPEPL': {'JPEPL': -0.013}, 'BNHPL': {'BNHPL': 0.044}}
FY26C = HCOL['FY26']


def build_assumptions(ws, vr, hist, al_rev=None):
    """al_rev: {code: {fy: 'Asset Level cell ref'}} for the section-4 forecast links (filled after Asset Level is built)."""
    allc = list(HCOL.values()) + list(TC.values())
    sheet_setup(ws, {'A': 2.7, 'B': 46, **{c: 9.4 for c in allc}})
    label(ws, 2, 'Vertis Infrastructure Trust – Assumptions (toll assets)', bold=True, fill=None)
    label(ws, 3, 'Blue = input. History FY19A–FY26A. Toll revenue for 6MFY27 and FY28E is taken from the valuation report (Asset Level); '
                 'FY27E shows the valuation report traffic growth (memo). Growth assumptions start FY29E: revenue = prior year × (1 + traffic) × (1 + toll rate); last concession year × months ÷ 12.', italic=True, fill=None)
    G = {}
    r = 3
    A_ = (hist or {}).get('annual', {})
    Qh = (hist or {}).get('h1', {})
    hv = lambda key, y, f: ((A_.get(key) or {}).get(y) or {}).get(f)

    def yhdr(rr_, title, hist_only=False):
        label(ws, rr_, title, bold=True, border_b=True)
        for y, c in HCOL.items():
            put(ws, f'{c}{rr_}', y + 'A', bold=True, border_b=True, color=BLACK)
        for fy, c in ({} if hist_only else TC).items():
            put(ws, f'{c}{rr_}', f'FY{fy % 100}E', bold=True, border_b=True, color=BLACK)

    r += 2
    y0 = r
    yhdr(r, 'Inflation, % p.a.')
    for k_, (t, v, note) in enumerate([('WPI', 0.05, 'FY29E input (valuation report: WPI 3.9%–6.1% p.a.); later years = prior year'),
                                       ('CPI', 0.05, 'FY29E input (GRICL toll rates indexed to city CPI); later years = prior year')]):
        rr_ = r + 1 + k_
        label(ws, rr_, t, note=note)
        for fy, c in TC.items():
            if fy <= FY0 + 1:
                continue
            p = TC.get(fy - 1) if fy - 1 > FY0 + 1 else None
            put(ws, f'{c}{rr_}', v if p is None else f'={p}{rr_}', fmt=PCT1)
    IW, IC = r + 1, r + 2
    secs = [(y0, r + 2)]
    r += 1
    n = len(TOLL)
    s1 = r + 3
    s2, s3, s4 = (s1 + k * (n + 2) for k in (1, 2, 3))
    yhdr(s1, '1. Traffic – average daily PCU (000), actuals', hist_only=True)
    yhdr(s2, '2. Traffic growth, %')
    yhdr(s3, '3. Toll-rate growth, %')
    put(ws, f'C{s3}', 'Fixed %', bold=True, border_b=True, color=BLACK)
    put(ws, f'D{s3}', 'Index share', bold=True, border_b=True, color=BLACK)
    yhdr(s4, '4. Toll revenue, Rs mn (FY28E–: Asset Level – Estimate)')
    rows = {}
    hcs = list(HCOL.items())
    for i, (code, name, hk, end, orig, fx, sh, idx, t27, tlt, ftxt) in enumerate(TOLL):
        rp, rt, rr_, rv = (s + 1 + i for s in (s1, s2, s3, s4))
        rows[code] = dict(pcu=rp, tg=rt, rg=rr_, rev=rv)
        nm = code + (' (AM + VH)' if code == 'GRICL' else ' (TN + NI)' if code == 'STPL' else '')
        label(ws, rp, nm, note='Investor presentation Historical Traffic Summary')
        label(ws, rt, nm, note=('FY27E: traffic growth as per valuation report (Q2 FY27 investor presentation)' + (' – ' + ' / '.join(f"{k.split('_')[1]} {v:.1%}" for k, v in VR27[code].items()) + ', weighted by FY26 PCU' if len(VR27[code]) > 1 else '') + ' – memo, not used (FY28E revenue from valuation report). '
                     'FY29E+: input, pre-filled = implied by valuation report revenue ÷ toll-rate formula (not an independent traffic forecast)'))
        label(ws, rr_, f'{nm} – {ftxt}', note=f'C = fixed %, D = share of {idx} (concession formula). History (FY23A–): (1 + revenue growth) ÷ (1 + traffic growth) − 1. Forecast: = C + D × {idx}')
        label(ws, rv, nm, note='Annual reports (asset pages; GRICL at 100%); UTPL FY25 per Trust table. Forecast: linked from Asset Level')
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
        lf, lm, of_, om = LASTFY[code]
        vrq = {q['fy']: q['revenue'] for q in vr[code]['rows']}
        fye_prev = vrq.get(FY0 + 1, 0.0)            # FY28E revenue (valuation report) = base for FY29E
        g27 = VR27[code]
        if len(g27) == 1:
            v27 = list(g27.values())[0]
        else:
            wts = {k: hv(k, 'FY26', 'pcu') for k in g27}
            v27 = round(sum(g27[k] * wts[k] for k in g27) / sum(wts.values()), 4)
        put(ws, f'{TC[FY0]}{rt}', v27, fmt=PCT1)
        for fy, c in TC.items():
            if fy > lf or fy <= FY0 + 1:
                continue
            put(ws, f'{c}{rr_}', f'=$C{rr_}+$D{rr_}*{c}${IC if idx == "CPI" else IW}', fmt=PCT1)
            rv_ = fx + sh * 0.05
            fye = vrq.get(fy, 0.0) / (lm / 12 if fy == lf else 1.0)
            put(ws, f'{c}{rt}', fye / fye_prev / (1 + rv_) - 1, fmt=PCT1)
            fye_prev = fye
    for a, b in [(s2, s2 + n), (s3, s3 + n), (s4, s4 + n)]:
        secs.append((a, b))
    hist_cols = [2] + list(range(3, TC0))
    fc_cols = list(range(TC0, TC0 + len(TC)))
    for a, b in secs:
        for x in range(a, b + 1):
            _fill_row(ws, x, hist_cols, fc_cols, hist_black=False)
        _box(ws, a, range(2, TC0 + len(TC)))
    for x in range(s1, s1 + n + 1):
        _fill_row(ws, x, hist_cols, [], hist_black=False)
    _box(ws, s1, range(2, TC0))
    ws.freeze_panes = 'C6'
    return rows, G


def link_revenue(ws, rows, al_cells):
    """Section 4 forecast = toll revenue calculated on Asset Level – Estimate."""
    for code, d in al_cells.items():
        for fy, ref in d.items():
            if fy == FY0:
                continue
            put(ws, f'{TC[fy]}{rows[code]["rev"]}', f"='Asset Level - Estimate'!{ref}", fmt=NUM)
