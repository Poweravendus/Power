"""Consolidated sheet for the Vertis model (structure follows the New Energy Infra Trust model)."""
import re
from vstyle import *
from assets import ASSETS, COL as ACOL, FY0, FYN, block_row

HIST = ['FY24', 'FY25', 'FY26']
HC = {'FY24': 'C', 'FY25': 'D', 'FY26': 'E'}
H1 = 'ZZ'                    # placeholder column: H1 FY27 actuals are written to the separate 'H1 FY27 Actual' sheet (column C)
FC = {fy: L(6 + fy - FY0) for fy in range(FY0, FYN + 1)}   # F = FY27E ... W = FY44E
FL, LASTC = FC[FY0], FC[FYN]
ACT = list(HC.values())
M27 = "'Asset Level - Estimate'!$C$7/12"          # share of FY27 after the valuation date (months ÷ 12)
QX = {'cols': {}, 'rows': {}}


def qh(key):
    """Sum of Q1 + Q2 FY27 actuals on the Qtrly sheet."""
    c1, c2, r = QX['cols']['Q1FY27'], QX['cols']['Q2FY27'], QX['rows'][key]
    return f'SUM(Qtrly!{c1}{r}:{c2}{r})'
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
        'nd_hdr', 'nd_toll', 'nd_ann', 'nd_rev', 'nd_opex', 'nd_ebitda', 'nd_tre', 'nd_oth', 'nd_tax', 'nd_mm', 'nd_spvdebt', 'nd_spvoth', 'nd_spv',
        'nd_ttre', 'nd_texp', 'nd_tres', 'nd_tdebt', 'ndcf', None,
        'di_hdr', 'di_ndcf', 'di_raise', 'di_payout', 'di_prop', 'di_cash', 'di_act', 'di_post', None,
        'aum_hdr', 'aum', 'netdebt', 'nav', 'navpu', 'navpu_rep', 'ndaum', None, 'as_hdr']
R = dict(_PL)
for _i, _k in enumerate(_SEQ):
    if _k:
        R[_k] = 42 + _i
T0 = R['as_hdr'] + 46       # debt totals: T0 addition, T0+1 scheduled repayment, T0+2 Offer prepayment, T0+3 total repayment


def prior(fy):
    return FC.get(fy - 1, 'E')


def hh(fy, key):
    """H1 actual term added to FY27E flows."""
    return ''


