"""Consolidated sheet for the Vertis model (structure follows the New Energy Infra Trust model)."""
import re
from vstyle import *
from assets import ASSETS, COL as ACOL, FY0, FYN, block_row

HIST = ['FY24', 'FY25', 'FY26']
HC = {'FY24': 'C', 'FY25': 'D', 'FY26': 'E'}
H1 = 'ZZ'                    # placeholder column: H1 FY27 actuals are written to the separate 'H1 FY27 Actual' sheet (column C)
FC = {fy: L(6 + fy - FY0) for fy in range(FY0, FYN + 1)}   # F = FY27E ... W = FY44E
FL, LASTC = FC[FY0], FC[FYN]
ACT = list(HC.values()) + [H1]
AL = "'Asset Level - Estimate'"
KEY = "'Asset Key'"

# ---------------- row map ----------------
_PL = dict(title=2, hdr=3,
           rev=5, rev_g=6, opex=8, mmr=9, prem=10, imfee=11, trustexp=12, texp=13, ebitda=15, ebitda_m=16, ebitda_g=17,
           oi_yld=18, oi=19, da=20, ebit=22, int_rate=23, fin=24, pbt=25, ctax=27, dtax=28, ttax=29, etr=30, pat=32, nci_pat=33, pat_u=34,
           units=36, dpu_g=37, dpu=38, dist=39, ndcf_ok=40)
_SEQ = ['bs_hdr', 'unitcap', 'oeq', 'roc', 'eq_u', 'nci', 'teq', None,
        'debt_lt', 'debt_st', 'debt_open', 'debt_add', 'debt_rep', 'debt', None,
        'nhai', 'prov_nc', 'dtl', 'oncl_oth', 'tncl', None, 'tel', None,
        'intang', 'ppe', 'cwip', 'goodwill', 'hamfa', 'onfa', 'dta', 'ntax', 'onca', 'tnca', None,
        'inv', 'recv', 'cash_ce', 'bank', 'cinv', 'cash', 'ocfa', 'oca', 'tca', None,
        'pay', 'ocfl', 'ocl', 'prov_c', 'ctl', 'tcl', None, 'nca', None, 'tassets', 'bsdiff', None,
        'cf_hdr', 'cf_a', 'cf_pbt', 'cf_da', 'cf_exc', 'cf_fin', 'cf_oi', 'cf_mod', 'cf_invg', 'cf_othnc', 'cf_op', 'cf_wclab',
        'cf_recv', 'cf_ham', 'cf_inv', 'cf_oassets', 'cf_pay', 'cf_prov', 'cf_ofl', 'cf_ol', 'cf_wc', 'cf_opwc', 'cf_tax', 'cfo', None,
        'cf_b', 'cf_acq', 'cf_capex', 'cf_disp', 'cf_bank', 'cf_cinv', 'cf_int', 'cfi', None,
        'cf_c', 'cf_units', 'cf_pref', 'cf_borr', 'cf_repay', 'cf_procfee', 'cf_finpaid', 'cf_dist', 'cf_ncidist', 'cff', None,
        'cf_net', 'cf_acqcash', 'cf_open', 'cf_close', 'cf_chk', 'wc_hdr', 'recv_d', 'inv_d', 'pay_d', 'wcd', None,
        'nd_hdr', 'nd_ebitda', 'nd_oi', 'nd_wc', 'nd_ham', 'nd_capex', 'nd_tax', 'nd_fin', 'nd_rep', 'nd_nci', 'ndcf', None,
        'di_hdr', 'di_ndcf', 'di_raise', 'di_payout', 'di_prop', 'di_cash', 'di_act', 'di_post', None,
        'aum_hdr', 'aum', 'netdebt', 'nci_adj', 'nav', 'navpu', 'navpu_rep', 'ndaum', None, 'as_hdr']
R = dict(_PL)
for _i, _k in enumerate(_SEQ):
    if _k:
        R[_k] = 42 + _i
T0 = R['as_hdr'] + 46       # debt totals: T0 addition, T0+1 scheduled repayment, T0+2 Offer prepayment, T0+3 total repayment


def prior(fy):
    return FC.get(fy - 1, H1)


def hh(fy, key):
    """H1 actual term added to FY27E flows."""
    return f'$ZZ${R[key]}+' if fy == FY0 else ''


def d2(c, fy, key):
    """Second-half (Oct–Mar) part of a FY27E full-year flow; full value for later years."""
    return f'({c}{R[key]}-$ZZ${R[key]})' if fy == FY0 else f'{c}{R[key]}'


HSHEET = 'H1 FY27 Actual'
HS = f"'{HSHEET}'!"
_H = {'ws': None, 'main': None}
_vput = put


def _x_main(v):
    if isinstance(v, str) and v.startswith('='):
        v = re.sub(r'\$ZZ\$(\d+)', lambda m: f"{HS}$C${m.group(1)}", v)
        v = re.sub(r'(?<![A-Z$!])ZZ(\d+)', lambda m: f"{HS}C{m.group(1)}", v)
    return v


def _x_h1(v):
    if isinstance(v, str) and v.startswith('='):
        v = re.sub(r'\$ZZ\$(\d+)', r'$C$\1', v)
        v = re.sub(r'(?<![A-Z$!])ZZ(\d+)', r'C\1', v)
        v = re.sub(r"(?<![A-Z$!'])\$C\$(\d+)", r"Consolidated!$C$\1", v)
        v = re.sub(r"(?<![A-Z$!'])\bE(\d+)", r"Consolidated!E\1", v)
    return v


def put(ws, ref, value, *args, **kw):
    if ref.startswith('ZZ'):
        return _vput(_H['ws'], 'C' + ref[2:], _x_h1(value), *args, **kw)
    return _vput(ws, ref, _x_main(value), *args, **kw)


def r_(k):
    return R[k]


