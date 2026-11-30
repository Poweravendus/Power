"""Traffic sheet: toll revenue = traffic × toll rate for each toll SPV.
History (FY24–FY26, H1 FY27): tollable PCU, traffic growth, toll revenue, revenue growth, implied toll-rate growth.
Forecast (FY27–FY44): base traffic growth implied from the valuation report (VR) revenue after stripping out the
concession toll-rate formula (WPI / CPI / fixed), + sensitivities; derived revenue feeds the Asset Level sheet."""
import datetime as dt
from vstyle import *
from fmt import _fill_row, _box, _check_style

FY0, FYN = 2027, 2044
HY = ['FY19', 'FY20', 'FY21', 'FY22', 'FY23', 'FY24', 'FY25', 'FY26', 'H1FY27']
HCOL = {y: L(3 + i) for i, y in enumerate(HY)}                      # C = FY19 ... K = H1FY27
TC0 = 3 + len(HY)                                                     # first forecast column index (L)
TC = {fy: L(TC0 + fy - FY0) for fy in range(FY0, FYN + 1)}          # L = FY27 ... AC = FY44
LASTC = TC[FYN]
SH = 'Traffic'
# code: (name, revised end, original end if extension pending, formula type, formula text, history keys)
TOLL = [('NTEPL', 'North Telangana Expressway', dt.date(2042, 1, 22), None, 'W340', '3% + 40% WPI (Dec series)', ['NTEPL']),
        ('GEPL', 'Godhra Expressways', dt.date(2043, 9, 8), None, 'W340', '3% + 40% WPI (Dec series)', ['GEPL']),
        ('DBCPL', 'Dewas Bhopal Corridor', dt.date(2033, 12, 2), None, 'FIX', '7% fixed (MPRDC)', ['DBCPL']),
        ('GRICL', 'Gujarat Road & Infrastructure (AM + VH)', dt.date(2038, 3, 31), None, 'CPI', '100% city CPI (Mar series)', ['GRICL_AM', 'GRICL_VH']),
        ('STPL', 'Swarna Tollway (TN + NI)', dt.date(2031, 9, 26), None, 'WPI', '100% WPI (Mar series)', ['STPL_TN', 'STPL_NI']),
        ('UTPL', 'Udupi Tollway', dt.date(2036, 1, 14), None, 'W340', '3% + 40% WPI (Dec series)', ['UTPL']),
        ('JPEPL', 'Jodhpur Pali Expressway', dt.date(2043, 11, 13), dt.date(2038, 9, 15), 'W340', '3% + 40% WPI (Dec series)', ['JPEPL']),
        ('BNHPL', 'Bareilly Nainital Highways', dt.date(2043, 3, 14), dt.date(2038, 3, 14), 'W340', '3% + 40% WPI (Jan series)', ['BNHPL'])]
OFF = dict(hdr=0, info=1, h_pcu=2, h_tg=3, h_rev=4, h_rg=5, h_rate=6, fybase=8, fymod=9, mult=10, vr=11, vrfye=12, rate_b=13,
           tr_imp=14, tr_vr27=15, tr_adj=16, tr=17, rate=18, fye=19, rev=20, diff=21)
BLK = 23
TOP = 22


def trow(i, k):
    return TOP + i * BLK + OFF[k]


def frac(end, fy):
    """Share of FY (or of Oct–Mar for FY27) in operation; dates as Excel formula."""
    start = 'DATE(2026,10,1)' if fy == FY0 else f'DATE({fy - 1},4,1)'
    return f'MAX(0,MIN({end},DATE({fy},3,31))-{start}+1)/(DATE({fy},3,31)-DATE({fy - 1},3,31))'