def d2(c, fy, key):
    """Second-half (Oct–Mar) part of a FY27E full-year flow; full value for later years."""
    return f'{c}{R[key]}'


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
    for fy, c in FC.items():
        put(ws, f'{c}{R["hdr"]}', f'FY{fy % 100}E', bold=True, border_b=True)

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
    hrow('rev', 'Revenue from operations', 'FY27E = H1 FY27 actual (Qtrly Q1 + Q2) + Oct–Mar Σ SPVs (Asset Level); later = Σ SPVs', bold=True)
    frow('rev', lambda fy, c, p: (f'={qh("m_rev")}+' if fy == FY0 else '=') + asum(fy, "rev"), bold=True)
    label(ws, R['rev_g'], 'growth, % (FY27E vs FY26)', italic=True)
    for c in ['D', 'E'] + list(FC.values()):
        p = 'E' if c == FL else chr(ord(c) - 1)
        put(ws, f'{c}{R["rev_g"]}', f'=IFERROR({c}{R["rev"]}/{p}{R["rev"]}-1,"")', fmt=PCT, color=RED, italic=True)
    hrow('opex', 'Operating & maintenance expenses', 'Linked: Σ SPV operating expenses (valuation report) + H1 actual in FY27E')
    frow('opex', lambda fy, c, p: (f'={qh("m_opex")}+' if fy == FY0 else '=') + asum(fy, "opex"))
    hrow('mmr', 'Major maintenance (MMR) expense', 'Linked: Σ SPV MMR (valuation report); history = provision for major maintenance')
    frow('mmr', lambda fy, c, p: (f'={qh("m_mmr")}+' if fy == FY0 else '=') + asum(fy, "mmr"))
    hrow('prem', 'Premium payable to authority', 'Linked: Σ SPV premium (GEPL, JPEPL)')
    frow('prem', lambda fy, c, p: '=' + asum(fy, "prem"))
    hrow('imfee', 'Investment Manager fee', f'FY27E = H1 actual × 2 (run-rate); then escalated at {a["im_esc"]:.0%} p.a.')
    frow('imfee', lambda fy, c, p: f'={qh("m_imfee")}*2' if fy == FY0 else f'={p}{R["imfee"]}*(1+$C${AS + 3})')
    hrow('trustexp', 'Other Trust-level expenses', 'As IM fee (valuation, audit, trustee, rating)')
    frow('trustexp', lambda fy, c, p: f'={qh("m_trust")}*2' if fy == FY0 else f'={p}{R["trustexp"]}*(1+$C${AS + 3})')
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
    hrow('oi', 'Other Income', 'FY27E = H1 actual (Qtrly; incl. Rs 1,063 mn non-cash modification gain) + H2 yield × (Mar-26 cash + H1 borrowings drawn); later yield × prior cash')
    frow('oi', lambda fy, c, p: f'={qh("m_oi")}+{c}{R["oi_yld"]}*MAX(0,{p}{R["cash"]}+$C${AS + 12})*{M27}' if fy == FY0 else f'={c}{R["oi_yld"]}*MAX(0,{p}{R["cash"]})')
    hrow('da', 'Depreciation and Amortisation', 'Forecast: FY26 toll-rights block amortised straight-line over AUM-weighted toll residual life (H2 only in FY27E)')
    frow('da', lambda fy, c, p: (f'={qh("m_da")}+$E${R["intang"]}/$C${AS + 6}*{M27}' if fy == FY0
                                 else f'=MIN($E${R["intang"]}/$C${AS + 6},{p}{R["intang"]}+({asum(fy, "capex")}))'))
    label(ws, R['ebit'], 'EBIT', bold=True)
    for c in ACT + list(FC.values()):
        put(ws, f'{c}{R["ebit"]}', f'={c}{R["ebitda"]}+{c}{R["oi"]}-{c}{R["da"]}', fmt=NUM, bold=True)
    label(ws, R['int_rate'], 'Interest Rate, %', note='DRHP: weighted average rate of interest 7.32% (Jun-26); H1 annualised')
    for c in 'DE':
        p = chr(ord(c) - 1)
        put(ws, f'{c}{R["int_rate"]}', f'=IFERROR({c}{R["fin"]}/AVERAGE({p}{R["debt"]},{c}{R["debt"]}),"")', fmt=PCT2)
    frow('int_rate', lambda fy, c, p: f'=$C${AS + 5}', fmt=PCT2)
    hrow('fin', 'Finance Expenses', 'Interest rate × average debt (FY27E: H1 actual (Qtrly) + H2 on Sep-26 debt)')
    frow('fin', lambda fy, c, p: (f'={qh("m_fin")}+{c}{R["int_rate"]}*AVERAGE({c}{R["debt_open"]}+{c}{R["debt_add"]},{c}{R["debt"]})*{M27}' if fy == FY0
                                  else f'={c}{R["int_rate"]}*AVERAGE({c}{R["debt_open"]},{c}{R["debt"]})'))
    label(ws, R['pbt'], 'PBT', bold=True)
    for c in ACT + list(FC.values()):
        put(ws, f'{c}{R["pbt"]}', f'={c}{R["ebit"]}-{c}{R["fin"]}', fmt=NUM, bold=True)
    hrow('ctax', 'Current Tax', 'Σ SPV taxation (Asset Level, per valuation report); FY27E + H1 actual (Qtrly)')
    frow('ctax', lambda fy, c, p: (f'={qh("current_tax")}+' if fy == FY0 else '=') + asum(fy, "tax"))
    hrow('dtax', 'Deferred Tax', 'FY27E = H1 FY27 actual (Qtrly); not forecast thereafter')
    frow('dtax', lambda fy, c, p: f'={qh("deferred_tax")}' if fy == FY0 else '=0')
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
    frow('nci_pat', lambda fy, c, p: ((f"={qh('pat_nci')}+" if fy == FY0 else '=') + f"(1-{AL}!$C${block_row(gi, 'interest')})*({AL}!{ACOL[fy]}{block_row(gi, 'ebitda')}-{AL}!{ACOL[fy]}{block_row(gi, 'mmr')}-{AL}!{ACOL[fy]}{block_row(gi, 'tax')})"
                                      f"*IFERROR({c}{R['pat']}/({c}{R['ebitda']}-{c}{R['ctax']}),0)"))
    label(ws, R['pat_u'], 'PAT attributable to unitholders', bold=True)
    for c in ACT + list(FC.values()):
        put(ws, f'{c}{R["pat_u"]}', f'={c}{R["pat"]}-{c}{R["nci_pat"]}', fmt=NUM, bold=True)
    label(ws, R['units'], 'No. of units, mn', note='History: units outstanding at period end; forecast: + new units from Offer at issue price')
    for h, c in HC.items():
        if units_hist.get(h):
            put(ws, f'{c}{R["units"]}', units_hist[h], fmt=NUM1, fill=GREY_LAB)
    frow('units', lambda fy, c, p: f'={p}{R["units"]}+{d2(c, fy, "cf_units")}/$C${AS + 9}', fmt=NUM1)
    label(ws, R['dpu_g'], 'DPU growth, % (FY27E vs FY26)', italic=True)
    label(ws, R['dpu'], 'DPU, Rs./ unit', bold=True)
    label(ws, R['dist'], 'Distribution, Rs. mn', note='Linked: actual distribution (distribution block)')
    label(ws, R['ndcf_ok'], 'Is NDCF generated higher than Distribution?')
    for h, c in HC.items():
        v = hist.get('dpu', {}).get(h)
        if v is not None:
            put(ws, f'{c}{R["dpu"]}', v, fmt=NUM2, bold=True, fill=GREY_LAB)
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
    ADJ = a.get('h1_adj', {})

    def flat(key, text, note='Held flat'):
        adj = ADJ.get(key)
        hrow(key, text, note + (f'; FY27E = Mar-26 {adj:+,.0f} (H1 FY27 movement, Sep-26 balance)' if adj else ''))
        frow(key, lambda fy, c, p: f'={p}{R[key]}' + (f'{adj:+.2f}' if (adj and fy == FY0) else ''))

    # ---------------- Balance sheet (line by line, as reported) ----------------
    def hdr(key, text):
        label(ws, R[key], text, bold=True, border_b=True)
        for c in allc:
            put(ws, f'{c}{R[key]}', f'={c}$3', bold=True, border_b=True)

    def sub(key, text, expr, bold=True, cols=None, fmt=NUM):
        tot(key, text, expr, bold=bold, cols=cols, fmt=fmt)

    hdr('bs_hdr', 'Balance Sheet, Rs. mn')
    hrow('unitcap', 'Unit capital', 'Reported BS; forecast + Offer fresh issue')
    frow('unitcap', lambda fy, c, p: f'={p}{R["unitcap"]}+{d2(c, fy, "cf_units")}')
    hrow('oeq', 'Other equity (retained earnings)', 'Prior + PAT attributable − distribution')
    frow('oeq', lambda fy, c, p: f'={p}{R["oeq"]}+{c}{R["pat_u"]}-{c}{R["dist"]}')
    flat('roc', 'Distribution – repayment of capital', 'Held flat: forecast distributions charged to other equity')
    sub('eq_u', 'Equity attributable to unitholders', lambda c: f'=SUM({c}{R["unitcap"]}:{c}{R["roc"]})')
    hrow('nci', 'Non-controlling interest (GRICL 43.2%)', 'Prior + NCI share of PAT − distributions to NCI')
    frow('nci', lambda fy, c, p: f'={p}{R["nci"]}+{d2(c, fy, "nci_pat")}+{d2(c, fy, "cf_ncidist")}')
    sub('teq', 'Total Equity', lambda c: f'={c}{R["eq_u"]}+{c}{R["nci"]}')
    hrow('debt_lt', 'Long-term borrowings', 'Reported BS (non-current)')
    hrow('debt_st', 'Short-term borrowings (incl. current maturities, CP)', 'Reported BS (current)')
    label(ws, R['debt_open'], 'Opening Debt', note='FY27E opens at 31-Mar-26 reported borrowings; H1 drawdown in Addition')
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
    hrow('dtl', 'Deferred tax liabilities (net)', 'Prior + deferred tax (FY27E: H1 actual; not forecast thereafter)')
    frow('dtl', lambda fy, c, p: f'={p}{R["dtl"]}+{c}{R["dtax"]}')
    flat('oncl_oth', 'Other non-current liabilities')
    sub('tncl', 'Total non-current liabilities (excl. borrowings)', lambda c: f'=SUM({c}{R["nhai"]}:{c}{R["oncl_oth"]})')
    sub('tel', 'Total Equity, Borrowings & Non-current Liabilities', lambda c: f'={c}{R["teq"]}+{c}{R["debt"]}+{c}{R["tncl"]}')
    hrow('intang', 'Intangible assets – toll concession rights (net)', 'Prior + capex − amortisation')
    frow('intang', lambda fy, c, p: f'={p}{R["intang"]}-{d2(c, fy, "cf_capex")}-{d2(c, fy, "da")}')
    flat('ppe', 'Property, plant & equipment (net)')
    flat('cwip', 'Capital work-in-progress')
    flat('goodwill', 'Goodwill')
    hrow('hamfa', 'Receivable under service concession – HAM / annuity (NC + current)',
         'Prior − principal recovered (valuation report, Oct–Mar in FY27E); FY27E also − Rs 2,434 mn H1 FY27 actual reduction (Mar-26 → Sep-26)')
    frow('hamfa', lambda fy, c, p: f'=MAX(0,{p}{R["hamfa"]}' + (f'{ADJ["hamfa"]:+.2f}' if fy == FY0 else '') + f'-({asum(fy, "principal")}))')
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
    label(ws, R['cf_a'], 'A. Cash flow from operating activities', bold=True)
    H1only = lambda key: (lambda fy, c, p: '=0')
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
    hrow('cf_tax', 'Income tax paid (net of refunds)', 'Forecast = − current tax (deferred tax via DTL)')
    frow('cf_tax', lambda fy, c, p: f'=-{c}{R["ctax"]}')
    sub('cfo', 'Net cash flow from operating activities (A)', lambda c: f'={c}{R["cf_opwc"]}+{c}{R["cf_tax"]}')
    label(ws, R['cf_b'], 'B. Cash flow from investing activities', bold=True)
    inv_ = [('cf_acq', 'Acquisition of subsidiaries / deferred consideration', 'Not forecast (no acquisitions assumed)', H1only('cf_acq')),
            ('cf_capex', 'Purchase of PPE / intangibles (capex)', 'Forecast: − Σ SPV capex (valuation report)', lambda fy, c, p: f'={hh(fy, "cf_capex")}-({asum(fy, "capex")})'),
            ('cf_disp', 'Proceeds from disposal of PPE', 'Not forecast', H1only('cf_disp')),
            ('cf_bank', 'Bank deposits (net, incl. interest received)', 'Forecast = − Δ BS bank balances', dB(['bank'], -1)),
            ('cf_cinv', 'Current investments (net)', 'Forecast = − Δ BS current investments', dB(['cinv'], -1)),
            ('cf_int', 'Interest received', 'Forecast = P&L other income (history: within bank deposits line)', lambda fy, c, p: f'={c}{R["oi"]}')]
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
            ('cf_dist', 'Distributions to unitholders', 'Forecast = − distribution',
             lambda fy, c, p: f'=-{c}{R["dist"]}'),
            ('cf_ncidist', 'Dividend paid to non-controlling interest (GRICL)',
             'Forecast = − 43.2% × GRICL FCFF (FY27E: + H1 actual paid), capped at opening NCI + NCI share of PAT (dividends limited to distributable profits)',
             lambda fy, c, p: f"=-MIN(" + (f'$C${AS + 11}+' if fy == FY0 else '') + f"(1-{gint})*MAX(0,{AL}!{ACOL[fy]}{block_row(gr['i'], 'fcff')}),MAX(0,{p}{R['nci']}+{c}{R['nci_pat']}))")]
    for k, t, n, fn in fin_:
        hrow(k, t, n)
        frow(k, fn)
    sub('cff', 'Net cash flow from financing activities (C)', lambda c: f'=SUM({c}{R["cf_units"]}:{c}{R["cf_ncidist"]})')
    sub('cf_net', 'Net change in cash and cash equivalents (A+B+C)', lambda c: f'={c}{R["cfo"]}+{c}{R["cfi"]}+{c}{R["cff"]}')
    hrow('cf_acqcash', 'Cash added on acquisition of subsidiaries', 'Not forecast')
    frow('cf_acqcash', H1only('cf_acqcash'))
    hrow('cf_open', 'Opening cash and cash equivalents')
    frow('cf_open', lambda fy, c, p: f'=$E${R["cash_ce"]}' if fy == FY0 else f'={p}{R["cash_ce"]}')
    sub('cf_close', 'Closing cash and cash equivalents', lambda c: f'={c}{R["cf_open"]}+{c}{R["cf_net"]}+{c}{R["cf_acqcash"]}')
    label(ws, R['cf_chk'], 'Check (vs balance sheet)', italic=True)
    for c in allc:
        put(ws, f'{c}{R["cf_chk"]}', f'=ROUND({c}{R["cf_close"]}-{c}{R["cash_ce"]},0)', fmt=NUM, fill=CHK_FILL)
    # working capital days (as template)
    hdr('wc_hdr', 'Working Capital')
    for k, t, num, den in [('recv_d', 'Receivable Days', 'recv', 'rev'), ('inv_d', 'Inventory Days', 'inv', 'texp'), ('pay_d', 'Payable Days', 'pay', 'texp')]:
        label(ws, R[k], t, note='History: BS ÷ P&L × 365; FY27E input at H1 FY27 level (30-Sep-26 BS ÷ H1 P&L annualised); later = prior year')
        for c in ACT:
            put(ws, f'{c}{R[k]}', f'=IFERROR({c}{R[num]}/({c}{R[den]}*{2 if c == H1 else 1})*365,0)', fmt=NUM1)
        for fy, c in FC.items():
            put(ws, f'{c}{R[k]}', ADJ['days'][k] if fy == FY0 else f'={prior(fy)}{R[k]}', fmt=NUM1)
    sub('wcd', 'Working Capital Days', lambda c: f'={c}{R["recv_d"]}+{c}{R["inv_d"]}-{c}{R["pay_d"]}', bold=False, fmt=NUM1)

    # ---------------- NDCF ----------------
    label(ws, R['nd_hdr'], 'NDCF, Rs. mn', bold=True, border_b=True)
    for c in allc:
        put(ws, f'{c}{R["nd_hdr"]}', f'={c}$3', bold=True, border_b=True)
    hrow('ndcf', 'NDCF (Trust level)', bold=True)
    # management presentation format (investor presentation "Distribution from SPV to Trust" bridge); GRICL pro-rata 56.8%
    MB = a.get('mgmt_ndcf', {})                       # {'FY25': {...}, 'FY26': {...}, 'H1FY27': {...}}
    H1B = MB.get('H1FY27', {})

    def wsum(fy, keys, cls=None, sign=''):
        ac = ACOL[fy]
        parts = []
        for x in info:
            if cls == 'toll' and x['cls'] != 'Toll':
                continue
            if cls == 'nontoll' and x['cls'] == 'Toll':
                continue
            inner = '+'.join(f"{AL}!{ac}{block_row(x['i'], k)}" for k in keys)
            parts.append(f"{AL}!$C${block_row(x['i'], 'interest')}*({inner})")
        return f"{sign}({'+'.join(parts)})"

    def h1(k):
        v = H1B.get(k)
        return f'{v:g}+' if v else ''

    def h1only(k):
        return lambda fy, c, p: (f'={H1B.get(k, 0):g}' if fy == FY0 else '=0')

    nd = [('nd_toll', 'Toll revenue (GRICL pro-rata)', 'Σ SPV toll revenue × Trust interest; FY27E = H1 actual (investor presentation) + 6MFY27',
           lambda fy, c, p: f'={h1("nd_toll") if fy == FY0 else ""}{wsum(fy, ["toll_rev"], "toll")}'),
          ('nd_ann', 'Annuity revenue (HAM / annuity, cash received)', 'Finance income + O&M income + principal recovered',
           lambda fy, c, p: f'={h1("nd_ann") if fy == FY0 else ""}{wsum(fy, ["fin_inc", "om_inc", "principal"], "nontoll")}'),
          ('nd_rev', 'Total revenue', None, lambda fy, c, p: f'={c}{R["nd_toll"]}+{c}{R["nd_ann"]}'),
          ('nd_opex', 'Operating expenses (O&M, premium, PM fee; excl. major maintenance)', None,
           lambda fy, c, p: f'={h1("nd_opex") if fy == FY0 else ""}{wsum(fy, ["opex", "prem"], None, "-")}'),
          ('nd_ebitda', 'EBITDA', None, lambda fy, c, p: f'={c}{R["nd_rev"]}+{c}{R["nd_opex"]}'),
          ('nd_tre', 'Treasury income', 'Forecast = P&L other income (FY27E: H1 actual + Oct–Mar yield on cash)',
           lambda fy, c, p: (f'={h1("nd_tre")}{c}{R["oi"]}-{qh("m_oi")}' if fy == FY0 else f'={c}{R["oi"]}')),
          ('nd_oth', 'Other receipts (incl. prior-period annuity)', 'Not forecast', h1only('nd_oth')),
          ('nd_tax', 'Income tax paid', 'Σ SPV tax (valuation report) × Trust interest',
           lambda fy, c, p: f'={h1("nd_tax") if fy == FY0 else ""}{wsum(fy, ["tax"], None, "-")}'),
          ('nd_mm', 'Major maintenance, capex & WC changes', 'Σ SPV MMR + capex + ΔWC (valuation report) × Trust interest',
           lambda fy, c, p: f'={h1("nd_mm") if fy == FY0 else ""}{wsum(fy, ["mmr", "capex", "wc"], None, "-")}'),
          ('nd_spvdebt', 'Debt servicing (SPV level)', 'Not forecast: all debt serviced at Trust level', h1only('nd_spvdebt')),
          ('nd_spvoth', 'Other SPV items (GST credit, toll receivables, reserves, cash trap)', 'Not forecast', h1only('nd_spvoth')),
          ('nd_spv', 'NDCF (SPV level)', None, lambda fy, c, p: f'=SUM({c}{R["nd_ebitda"]}:{c}{R["nd_spvoth"]})'),
          ('nd_ttre', 'Treasury income (Trust)', 'Not forecast separately (in treasury income above)', h1only('nd_ttre')),
          ('nd_texp', 'Trust expenses (IM fee, trustee, rating, etc.)', 'Forecast = − (IM fee + other Trust expenses)',
           lambda fy, c, p: (f'={h1("nd_texp")}-({c}{R["imfee"]}+{c}{R["trustexp"]}-{qh("m_imfee")}-{qh("m_trust")})' if fy == FY0
                             else f'=-({c}{R["imfee"]}+{c}{R["trustexp"]})')),
          ('nd_tres', 'Reserves released / (created) at Trust', 'Not forecast', h1only('nd_tres')),
          ('nd_tdebt', 'Debt servicing (Trust: interest + scheduled repayment)', 'Forecast = − (finance cost + facility-wise scheduled repayment proxy)',
           lambda fy, c, p: (f'={h1("nd_tdebt")}-({c}{R["fin"]}-{qh("m_fin")})-({c}{T0 + 1}+{qh("nd_debt_repayment")})' if fy == FY0
                             else f'=-({c}{R["fin"]}+{c}{T0 + 1})'))]
    for k, t, note, fn in nd:
        bold = k in ('nd_rev', 'nd_ebitda', 'nd_spv')
        label(ws, R[k], t, note=note, bold=bold)
        frow(k, fn, bold=bold)
        for h, c in HC.items():
            v = MB.get(h, {}).get(k)
            if v is not None:
                put(ws, f'{c}{R[k]}', v, fmt=NUM, fill=GREY_LAB)
    for c in ACT:
        if MB.get([h for h, cc in HC.items() if cc == c][0]):
            put(ws, f'{c}{R["nd_rev"]}', f'={c}{R["nd_toll"]}+{c}{R["nd_ann"]}', fmt=NUM, bold=True, fill=GREY_LAB)
            put(ws, f'{c}{R["nd_ebitda"]}', f'={c}{R["nd_rev"]}+{c}{R["nd_opex"]}', fmt=NUM, bold=True, fill=GREY_LAB)
            put(ws, f'{c}{R["nd_spv"]}', f'=SUM({c}{R["nd_ebitda"]}:{c}{R["nd_spvoth"]})', fmt=NUM, bold=True, fill=GREY_LAB)
    for fy, c in FC.items():
        put(ws, f'{c}{R["ndcf"]}', f'={c}{R["nd_spv"]}+SUM({c}{R["nd_ttre"]}:{c}{R["nd_tdebt"]})', fmt=NUM, bold=True)

    # ---------------- Distribution ----------------
    label(ws, R['di_hdr'], 'Distribution, Rs. mn', bold=True, border_b=True)
    for c in allc:
        put(ws, f'{c}{R["di_hdr"]}', f'={c}$3', bold=True, border_b=True)
    for k, t, note, fn, fmt in [
            ('di_ndcf', 'NDCF', None, lambda fy, c, p: f'={c}{R["ndcf"]}', NUM),
            ('di_raise', 'Add: Capital raise not used for debt prepayment', 'Offer proceeds − prepayment', lambda fy, c, p: f'={d2(c, fy, "cf_units")}-{c}{T0 + 2}', NUM),
            ('di_payout', 'Payout (% of NDCF)', 'Assumption', lambda fy, c, p: f'=$C${AS + 2}', PCT),
            ('di_prop', 'Proposed Distribution', 'Payout × NDCF', lambda fy, c, p: f'=MAX(0,{c}{R["di_payout"]}*{c}{R["di_ndcf"]})', NUM),
            ('di_cash', 'Cash available (opening cash + NDCF + raise)', None,
             lambda fy, c, p: f'={p}{R["cash"]}+{d2(c, fy, "di_ndcf")}+{c}{R["di_raise"]}', NUM),
            ('di_act', 'Actual Distribution', 'Lower of proposed and cash available',
             lambda fy, c, p: f'=MAX(0,MIN({c}{R["di_prop"]},{c}{R["di_cash"]}))', NUM),
            ('di_post', 'Distribution after 30-Sep-26 valuation date (used in IRR)', 'FY27E = FY27 distribution − H1 FY27 declared (Qtrly Q1 + Q2)',
             lambda fy, c, p: f'={c}{R["di_act"]}-{qh("di_amt")}' if fy == FY0 else f'={c}{R["di_act"]}', NUM)]:
        label(ws, R[k], t, note=note, bold=k == 'di_act')
        frow(k, fn, fmt=fmt, bold=k == 'di_act')

    # ---------------- AUM & NAV ----------------
    label(ws, R['aum_hdr'], 'AUM & NAV, Rs. mn', bold=True, border_b=True)
    for c in allc:
        put(ws, f'{c}{R["aum_hdr"]}', f'={c}$3', bold=True, border_b=True)
    label(ws, R['aum'], 'AUM – EV of SPVs attributable to the Trust (excl. cash)', bold=True,
          note='H1FY27A = valuation report EVs at 30-Sep-26 (GRICL at 56.8%); forecast = NPV of remaining SPV FCFF at each SPV WACC, mid-year, at FY end')
    for fy, c in FC.items():
        put(ws, f'{c}{R["aum"]}', '=' + '+'.join(f"{AL}!$C${block_row(x['i'], 'interest')}*{AL}!{ACOL[fy]}{block_row(x['i'], 'ev_fy')}" for x in info), fmt=NUM, bold=True)
    tot('netdebt', 'Less: Net Debt (consolidated borrowings − cash)', lambda c: f'={c}{R["debt"]}-{c}{R["cash"]}', bold=False)
    tot('nav', 'NAV (Equity attributable to unitholders)', lambda c: f'={c}{R["aum"]}-{c}{R["netdebt"]}', cols=list(FC.values()))
    tot('navpu', 'NAV, Rs./ unit (model)', lambda c: f'=IFERROR({c}{R["nav"]}/{c}{R["units"]},0)', cols=list(FC.values()), fmt=NUM2)
    label(ws, R['navpu_rep'], 'NAV, Rs./ unit – reported (fair value)', note='Reported FV NAV incl. other net assets at book; H1FY27A 30-Sep-26 = Rs 106.43')
    for h, c in HC.items():
        v = hist.get('navpu', {}).get(h)
        if v is not None:
            put(ws, f'{c}{R["navpu_rep"]}', v, fmt=NUM2, fill=GREY_LAB)
    tot('ndaum', 'Net Debt / AUM, %', lambda c: f'=IFERROR({c}{R["netdebt"]}/{c}{R["aum"]},0)', bold=False,
        cols=list(FC.values()), fmt=PCT1)

    # ---------------- History: distribution and AUM / NAV (as PGInvIT / IndiGrid) ----------------
    from qtrly import qsum
    qcols, qrows = qx if qx else ({}, {})
    HCOLS = list(HC.items())
    for h, c in HCOLS:
        fy = h
        f_nd = qsum(qcols, qrows.get('nd_rep'), fy, qrows.get('_have_nd')) if qrows else None
        if (a.get('mgmt_ndcf') or {}).get(fy):
            put(ws, f'{c}{R["ndcf"]}', f'={c}{R["nd_spv"]}+SUM({c}{R["nd_ttre"]}:{c}{R["nd_tdebt"]})', fmt=NUM, bold=True, fill=GREY_LAB)
        elif f_nd:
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
        put(ws, f'{c}{R["nav"]}', f'={c}{R["aum"]}-{c}{R["netdebt"]}', fmt=NUM, bold=True)
        put(ws, f'{c}{R["navpu"]}', f'=IFERROR({c}{R["nav"]}/{c}{R["units"]},0)', fmt=NUM2, bold=True)
        put(ws, f'{c}{R["ndaum"]}', f'=IFERROR({c}{R["netdebt"]}/{c}{R["aum"]},0)', fmt=PCT1)
    label(ws, R['aum'], 'AUM – EV of SPVs attributable to the Trust (excl. cash)', bold=True,
          note='History: valuation report fair EV at 31-Mar (GRICL 56.8%; FY24 = 12 SPVs pre-BETPL); forecast: Σ ownership × SPV EV at FY end (Asset Level)')
    label(ws, R['ndcf'], 'NDCF (Trust level)', bold=True,
          note='Management presentation format (investor presentation distribution bridge; GRICL pro-rata). FY25–FY26: annual bridges (May-25, May-26 decks); FY24: reported NDCF after retention (no bridge). FY27E: H1 bridge (Nov-26 deck) + Oct–Mar forecast. Before cash retained at SPV / Trust')
    label(ws, R['nd_hdr'], 'NDCF, Rs. mn (management presentation format)', bold=True, border_b=True)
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
            (10, 'DRHP total borrowings at 30-Jun-26 (Rs. mn)', a['debt_drhp'], NUM, 'Memo: DRHP key metrics (GRICL debt at 56.8%)'),
            (11, 'Dividend paid to NCI (GRICL) in H1 FY27 (Rs. mn)', a['h1_adj']['nci_div'], NUM, 'Q2 FY27 results CFS'),
            (12, 'Net borrowings drawn in H1 FY27 (Sep-26 − Mar-26, Rs. mn)', a['h1_adj']['net_draw'], NUM, 'Q2 FY27 results BS: borrowings Rs 126,464 mn vs Rs 115,740 mn')]
    for off, t, v, fmt, note in rows:
        label(ws, AS + off, t, note=note)
        put(ws, f'C{AS + off}', v, fmt=fmt)

    # ---------------- Debt schedule – facility wise ----------------
    D0 = AS + 14
    label(ws, D0, 'Debt schedule – facility wise, Rs. mn (repayment)', bold=True, border_b=True)
    put(ws, f'C{D0}', 'Bal. 30-Jun-26', bold=True, border_b=True)
    put(ws, f'D{D0}', 'Final FY', bold=True, border_b=True)
    put(ws, f'E{D0}', 'Repay from FY', bold=True, border_b=True)
    for fy, c in FC.items():
        put(ws, f'{c}{D0}', fy, fmt='0', bold=True, border_b=True, color=BLACK)
    label(ws, D0 + 1, 'Proxy: each facility repaid straight-line to its disclosed final maturity (instalment amounts not disclosed); '
          'bullets / CP refinanced into term debt amortising to FY42; H2 only in FY27E', italic=True,
          note='Replace with the company repayment schedule when received')
    first = D0 + 2
    fac = a['facilities']
    for j, (name, bal, fin, start, note) in enumerate(fac):
        r = first + j
        label(ws, r, name, note=note)
        if bal is None:   # balancing line: borrowings drawn after 30-Jun-26 (terms not disclosed)
            put(ws, f'C{r}', f'=$E${R["debt"]}+$C${AS + 12}-SUM(C{first}:C{r - 1})', fmt=NUM)
        else:
            put(ws, f'C{r}', bal, fmt=NUM)
        put(ws, f'D{r}', fin, fmt='0')
        put(ws, f'E{r}', start, fmt='0')
        for fy, c in FC.items():
            put(ws, f'{c}{r}', f'=IF(AND({c}${D0}>=$E{r},{c}${D0}<=$D{r}),$C{r}/($D{r}-$E{r}+1-IF($E{r}=${FL}${D0},1-{M27},0))*IF({c}${D0}=${FL}${D0},{M27},1),0)', fmt=NUM)
    r = first + len(fac)
    label(ws, r, 'Total (check: = 30-Sep-26 borrowings)', bold=True)
    put(ws, f'C{r}', f'=SUM(C{first}:C{r - 1})-$E${R["debt"]}-$C${AS + 12}', fmt=NUM, bold=True)
    for c in FC.values():
        put(ws, f'{c}{r}', f'=SUM({c}{first}:{c}{r - 1})', fmt=NUM, bold=True)
    lastr = r - 1
    assert lastr < T0, lastr
    tots = [(0, 'Total – addition', lambda fy, c: f'=$C${AS + 12}-{qh("nd_debt_repayment")}' if fy == FY0 else '=0'),
            (1, 'Total – scheduled repayment', lambda fy, c: f'=SUM({c}{first}:{c}{lastr})' + (f'-{qh("nd_debt_repayment")}' if fy == FY0 else '')),
            (2, 'Offer-funded prepayment of debt', lambda fy, c: f'=IF({c}${D0}=${FL}${D0},$C${AS + 8},0)'),
            (3, 'Total repayment', lambda fy, c: f'=MIN({c}{R["debt_open"]}+{c}{T0},{c}{T0 + 1}+{c}{T0 + 2})')]
    for off, t, fn in tots:
        label(ws, T0 + off, t, bold=off in (1, 3), note={0: 'FY27E: H1 net drawdown + H1 scheduled repayment (Qtrly NDCF)', 1: 'FY27E: Oct–Mar facility schedule + H1 actual scheduled repayment (Qtrly NDCF)'}.get(off))
        for fy, c in FC.items():
            put(ws, f'{c}{T0 + off}', fn(fy, c), fmt=NUM, bold=off in (1, 3))
    return dict(first=first, last=lastr, D0=D0)


KEYMAP = {}