def build_consolidated(ws, hist, h1, info, units_hist, a, wsh):
    """hist: {row_key: {FY24,FY25,FY26}}; h1: {row_key: H1 FY27 actual}; a: assumptions dict.
    wsh: sheet holding the H1 FY27 actuals (same row layout as Consolidated, values in column C)."""
    _H['ws'], _H['main'] = wsh, ws
    sheet_setup(ws, {'A': 2.7, 'B': 46, 'C': 10, 'D': 10, 'E': 10, 'F': 10, **{FC[fy]: 9.6 for fy in FC}})
    AS = R['as_hdr']
    label(ws, R['title'], 'Vertis Infrastructure Trust – Consolidated', bold=True)
    label(ws, R['hdr'], 'P&L, Rs. mn', bold=True, border_b=True)
    for h, c in HC.items():
        put(ws, f'{c}{R["hdr"]}', h, bold=True, border_b=True, fill=GREY_LAB)
    put(ws, f'{H1}{R["hdr"]}', 'H1FY27A', bold=True, border_b=True, fill=GREY_LAB)
    put(ws, f'{H1}{R["hdr"] - 1}', 'Apr–Sep 26', italic=True, fill=GREY_LAB)
    for fy, c in FC.items():
        put(ws, f'{c}{R["hdr"]}', f'={AL}!{ACOL[fy]}$5&"E"', bold=True, border_b=True)

    def hrow(key, text, note=None, bold=False, fmt=NUM):
        label(ws, R[key], text, bold=bold, note=note)
        for h, c in HC.items():
            v = hist.get(key, {}).get(h)
            if v is not None:
                put(ws, f'{c}{R[key]}', v, fmt=fmt, bold=bold, fill=GREY_LAB)
        if h1.get(key) is not None:
            put(ws, f'{H1}{R[key]}', h1[key], fmt=fmt, bold=bold, fill=GREY_LAB)

    def frow(key, fn, fmt=NUM, bold=False, color=None, italic=False):
        for fy, c in FC.items():
            put(ws, f'{c}{R[key]}', fn(fy, c, prior(fy)), fmt=fmt, bold=bold, color=color, italic=italic)

    def asum(fy, key):
        c = ACOL[fy]
        return '+'.join(f"{AL}!{c}{block_row(x['i'], key)}" for x in info)

    def growth(key):
        for c in ['D', 'E'] + list(FC.values()):
            p = 'E' if c == FL else chr(ord(c) - 1)
            put(ws, f'{c}{R[key + "_g"] if key + "_g" in R else R[key]}', f'=IFERROR({c}{R[key]}/{p}{R[key]}-1,"")', fmt=PCT, color=RED, italic=True)

    # ---------------- P&L ----------------
    hrow('rev', 'Revenue from operations', 'FY27E = H1 FY27 actual + H2 (Oct–Mar) SPV revenue per valuation report; later = Σ SPVs', bold=True)
    frow('rev', lambda fy, c, p: f'={hh(fy, "rev")}{asum(fy, "rev")}', bold=True)
    label(ws, R['rev_g'], 'growth, % (FY27E vs FY26)', italic=True)
    for c in ['D', 'E'] + list(FC.values()):
        p = 'E' if c == FL else chr(ord(c) - 1)
        put(ws, f'{c}{R["rev_g"]}', f'=IFERROR({c}{R["rev"]}/{p}{R["rev"]}-1,"")', fmt=PCT, color=RED, italic=True)
    hrow('opex', 'Operating & maintenance expenses', 'Linked: Σ SPV operating expenses (valuation report) + H1 actual in FY27E')
    frow('opex', lambda fy, c, p: f'={hh(fy, "opex")}{asum(fy, "opex")}')
    hrow('mmr', 'Major maintenance (MMR) expense', 'Linked: Σ SPV MMR (valuation report); history = provision for major maintenance')
    frow('mmr', lambda fy, c, p: f'={hh(fy, "mmr")}{asum(fy, "mmr")}')
    hrow('prem', 'Premium payable to authority', 'Linked: Σ SPV premium (GEPL, JPEPL)')
    frow('prem', lambda fy, c, p: f'={hh(fy, "prem")}{asum(fy, "prem")}')
    hrow('imfee', 'Investment Manager fee', f'FY27E = H1 actual × 2 (run-rate); then escalated at {a["im_esc"]:.0%} p.a.')
    frow('imfee', lambda fy, c, p: f'=$ZZ${R["imfee"]}*2' if fy == FY0 else f'={p}{R["imfee"]}*(1+$C${AS + 3})')
    hrow('trustexp', 'Other Trust-level expenses', 'As IM fee (valuation, audit, trustee, rating)')
    frow('trustexp', lambda fy, c, p: f'=$ZZ${R["trustexp"]}*2' if fy == FY0 else f'={p}{R["trustexp"]}*(1+$C${AS + 3})')
    label(ws, R['texp'], 'Total Expenses', bold=True)
    for c in ACT + list(FC.values()):
        put(ws, f'{c}{R["texp"]}', f'=SUM({c}{R["opex"]}:{c}{R["trustexp"]})', fmt=NUM, bold=True)
    label(ws, R['ebitda'], 'EBITDA', bold=True)
    for c in ACT + list(FC.values()):
        put(ws, f'{c}{R["ebitda"]}', f'={c}{R["rev"]}-{c}{R["texp"]}', fmt=NUM, bold=True)
    label(ws, R['ebitda_m'], 'margin, %', italic=True)
    label(ws, R['ebitda_g'], 'growth, % (FY27E vs FY26)', italic=True)
    for c in ACT + list(FC.values()):
        put(ws, f'{c}{R["ebitda_m"]}', f'=IFERROR({c}{R["ebitda"]}/{c}{R["rev"]},"")', fmt=PCT, color=RED, italic=True)
    for c in ['D', 'E'] + list(FC.values()):
        p = 'E' if c == FL else chr(ord(c) - 1)
        put(ws, f'{c}{R["ebitda_g"]}', f'=IFERROR({c}{R["ebitda"]}/{p}{R["ebitda"]}-1,"")', fmt=PCT, color=RED, italic=True)
    label(ws, R['oi_yld'], 'Yield on prior-period cash & bank, %', note='Assumption (Assumptions block)')
    frow('oi_yld', lambda fy, c, p: f'=$C${AS + 4}', fmt=PCT1)
    hrow('oi', 'Other Income', 'FY27E = H1 actual (incl. Rs 1,063 mn modification gain) + H2 yield × Sep-26 cash; later yield × prior cash')
    frow('oi', lambda fy, c, p: f'=$ZZ${R["oi"]}+{c}{R["oi_yld"]}*MAX(0,$ZZ${R["cash"]})*0.5' if fy == FY0 else f'={c}{R["oi_yld"]}*MAX(0,{p}{R["cash"]})')
    hrow('da', 'Depreciation and Amortisation', 'Forecast: FY26 toll-rights block amortised straight-line over AUM-weighted toll residual life (H2 only in FY27E)')
    frow('da', lambda fy, c, p: (f'=$ZZ${R["da"]}+MIN($E${R["intang"]}/$C${AS + 6}*0.5,$ZZ${R["intang"]}+({asum(fy, "capex")}))' if fy == FY0
                                 else f'=MIN($E${R["intang"]}/$C${AS + 6},{p}{R["intang"]}+({asum(fy, "capex")}))'))
    label(ws, R['ebit'], 'EBIT', bold=True)
    for c in ACT + list(FC.values()):
        put(ws, f'{c}{R["ebit"]}', f'={c}{R["ebitda"]}+{c}{R["oi"]}-{c}{R["da"]}', fmt=NUM, bold=True)
    label(ws, R['int_rate'], 'Interest Rate, %', note='DRHP: weighted average rate of interest 7.32% (Jun-26); H1 annualised')
    for c in 'DE':
        p = chr(ord(c) - 1)
        put(ws, f'{c}{R["int_rate"]}', f'=IFERROR({c}{R["fin"]}/AVERAGE({p}{R["debt"]},{c}{R["debt"]}),"")', fmt=PCT2)
    put(ws, f'{H1}{R["int_rate"]}', f'=IFERROR({H1}{R["fin"]}*2/AVERAGE(E{R["debt"]},{H1}{R["debt"]}),"")', fmt=PCT2)
    frow('int_rate', lambda fy, c, p: f'=$C${AS + 5}', fmt=PCT2)
    hrow('fin', 'Finance Expenses', 'Interest rate × average debt (FY27E: H1 actual + H2 on Sep-26 opening debt)')
    frow('fin', lambda fy, c, p: f'={hh(fy, "fin")}{c}{R["int_rate"]}*AVERAGE({c}{R["debt_open"]},{c}{R["debt"]})' + ('*0.5' if fy == FY0 else ''))
    label(ws, R['pbt'], 'PBT', bold=True)
    for c in ACT + list(FC.values()):
        put(ws, f'{c}{R["pbt"]}', f'={c}{R["ebit"]}-{c}{R["fin"]}', fmt=NUM, bold=True)
    hrow('ctax', 'Current Tax', 'Σ SPV taxation (valuation report) × calibration factor; FY27E + H1 actual')
    label(ws, R['pbt'] + 1, 'Tax calibration factor (× valuation report SPV tax)', italic=True,
          note='Valuation report tax is unlevered (ignores SPV interest paid to the Trust); scaled to actual, fading to 100%')
    for fy, c in FC.items():
        put(ws, f'{c}{R["pbt"] + 1}', f'=MIN(1,$C${AS + 16}+(1-$C${AS + 16})*MAX(0,{fy}-{FY0})/($C${AS + 17}-{FY0}))', fmt=PCT, color=RED, italic=True)
    frow('ctax', lambda fy, c, p: f'={hh(fy, "ctax")}({asum(fy, "tax")})*{c}{R["pbt"] + 1}')
    hrow('dtax', 'Deferred Tax', 'H1 FY27 actual; not forecast thereafter')
    frow('dtax', lambda fy, c, p: f'=$ZZ${R["dtax"]}' if fy == FY0 else '=0')
    label(ws, R['ttax'], 'Total Tax', bold=True)
    label(ws, R['etr'], 'Effective tax rate, %', italic=True)
    for c in ACT + list(FC.values()):
        put(ws, f'{c}{R["ttax"]}', f'={c}{R["ctax"]}+{c}{R["dtax"]}', fmt=NUM, bold=True)
        put(ws, f'{c}{R["etr"]}', f'=IFERROR({c}{R["ttax"]}/{c}{R["pbt"]},"")', fmt=PCT, color=RED, italic=True)
    label(ws, R['pat'], 'PAT', bold=True)
    for c in ACT + list(FC.values()):
        put(ws, f'{c}{R["pat"]}', f'={c}{R["pbt"]}-{c}{R["ttax"]}', fmt=NUM, bold=True)
    gr = [x for x in info if x['code'] == 'GRICL'][0]
    gi = gr['i']
    hrow('nci_pat', 'Less: share of non-controlling interest (GRICL 43.2%)',
         'GRICL consolidated at 100%: 43.2% × GRICL (EBITDA − MMR − tax) × group PAT/(EBITDA − tax) conversion; FY27E + H1 actual')
    frow('nci_pat', lambda fy, c, p: (f"={hh(fy, 'nci_pat')}(1-{AL}!$C${block_row(gi, 'interest')})*({AL}!{ACOL[fy]}{block_row(gi, 'ebitda')}-{AL}!{ACOL[fy]}{block_row(gi, 'mmr')}-{AL}!{ACOL[fy]}{block_row(gi, 'tax')})"
                                      f"*IFERROR({d2(c, fy, 'pat')}/({d2(c, fy, 'ebitda')}-{d2(c, fy, 'ctax')}),0)"))
    label(ws, R['pat_u'], 'PAT attributable to unitholders', bold=True)
    for c in ACT + list(FC.values()):
        put(ws, f'{c}{R["pat_u"]}', f'={c}{R["pat"]}-{c}{R["nci_pat"]}', fmt=NUM, bold=True)
    label(ws, R['units'], 'No. of units, mn', note='History: units outstanding at period end; forecast: + new units from Offer at issue price')
    for h, c in HC.items():
        if units_hist.get(h):
            put(ws, f'{c}{R["units"]}', units_hist[h], fmt=NUM1, fill=GREY_LAB)
    put(ws, f'{H1}{R["units"]}', h1['units'], fmt=NUM1, fill=GREY_LAB)
    frow('units', lambda fy, c, p: f'={p}{R["units"]}+{d2(c, fy, "cf_units")}/$C${AS + 9}', fmt=NUM1)
    label(ws, R['dpu_g'], 'DPU growth, % (FY27E vs FY26)', italic=True)
    label(ws, R['dpu'], 'DPU, Rs./ unit', bold=True, note='H1FY27A = Q1 + Q2 FY27 declared (3.25 + 3.25)')
    label(ws, R['dist'], 'Distribution, Rs. mn', note='Linked: actual distribution (distribution block); FY27E = H1 declared + H2')
    label(ws, R['ndcf_ok'], 'Is NDCF generated higher than Distribution?')
    for h, c in HC.items():
        v = hist.get('dpu', {}).get(h)
        if v is not None:
            put(ws, f'{c}{R["dpu"]}', v, fmt=NUM2, bold=True, fill=GREY_LAB)
    put(ws, f'{H1}{R["dpu"]}', h1['dpu'], fmt=NUM2, bold=True, fill=GREY_LAB)
    put(ws, f'{H1}{R["dist"]}', h1['dist'], fmt=NUM, fill=GREY_LAB)
    for fy, c in FC.items():
        p = 'E' if fy == FY0 else prior(fy)
        put(ws, f'{c}{R["dist"]}', f'={c}{R["di_act"]}', fmt=NUM)
        put(ws, f'{c}{R["dpu"]}', f'=IFERROR({c}{R["dist"]}/{c}{R["units"]},0)', fmt=NUM2, bold=True)
        put(ws, f'{c}{R["dpu_g"]}', f'=IFERROR({c}{R["dpu"]}/{p}{R["dpu"]}-1,"")', fmt=PCT, color=RED, italic=True)
        put(ws, f'{c}{R["ndcf_ok"]}', f'=IF({c}{R["ndcf"]}>={c}{R["dist"]},"Yes","No")', align='right')
    return R