def build_traffic(ws, vr, hist, grid=None):
    """vr: {code: {fy: (revenue, premium)}}; hist: traffic.json content (may be partial)."""
    sheet_setup(ws, {'A': 2.7, 'B': 64, **{c: 9.2 for c in list(HCOL.values()) + list(TC.values())}})
    label(ws, 2, 'Vertis Infrastructure Trust – Toll traffic and revenue build', bold=True, fill=None)
    label(ws, 3, 'Revenue = prior-year full-year revenue × (1 + traffic growth) × (1 + toll-rate growth) × share of year in operation. '
                 'Base traffic growth is implied from the valuation report after stripping out the concession toll-rate formula, so the base case ties to the 30-Sep-26 valuation.',
          italic=True, fill=None)
    # ---- inputs ----
    r = 5
    label(ws, r, 'Sensitivity inputs', bold=True)
    for c in 'C':
        put(ws, f'{c}{r}', 'Input', bold=True, color=BLACK)
    ins = [('d_tr', 'Traffic growth – change vs base, all toll SPVs (% points p.a.)', 0.0, PCT1),
           ('d_wpi', 'WPI – change vs base (% points p.a.)', 0.0, PCT1),
           ('d_cpi', 'CPI – change vs base (% points p.a.)', 0.0, PCT1),
           ('ext', 'Include pending traffic-clause extensions – JPEPL, BNHPL (1 = yes, 0 = no)', 1, '0'),
           ('taxr', 'Tax rate on incremental toll EBITDA', 0.286, PCT1)]
    INP = {}
    for k, t, v, fmt in ins:
        r += 1
        label(ws, r, t)
        put(ws, f'C{r}', v, fmt=fmt)
        INP[k] = f'{SH}!$C${r}'
    inp_end = r
    r += 2
    idx0 = r
    label(ws, r, 'Price indices, % p.a.', bold=True, border_b=True)
    for fy, c in TC.items():
        put(ws, f'{c}{r}', f'FY{fy % 100}E', bold=True, border_b=True, color=BLACK)
    IDX = {}
    for k, t, v, note in [('wpi_b', 'WPI – base', 0.05, 'Valuation report: WPI 3.9%–6.1% p.a. over the projection period (path not disclosed; mid-point used)'),
                          ('cpi_b', 'CPI – base', 0.05, 'GRICL toll rates indexed to city CPI; assumption'),
                          ('wpi', 'WPI – model', None, 'Base + sensitivity'),
                          ('cpi', 'CPI – model', None, 'Base + sensitivity')]:
        r += 1
        label(ws, r, t, note=note)
        for fy, c in TC.items():
            if v is not None:
                put(ws, f'{c}{r}', v, fmt=PCT1)
            else:
                base = IDX['wpi_b' if k == 'wpi' else 'cpi_b']
                put(ws, f'{c}{r}', f'={c}{base}+{INP["d_wpi" if k == "wpi" else "d_cpi"]}', fmt=PCT1)
        IDX[k] = r
    idx1 = r

    def rate_f(kind, c, model):
        w = f'{c}{IDX["wpi" if model else "wpi_b"]}'
        cp = f'{c}{IDX["cpi" if model else "cpi_b"]}'
        return {'W340': f'3%+40%*{w}', 'WPI': w, 'CPI': cp, 'FIX': '7%'}[kind]

    # ---- per SPV ----
    rows = {}
    blocks = []
    for i, (code, name, end, orig, kind, ftxt, hkeys) in enumerate(TOLL):
        rr = lambda k: trow(i, k)
        r0 = rr('hdr')
        label(ws, r0, f'{code} – {name}', bold=True, border_b=True)
        for h, c in HCOL.items():
            put(ws, f'{c}{r0}', h + ('A' if h != 'H1FY27' else ''), bold=True, border_b=True, color=BLACK)
        for fy, c in TC.items():
            put(ws, f'{c}{r0}', f'FY{fy % 100}E', bold=True, border_b=True, color=BLACK)
        label(ws, rr('info'), f'Toll rate escalation: {ftxt}; concession end {end:%d-%b-%Y}' + (f' (original {orig:%d-%b-%Y}; extension pending approval)' if orig else ''),
              italic=True)
        # history
        A = (hist or {}).get('annual', {})
        Qh = (hist or {}).get('h1', {})
        def hv(key, y, field):
            return ((A.get(key) or {}).get(y) or {}).get(field)
        label(ws, rr('h_pcu'), 'Tollable traffic, avg daily PCU (000)', note='Investor presentation Nov-26 p.22 Historical Traffic Summary; GRICL / STPL = sum of stretches')
        label(ws, rr('h_tg'), 'Traffic growth, %', note='From PCU series; H1FY27 = YoY per Q2 FY27 investor presentation (stretches weighted by FY26 revenue)')
        label(ws, rr('h_rev'), 'Toll revenue, Rs mn', note='Annual reports (asset pages; GRICL at 100%); UTPL FY25 per Trust project-wise table')
        label(ws, rr('h_rg'), 'Toll revenue growth, %', note='H1FY27 = YoY per Q2 FY27 investor presentation')
        label(ws, rr('h_rate'), 'Implied toll-rate / mix growth, %', note='(1 + revenue growth) ÷ (1 + traffic growth) − 1')
        hcs = list(HCOL.items())
        for j, (y, c) in enumerate(hcs):
            pc = hcs[j - 1][1] if j > 0 else None
            if y != 'H1FY27':
                pcus = [hv(k, y, 'pcu') for k in hkeys]
                revs = [hv(k, y, 'revenue_rs_mn') for k in hkeys]
                if all(p is not None for p in pcus):
                    put(ws, f'{c}{rr("h_pcu")}', round(sum(pcus) / 1000, 2), fmt=NUM1, color=BLACK)
                if all(v is not None for v in revs):
                    put(ws, f'{c}{rr("h_rev")}', round(sum(revs), 2), fmt=NUM, color=BLACK)
                if pc:
                    put(ws, f'{c}{rr("h_tg")}', f'=IF(AND(N({c}{rr("h_pcu")})>0,N({pc}{rr("h_pcu")})>0),{c}{rr("h_pcu")}/{pc}{rr("h_pcu")}-1,"")', fmt=PCT1)
                    put(ws, f'{c}{rr("h_rg")}', f'=IF(AND(N({c}{rr("h_rev")})>0,N({pc}{rr("h_rev")})>0),{c}{rr("h_rev")}/{pc}{rr("h_rev")}-1,"")', fmt=PCT1)
            else:
                w = [hv(k, 'FY26', 'revenue_rs_mn') or 1 for k in hkeys]
                tg = [(Qh.get(k) or {}).get('traffic_growth_yoy') for k in hkeys]
                rg = [(Qh.get(k) or {}).get('revenue_growth_yoy') for k in hkeys]
                if all(x is not None for x in tg):
                    put(ws, f'{c}{rr("h_tg")}', round(sum(a * b for a, b in zip(tg, w)) / sum(w), 4), fmt=PCT1, color=BLACK)
                if all(x is not None for x in rg):
                    put(ws, f'{c}{rr("h_rg")}', round(sum(a * b for a, b in zip(rg, w)) / sum(w), 4), fmt=PCT1, color=BLACK)
            put(ws, f'{c}{rr("h_rate")}', f'=IFERROR(IF(OR({c}{rr("h_rg")}="",{c}{rr("h_tg")}=""),"",(1+{c}{rr("h_rg")})/(1+{c}{rr("h_tg")})-1),"")', fmt=PCT1)
        # forecast
        endc = f'DATE({end.year},{end.month},{end.day})'
        endm = endc if not orig else f'IF({INP["ext"]}=1,{endc},DATE({orig.year},{orig.month},{orig.day}))'
        labels = [('fybase', 'Share of year in operation – valuation report basis', 'Oct–Mar for FY27; concession end date'),
                  ('fymod', 'Share of year in operation – model', 'Pending extensions switch' if orig else 'Same as valuation report'),
                  ('mult', 'Operating multiplier vs valuation report (costs)', 'Model ÷ VR share; scales O&M, MMR, capex, WC, tax'),
                  ('vr', 'Toll revenue – valuation report, Rs mn', 'Valuation report 30-Sep-26 Appendix 2.x (FY27 = Oct–Mar)'),
                  ('vrfye', 'Full-year equivalent revenue – valuation report', 'VR revenue ÷ share of year'),
                  ('rate_b', 'Toll-rate growth – base (concession formula × base index)', ftxt),
                  ('tr_imp', 'Traffic growth – implied by valuation report (base)', '(1 + VR full-year revenue growth) ÷ (1 + toll-rate growth) − 1'),
                  ('tr_vr27', 'Memo: FY27 traffic growth per valuation report (investor presentation)', 'Q2 FY27 investor presentation'),
                  ('tr_adj', 'Traffic growth – SPV-specific adjustment (input, % points)', 'Input'),
                  ('tr', 'Traffic growth – model', 'Implied base + portfolio change + SPV adjustment'),
                  ('rate', 'Toll-rate growth – model', ftxt + ' on model index'),
                  ('fye', 'Full-year toll revenue – model', 'Prior year × (1 + traffic) × (1 + toll rate); FY27 = VR (Oct–Mar annualised)'),
                  ('rev', 'Toll revenue – model, Rs mn', 'Full-year revenue × share of year in operation → Asset Level'),
                  ('diff', 'Difference vs valuation report, Rs mn', None)]
        for k, t, note in labels:
            label(ws, rr(k), t, note=note, bold=k in ('rev', 'tr'))
        vrq = vr[code]
        for fy, c in TC.items():
            p = TC.get(fy - 1)
            v, _ = vrq.get(fy, (0.0, 0.0))
            put(ws, f'{c}{rr("fybase")}', f'=IF({c}{rr("vr")}>0,MAX({frac(endc, fy)},0.01),0)', fmt='0.00')
            put(ws, f'{c}{rr("fymod")}', f'={frac(endm, fy)}' if orig else f'={c}{rr("fybase")}', fmt='0.00')
            put(ws, f'{c}{rr("mult")}', f'=IF({c}{rr("fybase")}=0,0,MIN(1,{c}{rr("fymod")}/{c}{rr("fybase")}))', fmt='0.00')
            put(ws, f'{c}{rr("vr")}', round(v, 2), fmt=NUM)
            put(ws, f'{c}{rr("vrfye")}', f'=IF({c}{rr("fybase")}=0,0,{c}{rr("vr")}/{c}{rr("fybase")})', fmt=NUM)
            put(ws, f'{c}{rr("rate_b")}', f'={rate_f(kind, c, False)}', fmt=PCT1)
            put(ws, f'{c}{rr("rate")}', f'={rate_f(kind, c, True)}', fmt=PCT1)
            if fy == FY0:
                put(ws, f'{c}{rr("tr_imp")}', '', fmt=PCT1)
                tv = ((hist or {}).get('vr_fy27') or {})
                vv = [tv.get(k) for k in hkeys]
                if all(x is not None for x in vv):
                    put(ws, f'{c}{rr("tr_vr27")}', round(sum(vv) / len(vv), 4), fmt=PCT1, color=BLACK)
                put(ws, f'{c}{rr("tr")}', '', fmt=PCT1)
                put(ws, f'{c}{rr("fye")}', f'={c}{rr("vrfye")}', fmt=NUM)
            else:
                put(ws, f'{c}{rr("tr_imp")}', f'=IF(AND({c}{rr("vrfye")}>0,{p}{rr("vrfye")}>0),{c}{rr("vrfye")}/{p}{rr("vrfye")}/(1+{c}{rr("rate_b")})-1,0)', fmt=PCT1)
                put(ws, f'{c}{rr("tr_adj")}', 0.0, fmt=PCT1)
                put(ws, f'{c}{rr("tr")}', f'=IF({c}{rr("vrfye")}>0,{c}{rr("tr_imp")}+{INP["d_tr"]}+{c}{rr("tr_adj")},0)', fmt=PCT1, bold=True)
                put(ws, f'{c}{rr("fye")}', f'=IF({c}{rr("vrfye")}>0,{p}{rr("fye")}*(1+{c}{rr("tr")})*(1+{c}{rr("rate")}),0)', fmt=NUM)
            put(ws, f'{c}{rr("rev")}', f'={c}{rr("fye")}*{c}{rr("fymod")}', fmt=NUM, bold=True)
            put(ws, f'{c}{rr("diff")}', f'=ROUND({c}{rr("rev")}-{c}{rr("vr")},0)', fmt=NUM)
        rows[code] = {k: rr(k) for k in OFF}
        blocks.append((r0, rr('diff')))
    # ---- summary ----
    s0 = TOP + len(TOLL) * BLK
    label(ws, s0, 'Toll SPVs – total', bold=True, border_b=True)
    for fy, c in TC.items():
        put(ws, f'{c}{s0}', f'FY{fy % 100}E', bold=True, border_b=True, color=BLACK)
    for j, (k, t) in enumerate([('rev', 'Toll revenue – model, Rs mn'), ('vr', 'Toll revenue – valuation report, Rs mn'), ('diff', 'Difference, Rs mn')]):
        label(ws, s0 + 1 + j, t, bold=k == 'rev')
        for fy, c in TC.items():
            put(ws, f'{c}{s0 + 1 + j}', '=' + '+'.join(f'{c}{rows[x[0]][k]}' for x in TOLL), fmt=NUM, bold=k == 'rev')
    label(ws, s0 + 4, 'Toll revenue growth – model (full years)', italic=True)
    for fy, c in TC.items():
        p = TC.get(fy - 1)
        if p and fy > FY0 + 1:
            put(ws, f'{c}{s0 + 4}', f'=IFERROR({c}{s0 + 1}/{p}{s0 + 1}-1,"")', fmt=PCT1, color=RED, italic=True)
    # ---- pre-computed sensitivity grid (full model recalculated for each case) ----
    g0 = s0 + 6
    gblocks = []
    if grid:
        trs, wps = (-0.02, -0.01, 0.0, 0.01, 0.02), (-0.01, 0.0, 0.01)
        label(ws, g0, 'Sensitivity – full model recalculated for each case (static values; re-run the builder to refresh)', bold=True, border_b=True)
        rr_ = g0 + 1
        for key, t, fmt in [('ev', 'EV of SPVs at 30-Sep-26 (attributable), Rs mn', NUM), ('dpu28', 'FY28E DPU, Rs', NUM2), ('nav27', 'FY27E NAV per unit, Rs', NUM2),
                            ('irr', 'IRR – hold to maturity (entry at Rs 106.43)', PCT1), ('irr_exit', 'IRR – exit at NAV FY31', PCT1)]:
            label(ws, rr_, t, bold=True)
            put(ws, f'C{rr_}', 'WPI Δ →', bold=True, color=BLACK)
            for j, dw in enumerate(wps):
                put(ws, f'{L(4 + j)}{rr_}', dw, fmt='+0.0%;-0.0%;0.0%', bold=True, color=BLACK)
            for k_, dtr in enumerate(trs):
                r2 = rr_ + 1 + k_
                label(ws, r2, f'  Traffic growth Δ {dtr:+.1%}' + ('  (base)' if dtr == 0 else ''))
                for j, dw in enumerate(wps):
                    v = grid.get(f'{dtr:+.2f}|{dw:+.2f}', {}).get(key)
                    if v is not None:
                        put(ws, f'{L(4 + j)}{r2}', v, fmt=fmt, color=BLACK, bold=(dtr == 0 and dw == 0))
            gblocks.append((rr_, rr_ + len(trs)))
            rr_ += len(trs) + 2
    # formatting: history columns dark, forecast light; white gap between blocks
    hist_cols = [2] + list(range(3, TC0))
    fc_cols = list(range(TC0, TC0 + len(TC)))
    for a, b in [(5, inp_end), (idx0, idx1)] + blocks + [(s0, s0 + 4)]:
        for rr_ in range(a, b + 1):
            _fill_row(ws, rr_, hist_cols, fc_cols, hist_black=False)
        _box(ws, a, range(2, TC0 + len(TC)))
    for a, b in gblocks:
        for rr_ in range(a, b + 1):
            _fill_row(ws, rr_, [2, 3], [4, 5, 6], hist_black=False)
        _box(ws, a, range(2, 7))
    _check_style(ws, s0 + 3, range(TC0, TC0 + len(TC)))
    for i in range(len(TOLL)):
        _check_style(ws, trow(i, 'diff'), range(TC0, TC0 + len(TC)))
    ws.freeze_panes = 'C5'
    return rows, INP