def build_consolidated_rest(ws, hist, h1, info, a, qx=None):
    """Balance sheet, cash flow, NDCF, distribution, AUM/NAV, assumptions and asset-wise debt schedule."""
    allc = ACT + list(FC.values())
    AS = R['as_hdr']

    def hrow(key, text, note=None, bold=False, fmt=NUM):
        label(ws, R[key], text, bold=bold, note=note)
        for h, c in HC.items():
            v = hist.get(key, {}).get(h)
            if v is not None:
                put(ws, f'{c}{R[key]}', v, fmt=fmt, bold=bold, fill=GREY_LAB)
        if h1.get(key) is not None:
            put(ws, f'{H1}{R[key]}', h1[key], fmt=fmt, bold=bold, fill=GREY_LAB)

    def frow(key, fn, fmt=NUM, bold=False):
        for fy, c in FC.items():
            put(ws, f'{c}{R[key]}', fn(fy, c, prior(fy)), fmt=fmt, bold=bold)

    def tot(key, text, expr, bold=True, cols=None, fmt=NUM):
        label(ws, R[key], text, bold=bold)
        for c in (cols or allc):
            put(ws, f'{c}{R[key]}', expr(c), fmt=fmt, bold=bold)

    def asum(fy, key):
        c = ACOL[fy]
        return '+'.join(f"{AL}!{c}{block_row(x['i'], key)}" for x in info)

    gr = [x for x in info if x['code'] == 'GRICL'][0]
    gint = f"{AL}!$C${block_row(gr['i'], 'interest')}"
    Q1PAID = f'$C${AS + 12}'

    # ---------------- Balance sheet (line by line, as reported) ----------------
    def hdr(key, text):
        label(ws, R[key], text, bold=True, border_b=True)
        for c in allc:
            put(ws, f'{c}{R[key]}', f'={c}$3', bold=True, border_b=True)

    def flat(key, text, note='Held flat at 30-Sep-26'):
        hrow(key, text, note)
        frow(key, lambda fy, c, p: f'={p}{R[key]}')

    def sub(key, text, expr, bold=True, cols=None, fmt=NUM):
        tot(key, text, expr, bold=bold, cols=cols, fmt=fmt)

    hdr('bs_hdr', 'Balance Sheet, Rs. mn')
    hrow('unitcap', 'Unit capital', 'Reported BS; forecast + Offer fresh issue')
    frow('unitcap', lambda fy, c, p: f'={p}{R["unitcap"]}+{d2(c, fy, "cf_units")}')
    hrow('oeq', 'Other equity (retained earnings)', 'Prior + PAT attributable − distribution (FY27E: Sep-26 + H2 PAT − (FY27 distribution − Q1 paid in H1))')
    frow('oeq', lambda fy, c, p: (f'={p}{R["oeq"]}+{d2(c, fy, "pat_u")}-({c}{R["dist"]}-{Q1PAID})' if fy == FY0
                                  else f'={p}{R["oeq"]}+{c}{R["pat_u"]}-{c}{R["dist"]}'))
    flat('roc', 'Distribution – repayment of capital', 'Held flat: forecast distributions charged to other equity')
    sub('eq_u', 'Equity attributable to unitholders', lambda c: f'=SUM({c}{R["unitcap"]}:{c}{R["roc"]})')
    hrow('nci', 'Non-controlling interest (GRICL 43.2%)', 'Prior + NCI share of PAT − distributions to NCI')
    frow('nci', lambda fy, c, p: f'={p}{R["nci"]}+{d2(c, fy, "nci_pat")}+{d2(c, fy, "cf_ncidist")}')
    sub('teq', 'Total Equity', lambda c: f'={c}{R["eq_u"]}+{c}{R["nci"]}')
    hrow('debt_lt', 'Long-term borrowings', 'Reported BS (non-current)')
    hrow('debt_st', 'Short-term borrowings (incl. current maturities, CP)', 'Reported BS (current)')
    label(ws, R['debt_open'], 'Opening Debt', note='FY27E opens at 30-Sep-26 reported borrowings')
    label(ws, R['debt_add'], 'Addition')
    label(ws, R['debt_rep'], 'Repayment')
    label(ws, R['debt'], 'Closing Balance (total borrowings)', bold=True, note='History: long-term + short-term; forecast from facility-wise debt schedule')
    for c in ACT:
        put(ws, f'{c}{R["debt"]}', f'={c}{R["debt_lt"]}+{c}{R["debt_st"]}', fmt=NUM, bold=True)
    for fy, c in FC.items():
        p = prior(fy)
        put(ws, f'{c}{R["debt_open"]}', f'={p}{R["debt"]}', fmt=NUM)
        put(ws, f'{c}{R["debt_add"]}', f'={c}{T0}', fmt=NUM)
        put(ws, f'{c}{R["debt_rep"]}', f'={c}{T0 + 3}', fmt=NUM)
        put(ws, f'{c}{R["debt"]}', f'={c}{R["debt_open"]}+{c}{R["debt_add"]}-{c}{R["debt_rep"]}', fmt=NUM, bold=True)
    flat('nhai', 'Other financial liabilities – NC (NHAI / PWD deferred payment)')
    flat('prov_nc', 'Provisions – non-current (major maintenance)', 'Held flat: MMR expense assumed paid in the year (valuation report cash basis)')
    flat('dtl', 'Deferred tax liabilities (net)', 'Held flat (deferred tax not forecast)')
    flat('oncl_oth', 'Other non-current liabilities')
    sub('tncl', 'Total non-current liabilities (excl. borrowings)', lambda c: f'=SUM({c}{R["nhai"]}:{c}{R["oncl_oth"]})')
    sub('tel', 'Total Equity, Borrowings & Non-current Liabilities', lambda c: f'={c}{R["teq"]}+{c}{R["debt"]}+{c}{R["tncl"]}')
    hrow('intang', 'Intangible assets – toll concession rights (net)', 'Prior + capex − amortisation')
    frow('intang', lambda fy, c, p: f'={p}{R["intang"]}-{d2(c, fy, "cf_capex")}-{d2(c, fy, "da")}')
    flat('ppe', 'Property, plant & equipment (net)')
    flat('cwip', 'Capital work-in-progress')
    flat('goodwill', 'Goodwill')
    hrow('hamfa', 'Receivable under service concession – HAM / annuity (NC + current)',
         'Prior − principal recovered (valuation report change in financial asset). H1: non-SCA other financial assets held at Mar-26')
    frow('hamfa', lambda fy, c, p: f'=MAX(0,{p}{R["hamfa"]}-({asum(fy, "principal")}))')
    flat('onfa', 'Other financial assets – NC (excl. SCA receivable)')
    flat('dta', 'Deferred tax assets (net)')
    flat('ntax', 'Non-current tax assets (net)')
    flat('onca', 'Other non-current assets')
    sub('tnca', 'Total non-current assets', lambda c: f'=SUM({c}{R["intang"]}:{c}{R["onca"]})')
    hrow('inv', 'Inventories', 'Inventory days × total expenses')
    frow('inv', lambda fy, c, p: f'={c}{R["inv_d"]}*{c}{R["texp"]}/365')
    hrow('recv', 'Trade receivables', 'Receivable days × revenue')
    frow('recv', lambda fy, c, p: f'={c}{R["recv_d"]}*{c}{R["rev"]}/365')
    hrow('cash_ce', 'Cash and cash equivalents', 'Linked: cash-flow closing balance')
    frow('cash_ce', lambda fy, c, p: f'={c}{R["cf_close"]}')
    flat('bank', 'Bank balances other than cash (deposits)')
    flat('cinv', 'Current investments (liquid funds)')
    sub('cash', 'Total cash, bank & liquid investments', lambda c: f'=SUM({c}{R["cash_ce"]}:{c}{R["cinv"]})', bold=False)
    flat('ocfa', 'Other financial assets – current (excl. SCA receivable)')
    flat('oca', 'Other current assets')
    sub('tca', 'Total current assets', lambda c: f'={c}{R["inv"]}+{c}{R["recv"]}+{c}{R["cash"]}+{c}{R["ocfa"]}+{c}{R["oca"]}')
    hrow('pay', 'Trade payables', 'Payable days × total expenses')
    frow('pay', lambda fy, c, p: f'={c}{R["pay_d"]}*{c}{R["texp"]}/365')
    flat('ocfl', 'Other financial liabilities – current')
    flat('ocl', 'Other current liabilities')
    flat('prov_c', 'Provisions – current (incl. major maintenance)')
    flat('ctl', 'Current tax liabilities (net)')
    sub('tcl', 'Total current liabilities (excl. borrowings)', lambda c: f'=SUM({c}{R["pay"]}:{c}{R["ctl"]})')
    sub('nca', 'Net current assets', lambda c: f'={c}{R["tca"]}-{c}{R["tcl"]}')
    sub('tassets', 'Total Assets (NCA + net current assets)', lambda c: f'={c}{R["tnca"]}+{c}{R["nca"]}')
    label(ws, R['bsdiff'], 'Diff', italic=True)
    for c in allc:
        put(ws, f'{c}{R["bsdiff"]}', f'=ROUND({c}{R["tel"]}-{c}{R["tassets"]},0)', fmt=NUM, fill=CHK_FILL)

    # ---------------- Cash flow (line by line, as reported) ----------------
    hdr('cf_hdr', 'Cash Flow Statement, Rs. mn')
    label(ws, R['cf_a'], 'A. Cash flow from operating activities (FY27E = H1 actual + H2 forecast)', bold=True)
    H1only = lambda key: (lambda fy, c, p: f'=$ZZ${R[key]}' if fy == FY0 else '=0')
    dB = lambda keys, sign=-1: (lambda fy, c, p: '=' + hh(fy, KEYMAP[keys[0]]) + '(' + '+'.join(
        (f'{p}{R[k]}-{c}{R[k]}' if sign < 0 else f'{c}{R[k]}-{p}{R[k]}') for k in keys) + ')')
    ops = [('cf_pbt', 'Profit before tax', 'Reported CFS; forecast = P&L PBT', lambda fy, c, p: f'={c}{R["pbt"]}'),
           ('cf_da', 'Depreciation and amortisation', 'Forecast = P&L D&A', lambda fy, c, p: f'={hh(fy, "cf_da")}{d2(c, fy, "da")}'),
           ('cf_exc', 'Impairment / exceptional items', 'Not forecast', H1only('cf_exc')),
           ('cf_fin', 'Finance costs', 'Forecast = P&L finance cost', lambda fy, c, p: f'={hh(fy, "cf_fin")}{d2(c, fy, "fin")}'),
           ('cf_oi', 'Interest income on bank deposits', 'Forecast = − P&L other income', lambda fy, c, p: f'={hh(fy, "cf_oi")}-{d2(c, fy, "oi")}'),
           ('cf_mod', '(Gain) / loss on modification of annuity / financial assets', 'Not forecast', H1only('cf_mod')),
           ('cf_invg', '(Gain) on sale / fair value of investments', 'Not forecast', H1only('cf_invg')),
           ('cf_othnc', 'Other non-cash items (provisions written back, bad debts, PPE sale, etc.)', 'Not forecast', H1only('cf_othnc'))]
    for k, t, n, fn in ops:
        hrow(k, t, n)
        frow(k, fn)
    sub('cf_op', 'Operating profit before working capital changes', lambda c: f'=SUM({c}{R["cf_pbt"]}:{c}{R["cf_othnc"]})')
    label(ws, R['cf_wclab'], 'Movements in working capital:', italic=True)
    KEYMAP.update({'recv': 'cf_recv', 'hamfa': 'cf_ham', 'inv': 'cf_inv', 'oca': 'cf_oassets', 'pay': 'cf_pay', 'prov_c': 'cf_prov',
                   'ocfl': 'cf_ofl', 'ocl': 'cf_ol', 'bank': 'cf_bank', 'cinv': 'cf_cinv'})
    wcs = [('cf_recv', 'Change in trade receivables', ['recv'], -1),
           ('cf_ham', 'Change in other financial assets (incl. HAM / annuity receivable – principal recovered)', ['hamfa', 'onfa', 'ocfa'], -1),
           ('cf_inv', 'Change in inventories', ['inv'], -1),
           ('cf_oassets', 'Change in other assets', ['oca', 'onca', 'dta', 'ntax'], -1),
           ('cf_pay', 'Change in trade payables', ['pay'], 1),
           ('cf_prov', 'Change in provisions', ['prov_c', 'prov_nc'], 1),
           ('cf_ofl', 'Change in other financial liabilities', ['ocfl', 'nhai'], 1),
           ('cf_ol', 'Change in other liabilities', ['ocl', 'ctl', 'oncl_oth'], 1)]
    for k, t, keys, sign in wcs:
        hrow(k, t, 'Reported CFS; forecast = Δ balance sheet')
        frow(k, dB(keys, sign))
    sub('cf_wc', 'Changes in working capital', lambda c: f'=SUM({c}{R["cf_recv"]}:{c}{R["cf_ol"]})')
    sub('cf_opwc', 'Cash generated from operations', lambda c: f'={c}{R["cf_op"]}+{c}{R["cf_wc"]}')
    hrow('cf_tax', 'Income tax paid (net of refunds)', 'Forecast = − total tax')
    frow('cf_tax', lambda fy, c, p: f'={hh(fy, "cf_tax")}-{d2(c, fy, "ttax")}')
    sub('cfo', 'Net cash flow from operating activities (A)', lambda c: f'={c}{R["cf_opwc"]}+{c}{R["cf_tax"]}')
    label(ws, R['cf_b'], 'B. Cash flow from investing activities', bold=True)
    inv_ = [('cf_acq', 'Acquisition of subsidiaries / deferred consideration', 'Not forecast (no acquisitions assumed)', H1only('cf_acq')),
            ('cf_capex', 'Purchase of PPE / intangibles (capex)', 'Forecast: − Σ SPV capex (valuation report)', lambda fy, c, p: f'={hh(fy, "cf_capex")}-({asum(fy, "capex")})'),
            ('cf_disp', 'Proceeds from disposal of PPE', 'Not forecast', H1only('cf_disp')),
            ('cf_bank', 'Bank deposits (net, incl. interest received)', 'Forecast = − Δ BS bank balances', dB(['bank'], -1)),
            ('cf_cinv', 'Current investments (net)', 'Forecast = − Δ BS current investments', dB(['cinv'], -1)),
            ('cf_int', 'Interest received', 'Forecast = P&L other income (history: within bank deposits line)', lambda fy, c, p: f'={hh(fy, "cf_int")}{d2(c, fy, "oi")}')]
    for k, t, n, fn in inv_:
        hrow(k, t, n)
        frow(k, fn)
    sub('cfi', 'Net cash used in investing activities (B)', lambda c: f'=SUM({c}{R["cf_acq"]}:{c}{R["cf_int"]})')
    label(ws, R['cf_c'], 'C. Cash flow from financing activities', bold=True)
    fin_ = [('cf_units', 'Proceeds from issue of units (net of issue expenses)', 'Forecast: Offer fresh issue (Assumptions; [●] in DRHP)',
             lambda fy, c, p: f'={hh(fy, "cf_units")}$C${AS + 7}' if fy == FY0 else '=0'),
            ('cf_pref', 'Preference shares (issue / redemption)', 'Not forecast', H1only('cf_pref')),
            ('cf_borr', 'Proceeds from borrowings', 'Forecast: debt schedule additions', lambda fy, c, p: f'={hh(fy, "cf_borr")}{c}{R["debt_add"]}'),
            ('cf_repay', 'Repayment of borrowings', 'Forecast: − debt schedule repayment', lambda fy, c, p: f'={hh(fy, "cf_repay")}-{c}{R["debt_rep"]}'),
            ('cf_procfee', 'Processing fees paid', 'Not forecast', H1only('cf_procfee')),
            ('cf_finpaid', 'Finance costs paid', 'Forecast = − P&L finance cost', lambda fy, c, p: f'={hh(fy, "cf_finpaid")}-{d2(c, fy, "fin")}'),
            ('cf_dist', 'Distributions to unitholders', 'Forecast = − distribution (FY27E: H1 paid incl. Q4 FY26 + Q2–Q4 FY27 in H2)',
             lambda fy, c, p: f'=$ZZ${R["cf_dist"]}-({c}{R["dist"]}-{Q1PAID})' if fy == FY0 else f'=-{c}{R["dist"]}'),
            ('cf_ncidist', 'Dividend paid to non-controlling interest (GRICL)', 'Forecast = − 43.2% × GRICL FCFF',
             lambda fy, c, p: f"={hh(fy, 'cf_ncidist')}-(1-{gint})*MAX(0,{AL}!{ACOL[fy]}{block_row(gr['i'], 'fcff')})")]
    for k, t, n, fn in fin_:
        hrow(k, t, n)
        frow(k, fn)
    sub('cff', 'Net cash flow from financing activities (C)', lambda c: f'=SUM({c}{R["cf_units"]}:{c}{R["cf_ncidist"]})')
    sub('cf_net', 'Net change in cash and cash equivalents (A+B+C)', lambda c: f'={c}{R["cfo"]}+{c}{R["cfi"]}+{c}{R["cff"]}')
    hrow('cf_acqcash', 'Cash added on acquisition of subsidiaries', 'Not forecast')
    frow('cf_acqcash', H1only('cf_acqcash'))
    hrow('cf_open', 'Opening cash and cash equivalents', 'FY27E opens at 31-Mar-26 (H1 + H2 flows)')
    frow('cf_open', lambda fy, c, p: f'=$E${R["cash_ce"]}' if fy == FY0 else f'={p}{R["cash_ce"]}')
    sub('cf_close', 'Closing cash and cash equivalents', lambda c: f'={c}{R["cf_open"]}+{c}{R["cf_net"]}+{c}{R["cf_acqcash"]}')
    label(ws, R['cf_chk'], 'Check (vs balance sheet)', italic=True)
    for c in allc:
        put(ws, f'{c}{R["cf_chk"]}', f'=ROUND({c}{R["cf_close"]}-{c}{R["cash_ce"]},0)', fmt=NUM, fill=CHK_FILL)
    # working capital days (as template)
    hdr('wc_hdr', 'Working Capital')
    for k, t, num, den in [('recv_d', 'Receivable Days', 'recv', 'rev'), ('inv_d', 'Inventory Days', 'inv', 'texp'), ('pay_d', 'Payable Days', 'pay', 'texp')]:
        label(ws, R[k], t, note='History: BS ÷ P&L × 365 (H1 annualised); forecast held at H1 FY27 level')
        for c in ACT:
            put(ws, f'{c}{R[k]}', f'=IFERROR({c}{R[num]}/({c}{R[den]}*{2 if c == H1 else 1})*365,0)', fmt=NUM1)
        for fy, c in FC.items():
            put(ws, f'{c}{R[k]}', f'=$ZZ${R[k]}', fmt=NUM1)
    sub('wcd', 'Working Capital Days', lambda c: f'={c}{R["recv_d"]}+{c}{R["inv_d"]}-{c}{R["pay_d"]}', bold=False, fmt=NUM1)

    # ---------------- NDCF ----------------
    label(ws, R['nd_hdr'], 'NDCF, Rs. mn (FY27E build-up rows = H2 only; H1 = reported)', bold=True, border_b=True)
    for c in allc:
        put(ws, f'{c}{R["nd_hdr"]}', f'={c}$3', bold=True, border_b=True)
    hrow('ndcf', 'NDCF Generated (Trust, as reported)', 'History: reported NDCF (DRHP key metrics; H1FY27A Trust NDCF after release, Rs 9,814.9 mn); FY27E = H1 reported + H2', bold=True)
    for k, t, fn in [('nd_ebitda', 'EBITDA', lambda fy, c, p: f'={d2(c, fy, "ebitda")}'),
                     ('nd_oi', 'Other income', lambda fy, c, p: f'={d2(c, fy, "oi")}'),
                     ('nd_wc', 'WC movement (excl. HAM principal)', lambda fy, c, p: f'={d2(c, fy, "cf_wc")}-{d2(c, fy, "cf_ham")}'),
                     ('nd_ham', 'HAM / annuity principal recovered', lambda fy, c, p: f'={d2(c, fy, "cf_ham")}'),
                     ('nd_capex', 'Capex', lambda fy, c, p: f'={d2(c, fy, "cf_capex")}'),
                     ('nd_tax', 'Tax paid', lambda fy, c, p: f'={d2(c, fy, "cf_tax")}'),
                     ('nd_fin', 'Finance cost paid', lambda fy, c, p: f'={d2(c, fy, "cf_finpaid")}'),
                     ('nd_rep', 'Scheduled debt repayment (facility-wise proxy; refinanced bullets excluded)', lambda fy, c, p: f'=-{c}{T0 + 1}'),
                     ('nd_nci', 'Cash attributable to non-controlling interest (GRICL)', lambda fy, c, p: f'={d2(c, fy, "cf_ncidist")}')]:
        label(ws, R[k], t)
        frow(k, fn)
    for fy, c in FC.items():
        put(ws, f'{c}{R["ndcf"]}', f'={hh(fy, "ndcf")}SUM({c}{R["nd_ebitda"]}:{c}{R["nd_nci"]})', fmt=NUM, bold=True)

    # ---------------- Distribution ----------------
    label(ws, R['di_hdr'], 'Distribution, Rs. mn', bold=True, border_b=True)
    for c in allc:
        put(ws, f'{c}{R["di_hdr"]}', f'={c}$3', bold=True, border_b=True)
    for k, t, note, fn, fmt in [
            ('di_ndcf', 'NDCF', None, lambda fy, c, p: f'={c}{R["ndcf"]}', NUM),
            ('di_raise', 'Add: Capital raise not used for debt prepayment', 'Offer proceeds − prepayment', lambda fy, c, p: f'={d2(c, fy, "cf_units")}-{c}{T0 + 2}', NUM),
            ('di_payout', 'Payout (% of NDCF)', 'Assumption', lambda fy, c, p: f'=$C${AS + 2}', PCT),
            ('di_prop', 'Proposed Distribution', 'Payout × NDCF (FY27E: H1 declared + payout × H2 NDCF)',
             lambda fy, c, p: (f'=$ZZ${R["dist"]}+MAX(0,{c}{R["di_payout"]}*{d2(c, fy, "di_ndcf")})' if fy == FY0 else f'=MAX(0,{c}{R["di_payout"]}*{c}{R["di_ndcf"]})'), NUM),
            ('di_cash', 'Cash available (opening cash + NDCF + raise)', 'FY27E: 30-Sep-26 cash + H2 NDCF + raise',
             lambda fy, c, p: f'={p}{R["cash"]}+{d2(c, fy, "di_ndcf")}+{c}{R["di_raise"]}', NUM),
            ('di_act', 'Actual Distribution', 'Lower of proposed and cash available',
             lambda fy, c, p: (f'=$ZZ${R["dist"]}+MAX(0,MIN({c}{R["di_prop"]}-$ZZ${R["dist"]},{c}{R["di_cash"]}))' if fy == FY0 else f'=MAX(0,MIN({c}{R["di_prop"]},{c}{R["di_cash"]}))'), NUM),
            ('di_post', 'Distribution paid after 30-Sep-26 valuation date', 'FY27E = Q2–Q4 FY27 (FY27 distribution − Q1 paid in Aug-26); used in IRR',
             lambda fy, c, p: f'={c}{R["di_act"]}-{Q1PAID}' if fy == FY0 else f'={c}{R["di_act"]}', NUM)]:
        label(ws, R[k], t, note=note, bold=k == 'di_act')
        frow(k, fn, fmt=fmt, bold=k == 'di_act')
    put(ws, f'{H1}{R["di_ndcf"]}', f'={H1}{R["ndcf"]}', fmt=NUM)
    put(ws, f'{H1}{R["di_act"]}', f'={H1}{R["dist"]}', fmt=NUM, bold=True)

    # ---------------- AUM & NAV ----------------
    label(ws, R['aum_hdr'], 'AUM & NAV, Rs. mn', bold=True, border_b=True)
    for c in allc:
        put(ws, f'{c}{R["aum_hdr"]}', f'={c}$3', bold=True, border_b=True)
    label(ws, R['aum'], 'AUM – EV of SPVs attributable to the Trust (excl. cash)', bold=True,
          note='H1FY27A = valuation report EVs at 30-Sep-26 (GRICL at 56.8%); forecast = NPV of remaining SPV FCFF at each SPV WACC, mid-year, at FY end')
    put(ws, f'{H1}{R["aum"]}', '=' + '+'.join(f"{AL}!$C${block_row(x['i'], 'ev_attr')}" for x in info), fmt=NUM, bold=True)
    for fy, c in FC.items():
        nxt = ACOL.get(fy + 1)
        if nxt is None:
            put(ws, f'{c}{R["aum"]}', 0, fmt=NUM, bold=True, color=BLACK)
            continue
        LA = ACOL[FYN]
        terms = []
        for x in info:
            w = f"{AL}!$C${block_row(x['i'], 'wacc')}"
            terms.append(f"{AL}!$C${block_row(x['i'], 'interest')}*NPV({w},{AL}!{nxt}{block_row(x['i'], 'fcff')}:${LA}${block_row(x['i'], 'fcff')})*(1+{w})^0.5")
        put(ws, f'{c}{R["aum"]}', '=' + '+'.join(terms), fmt=NUM, bold=True)
    tot('netdebt', 'Less: Net Debt (consolidated borrowings − cash)', lambda c: f'={c}{R["debt"]}-{c}{R["cash"]}', bold=False)
    label(ws, R['nci_adj'], 'Add: NCI share (43.2%) of GRICL net debt / (less: of net cash)',
          note='GRICL consolidated at 100% but EV taken at 56.8% (valuation report / DRHP): remove 43.2% of GRICL NCDs and cash from Trust net debt')
    for fy, c in FC.items():
        put(ws, f'{c}{R["nci_adj"]}', f'=(1-{gint})*(MAX(0,$C${AS + 13}*(1-({fy}-2026)/($C${AS + 15}-2026)))-IF({fy}<={gr["last_fy"]},$C${AS + 14},0))', fmt=NUM)
    put(ws, f'{H1}{R["nci_adj"]}', f'=(1-{gint})*($C${AS + 13}*(1-0.5/($C${AS + 15}-2026))-$C${AS + 14})', fmt=NUM)
    tot('nav', 'NAV (Equity attributable to unitholders)', lambda c: f'={c}{R["aum"]}-{c}{R["netdebt"]}+{c}{R["nci_adj"]}', cols=[H1] + list(FC.values()))
    tot('navpu', 'NAV, Rs./ unit (model)', lambda c: f'=IFERROR({c}{R["nav"]}/{c}{R["units"]},0)', cols=[H1] + list(FC.values()), fmt=NUM2)
    label(ws, R['navpu_rep'], 'NAV, Rs./ unit – reported (fair value)', note='Reported FV NAV incl. other net assets at book; H1FY27A 30-Sep-26 = Rs 106.43')
    for h, c in HC.items():
        v = hist.get('navpu', {}).get(h)
        if v is not None:
            put(ws, f'{c}{R["navpu_rep"]}', v, fmt=NUM2, fill=GREY_LAB)
    put(ws, f'{H1}{R["navpu_rep"]}', h1['navpu'], fmt=NUM2, fill=GREY_LAB)
    tot('ndaum', 'Net Debt (attributable) / AUM, %', lambda c: f'=IFERROR(({c}{R["netdebt"]}-{c}{R["nci_adj"]})/{c}{R["aum"]},0)', bold=False,
        cols=[H1] + list(FC.values()), fmt=PCT1)

    # ---------------- History: distribution and AUM / NAV (as PGInvIT / IndiGrid) ----------------
    from qtrly import qsum
    qcols, qrows = qx if qx else ({}, {})
    HCOLS = list(HC.items())
    for h, c in HCOLS:
        fy = h
        f_nd = qsum(qcols, qrows.get('nd_rep'), fy, qrows.get('_have_nd')) if qrows else None
        if f_nd:
            put(ws, f'{c}{R["ndcf"]}', f'={f_nd}', fmt=NUM, bold=True, fill=GREY_LAB)
        f_dpu = qsum(qcols, qrows.get('di_dpu_total'), fy, qrows.get('_have_di')) if qrows else None
        if f_dpu:
            put(ws, f'{c}{R["dpu"]}', f'={f_dpu}', fmt=NUM2, bold=True, fill=GREY_LAB)
        f_amt = qsum(qcols, qrows.get('di_amt'), fy, qrows.get('_have_di')) if qrows else None
        put(ws, f'{c}{R["di_ndcf"]}', f'={c}{R["ndcf"]}', fmt=NUM)
        put(ws, f'{c}{R["di_raise"]}', f'={c}{R["cf_units"]}', fmt=NUM)
        put(ws, f'{c}{R["di_act"]}', f'={f_amt}' if f_amt else f'={c}{R["dpu"]}*{c}{R["units"]}', fmt=NUM, bold=True)
        put(ws, f'{c}{R["di_prop"]}', f'={c}{R["di_act"]}', fmt=NUM)
        put(ws, f'{c}{R["di_payout"]}', f'=IFERROR({c}{R["di_act"]}/{c}{R["di_ndcf"]},0)', fmt=PCT)
        put(ws, f'{c}{R["di_cash"]}', f'={c}{R["cf_open"]}+{c}{R["di_ndcf"]}+{c}{R["di_raise"]}', fmt=NUM)
        put(ws, f'{c}{R["dist"]}', f'={c}{R["di_act"]}', fmt=NUM)
        # AUM = valuation report fair EV of SPVs attributable to the Trust (excl. cash), as at 31-Mar
        av = a['aum_hist'][h]
        put(ws, f'{c}{R["aum"]}', av['ev'], fmt=NUM, bold=True)
        put(ws, f'{c}{R["nci_adj"]}', f'=(1-{gint})*({av["gricl_debt"]}-{av["gricl_cash_attr"]}/{gint})', fmt=NUM)
        put(ws, f'{c}{R["nav"]}', f'={c}{R["aum"]}-{c}{R["netdebt"]}+{c}{R["nci_adj"]}', fmt=NUM, bold=True)
        put(ws, f'{c}{R["navpu"]}', f'=IFERROR({c}{R["nav"]}/{c}{R["units"]},0)', fmt=NUM2, bold=True)
        put(ws, f'{c}{R["ndaum"]}', f'=IFERROR(({c}{R["netdebt"]}-{c}{R["nci_adj"]})/{c}{R["aum"]},0)', fmt=PCT1)
    label(ws, R['aum'], 'AUM – EV of SPVs attributable to the Trust (excl. cash)', bold=True,
          note='History: valuation report fair EV at 31-Mar (GRICL 56.8%; FY24 = 12 SPVs pre-BETPL); forecast: NPV of remaining SPV FCFF at each SPV WACC')
    label(ws, R['nci_adj'], 'Add: NCI share (43.2%) of GRICL net debt / (less: of net cash)',
          note='GRICL at 56.8% in AUM: remove 43.2% of GRICL NCDs and cash (history: GRICL cash = valuation report adjusted EV − EV)')
    label(ws, R['ndcf'], 'NDCF Generated (Trust, as reported)', bold=True,
          note='History: Σ quarterly Trust NDCF after retention (Qtrly); FY24 per AR/DRHP. DRHP shows FY26 at Rs 18,991.81 mn vs 18,119.81 mn audited')
    label(ws, R['dpu'], 'DPU, Rs./ unit', bold=True, note='History: Σ quarterly DPU declared (Qtrly)')
    label(ws, R['di_payout'], 'Payout (% of NDCF)', note='History: actual distribution ÷ NDCF; forecast: assumption')

    # ---------------- Assumptions ----------------
    label(ws, AS, 'Assumptions', bold=True, border_b=True)
    put(ws, f'C{AS}', 'Value', bold=True, border_b=True, fill=GREY_LAB)
    rows = [(1, 'Valuation date', a['val_date'], DATE, 'Valuation report (Manish Gadia) as on 30-Sep-2026; key sheet AUM is the DRHP 30-Jun-26 basis'),
            (2, 'Distribution payout (% of NDCF)', a['payout'], PCT, a['payout_note']),
            (3, 'IM fee / Trust expense escalation (% p.a.)', a['im_esc'], PCT1, 'Assumption'),
            (4, 'Yield on cash & bank (% p.a.)', a['cash_yield'], PCT1, 'Assumption'),
            (5, 'Interest rate on borrowings (% p.a.)', a['int_rate'], PCT2, 'DRHP: weighted average rate of interest 7.32% (Jun-26)'),
            (6, 'Amortisation life of toll intangibles (yrs)', f"={KEY}!$N$21", NUM1, 'Linked: Asset Key toll AUM-weighted residual concession'),
            (7, 'Offer – fresh issue of units (Rs. mn)', a['offer'], NUM, 'DRHP: [●] – to be updated'),
            (8, 'Offer proceeds used to repay / prepay debt (Rs. mn)', a['offer_debt'], NUM, 'DRHP use of proceeds: [●]'),
            (9, 'Issue price (Rs./ unit)', a['issue_price'], NUM2, 'DRHP: [●]; placeholder = reported FV NAV per unit at 30-Sep-26 (Rs 106.43)'),
            (10, 'DRHP AUM at 30-Jun-26 (incl. cash, Rs. mn)', a['aum_drhp'], NUM, 'DRHP key metrics'),
            (11, 'DRHP total borrowings at 30-Jun-26 (Rs. mn)', a['debt_drhp'], NUM, 'DRHP key metrics (GRICL debt at 56.8%)'),
            (12, 'FY27 distribution paid in H1 (Q1 FY27, Rs. mn)', h1['q1_dist_paid'], NUM, 'Q2 FY27 results p.51: Rs 3.25/unit declared 31-Jul-26'),
            (13, 'GRICL NCDs at 31-Mar-26 (100%, Rs. mn)', a['gricl_debt'], NUM, 'FY26 borrowings note: 9% NCDs, half-yearly instalments to Mar-2030'),
            (14, 'GRICL cash at 30-Sep-26 (100%, Rs. mn)', a['gricl_cash'], NUM, 'Valuation report: GRICL Adjusted EV 34,515 − EV 32,487; held to concession end'),
            (15, 'GRICL NCD final repayment (FY)', 2030, '0', 'Straight-line from Mar-26'),
            (16, 'Tax calibration – base factor (actual ÷ valuation report tax)', f"=ROUND({HS}$C${R['ctax']}/({asum(FY0, 'tax')}),2)", PCT,
             'H1 FY27 actual current tax ÷ valuation report SPV tax for the next six months (Oct–Mar); live formula'),
            (17, 'Tax factor fades to 100% by (FY)', 2042, '0', 'Assumption: interest shield on Trust loans to SPVs runs off with Trust debt (final facility maturity FY42)')]
    for off, t, v, fmt, note in rows:
        label(ws, AS + off, t, note=note)
        put(ws, f'C{AS + off}', v, fmt=fmt)

    # ---------------- Debt schedule – facility wise ----------------
    D0 = AS + 19
    label(ws, D0, 'Debt schedule – facility wise, Rs. mn (repayment)', bold=True, border_b=True)
    put(ws, f'C{D0}', 'Bal. 30-Jun-26', bold=True, border_b=True)
    put(ws, f'D{D0}', 'Final FY', bold=True, border_b=True)
    put(ws, f'E{D0}', 'Repay from FY', bold=True, border_b=True)
    for c in FC.values():
        put(ws, f'{c}{D0}', f'={c}$3', bold=True, border_b=True)
    label(ws, D0 + 1, 'Proxy: each facility repaid straight-line to its disclosed final maturity (instalment amounts not disclosed); '
          'bullets / CP refinanced into term debt amortising to FY42; H2 only in FY27E', italic=True,
          note='Replace with the company repayment schedule when received')
    first = D0 + 2
    fac = a['facilities']
    for j, (name, bal, fin, start, note) in enumerate(fac):
        r = first + j
        label(ws, r, name, note=note)
        if bal is None:   # balancing line: borrowings drawn after 30-Jun-26 (terms not disclosed)
            put(ws, f'C{r}', f'=${H1}${R["debt"]}-SUM(C{first}:C{r - 1})', fmt=NUM)
        else:
            put(ws, f'C{r}', bal, fmt=NUM)
        put(ws, f'D{r}', fin, fmt='0')
        put(ws, f'E{r}', start, fmt='0')
        for fy, c in FC.items():
            put(ws, f'{c}{r}', f'=IF(AND({fy}>=$E{r},{fy}<=$D{r}),$C{r}/($D{r}-$E{r}+1-IF($E{r}={FY0},0.5,0))*IF({fy}={FY0},0.5,1),0)', fmt=NUM)
    r = first + len(fac)
    label(ws, r, 'Total (check: = 30-Sep-26 borrowings)', bold=True)
    put(ws, f'C{r}', f'=SUM(C{first}:C{r - 1})-${H1}${R["debt"]}', fmt=NUM, bold=True)
    for c in FC.values():
        put(ws, f'{c}{r}', f'=SUM({c}{first}:{c}{r - 1})', fmt=NUM, bold=True)
    lastr = r - 1
    assert lastr < T0, lastr
    tots = [(0, 'Total – addition', lambda fy, c: '=0'),
            (1, 'Total – scheduled repayment', lambda fy, c: f'=SUM({c}{first}:{c}{lastr})'),
            (2, 'Offer-funded prepayment of debt', lambda fy, c: f'=IF({c}$3="FY27E",$C${AS + 8},0)'),
            (3, 'Total repayment', lambda fy, c: f'=MIN({c}{R["debt_open"]}+{c}{T0},{c}{T0 + 1}+{c}{T0 + 2})')]
    for off, t, fn in tots:
        label(ws, T0 + off, t, bold=off in (1, 3))
        for fy, c in FC.items():
            put(ws, f'{c}{T0 + off}', fn(fy, c), fmt=NUM, bold=off in (1, 3))
    return dict(first=first, last=lastr, D0=D0)


KEYMAP = {}
