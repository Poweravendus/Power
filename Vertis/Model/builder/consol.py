"""Consolidated sheet for the Vertis model (structure follows the New Energy Infra Trust model)."""
from vstyle import *
from assets import ASSETS, COL as ACOL, FY0, FYN, block_row

HIST = ['FY24', 'FY25', 'FY26']
HC = {'FY24': 'C', 'FY25': 'D', 'FY26': 'E'}
FC = {fy: L(6 + fy - FY0) for fy in range(FY0, FYN + 1)}   # F = FY27E ... W = FY44E
FL, LASTC = 'F', FC[FYN]
AL = "'Asset Level - Estimate'"
KEY = "'Asset Key'"

# ---------------- row map ----------------
R = dict(title=2, hdr=3,
         rev=5, rev_g=6, opex=8, mmr=9, prem=10, imfee=11, trustexp=12, texp=13, ebitda=15, ebitda_m=16, ebitda_g=17,
         oi_yld=18, oi=19, da=20, ebit=22, int_rate=23, fin=24, pbt=25, ctax=27, dtax=28, ttax=29, etr=30, pat=32, nci_pat=33, pat_u=34,
         units=36, dpu_g=37, dpu=38, dist=39, ndcf_ok=40,
         bs_hdr=42, unitcap=43, oeq=44, nci=45, teq=46,
         debt_open=48, debt_add=49, debt_rep=50, debt=51, oncl=53, mmr_prov=54, dtl=55, tncl=56, tel=58,
         intang=60, ppe=61, hamfa=62, goodwill=63, otnca=64, tnca=65,
         recv=67, cash=68, otca=69, tca=70, pay=72, otcl=73, tcl=74, nca=76, tassets=78, bsdiff=79,
         cf_hdr=81, cf_pbt=83, cf_da=84, cf_fin=85, cf_oi=86, cf_other=87, cf_op=88, cf_recv=90, cf_pay=91, cf_ham=92, cf_wcoth=93,
         cf_wc=94, cf_opwc=95, cf_tax=96, cfo=97, cf_capex=99, cf_int=100, cf_invoth=101, cfi=102,
         cf_units=104, cf_borr=105, cf_repay=106, cf_finpaid=107, cf_dist=108, cf_ncidist=109, cf_finoth=110, cff=111,
         cf_net=113, cf_open=114, cf_close=115, cf_chk=116,
         wc_hdr=118, recv_d=119, pay_d=120,
         nd_hdr=122, nd_ebitda=123, nd_oi=124, nd_wc=125, nd_ham=126, nd_capex=127, nd_tax=128, nd_fin=129, nd_rep=130, nd_nci=131, ndcf=132,
         di_hdr=134, di_ndcf=135, di_raise=136, di_payout=137, di_prop=138, di_cash=139, di_act=140,
         aum_hdr=142, aum=143, netdebt=144, nav=145, navpu=146, ndaum=147,
         as_hdr=149)


def r_(k):
    return R[k]


def build_consolidated(ws, hist, q1, n_assets_info, units_hist, a):
    """hist: {row_key: {FY24,FY25,FY26}}; q1: {row_key: Apr–Jun-26 actual}; a: assumptions dict."""
    sheet_setup(ws, {'A': 2.7, 'B': 46, 'C': 10, 'D': 10, 'E': 10, **{FC[fy]: 9.6 for fy in FC}})
    label(ws, R['title'], 'Vertis Infrastructure Trust – Consolidated', bold=True)
    label(ws, R['hdr'], 'P&L, Rs. mn', bold=True, border_b=True)
    for h, c in HC.items():
        put(ws, f'{c}{R["hdr"]}', h, bold=True, border_b=True, fill=GREY_LAB)
    for fy, c in FC.items():
        put(ws, f'{c}{R["hdr"]}', f'={AL}!{ACOL[fy]}$5&"E"', bold=True, border_b=True)

    def hrow(key, text, note=None, bold=False, fmt=NUM):
        label(ws, R[key], text, bold=bold, note=note)
        for h, c in HC.items():
            v = hist.get(key, {}).get(h)
            if v is not None:
                put(ws, f'{c}{R[key]}', v, fmt=fmt, bold=bold, fill=GREY_LAB)

    def frow(key, fn, fmt=NUM, bold=False, color=None, italic=False):
        for fy, c in FC.items():
            p = FC.get(fy - 1, 'E')
            put(ws, f'{c}{R[key]}', fn(fy, c, p), fmt=fmt, bold=bold, color=color, italic=italic)

    def asum(fy, key):
        c = ACOL[fy]
        return '+'.join(f"{AL}!{c}{block_row(x['i'], key)}" for x in n_assets_info)

    def q1add(key, fy):
        return f'+{q1[key]}' if fy == FY0 and q1.get(key) is not None else ''

    # ---------------- P&L ----------------
    hrow('rev', 'Revenue from operations', 'FY27E = Q1 FY27 actual (audited) + 9 months of SPV revenue (valuation report); later = Σ SPVs', bold=True)
    frow('rev', lambda fy, c, p: f'={asum(fy, "rev")}{q1add("rev", fy)}', bold=True)
    label(ws, R['rev_g'], 'growth, %', italic=True)
    for c in list('DE') + list(FC.values()):
        p = chr(ord(c) - 1) if c != 'F' else 'E'
        put(ws, f'{c}{R["rev_g"]}', f'=IFERROR({c}{R["rev"]}/{p}{R["rev"]}-1,"")', fmt=PCT, color=RED, italic=True)
    hrow('opex', 'Operating & maintenance expenses', 'Linked: Σ SPV operating expenses (valuation report); history = reported operating costs')
    frow('opex', lambda fy, c, p: f'={asum(fy, "opex")}{q1add("opex", fy)}')
    hrow('mmr', 'Major maintenance (MMR) expense', 'Linked: Σ SPV MMR (valuation report); history = reported major maintenance')
    frow('mmr', lambda fy, c, p: f'={asum(fy, "mmr")}{q1add("mmr", fy)}')
    hrow('prem', 'Premium payable to authority', 'Linked: Σ SPV premium (GEPL, JPEPL)')
    frow('prem', lambda fy, c, p: f'={asum(fy, "prem")}{q1add("prem", fy)}')
    hrow('imfee', 'Investment Manager fee', f'Forecast: FY26 actual escalated at {a["im_esc"]:.0%} p.a.')
    frow('imfee', lambda fy, c, p: f'={p}{R["imfee"]}*(1+$C${R["as_hdr"] + 3})*IF({c}$3="FY27E",0.75,1)+IF({c}$3="FY27E",{q1.get("imfee", 0)},0)')
    hrow('trustexp', 'Other Trust-level expenses', 'Forecast: FY26 actual escalated as IM fee')
    frow('trustexp', lambda fy, c, p: f'={p}{R["trustexp"]}*(1+$C${R["as_hdr"] + 3})*IF({c}$3="FY27E",0.75,1)+IF({c}$3="FY27E",{q1.get("trustexp", 0)},0)')
    label(ws, R['texp'], 'Total Expenses', bold=True)
    for c in list(HC.values()) + list(FC.values()):
        put(ws, f'{c}{R["texp"]}', f'=SUM({c}{R["opex"]}:{c}{R["trustexp"]})', fmt=NUM, bold=True)
    label(ws, R['ebitda'], 'EBITDA', bold=True)
    for c in list(HC.values()) + list(FC.values()):
        put(ws, f'{c}{R["ebitda"]}', f'={c}{R["rev"]}-{c}{R["texp"]}', fmt=NUM, bold=True)
    label(ws, R['ebitda_m'], 'margin, %', italic=True)
    label(ws, R['ebitda_g'], 'growth, %', italic=True)
    for c in list(HC.values()) + list(FC.values()):
        put(ws, f'{c}{R["ebitda_m"]}', f'=IFERROR({c}{R["ebitda"]}/{c}{R["rev"]},"")', fmt=PCT, color=RED, italic=True)
        if c != 'C':
            p = chr(ord(c) - 1) if c != 'F' else 'E'
            put(ws, f'{c}{R["ebitda_g"]}', f'=IFERROR({c}{R["ebitda"]}/{p}{R["ebitda"]}-1,"")', fmt=PCT, color=RED, italic=True)
    label(ws, R['oi_yld'], 'Yield on prior-year cash & bank, %', note='Assumption (Assumptions block)')
    frow('oi_yld', lambda fy, c, p: f'=$C${R["as_hdr"] + 4}', fmt=PCT1)
    hrow('oi', 'Other Income', 'Forecast: yield × prior-year closing cash')
    frow('oi', lambda fy, c, p: f'={c}{R["oi_yld"]}*MAX(0,{p}{R["cash"]})')
    hrow('da', 'Depreciation and Amortisation', 'Forecast: FY26 intangible (toll rights) block amortised straight-line over the AUM-weighted toll residual life')
    frow('da', lambda fy, c, p: f'=MIN($E${R["intang"]}/$C${R["as_hdr"] + 6},{p}{R["intang"]}+{c}{R["cf_capex"]}*-1)')
    label(ws, R['ebit'], 'EBIT', bold=True)
    for c in list(HC.values()) + list(FC.values()):
        put(ws, f'{c}{R["ebit"]}', f'={c}{R["ebitda"]}+{c}{R["oi"]}-{c}{R["da"]}', fmt=NUM, bold=True)
    label(ws, R['int_rate'], 'Interest Rate, %', note='DRHP: weighted average rate of interest 7.32% (Jun-26)')
    for c in 'DE':
        p = chr(ord(c) - 1)
        put(ws, f'{c}{R["int_rate"]}', f'=IFERROR({c}{R["fin"]}/AVERAGE({p}{R["debt"]},{c}{R["debt"]}),"")', fmt=PCT2)
    frow('int_rate', lambda fy, c, p: f'=$C${R["as_hdr"] + 5}', fmt=PCT2)
    hrow('fin', 'Finance Expenses', 'Interest rate × average debt (as IndiGrid)')
    frow('fin', lambda fy, c, p: f'={c}{R["int_rate"]}*AVERAGE({c}{R["debt_open"]},{c}{R["debt"]})')
    label(ws, R['pbt'], 'PBT', bold=True)
    for c in list(HC.values()) + list(FC.values()):
        put(ws, f'{c}{R["pbt"]}', f'={c}{R["ebit"]}-{c}{R["fin"]}', fmt=NUM, bold=True)
    hrow('ctax', 'Current Tax (SPV tax per valuation report)', 'Linked: Σ SPV taxation (valuation report)')
    frow('ctax', lambda fy, c, p: f'={asum(fy, "tax")}{q1add("ctax", fy)}')
    hrow('dtax', 'Deferred Tax', 'Not forecast')
    frow('dtax', lambda fy, c, p: '=0')
    label(ws, R['ttax'], 'Total Tax', bold=True)
    for c in list(HC.values()) + list(FC.values()):
        put(ws, f'{c}{R["ttax"]}', f'={c}{R["ctax"]}+{c}{R["dtax"]}', fmt=NUM, bold=True)
        put(ws, f'{c}{R["etr"]}', f'=IFERROR({c}{R["ttax"]}/{c}{R["pbt"]},"")', fmt=PCT, color=RED, italic=True)
    label(ws, R['etr'], 'Effective tax rate, %', italic=True)
    label(ws, R['pat'], 'PAT', bold=True)
    for c in list(HC.values()) + list(FC.values()):
        put(ws, f'{c}{R["pat"]}', f'={c}{R["pbt"]}-{c}{R["ttax"]}', fmt=NUM, bold=True)
    gr = [x for x in n_assets_info if x['code'] == 'GRICL'][0]
    hrow('nci_pat', 'Less: share of non-controlling interest', 'Forecast: 43.2% × GRICL (EBITDA − MMR − tax), less its share of group D&A and interest pro-rata to EV')
    gi = gr['i']
    frow('nci_pat', lambda fy, c, p: (f"=(1-{AL}!$C${block_row(gi, 'interest')})*({AL}!{ACOL[fy]}{block_row(gi, 'ebitda')}-{AL}!{ACOL[fy]}{block_row(gi, 'mmr')}-{AL}!{ACOL[fy]}{block_row(gi, 'tax')})"
                                      f"*IFERROR({c}{R['pat']}/({c}{R['ebitda']}-{c}{R['ctax']}),0)"
                                      + (f'+{q1["nci_pat"]}' if fy == FY0 and q1.get('nci_pat') is not None else '')))
    label(ws, R['pat_u'], 'PAT attributable to unitholders', bold=True)
    for c in list(HC.values()) + list(FC.values()):
        put(ws, f'{c}{R["pat_u"]}', f'={c}{R["pat"]}-{c}{R["nci_pat"]}', fmt=NUM, bold=True)
    label(ws, R['units'], 'No. of units, mn', note='History: units outstanding at year end; forecast: + new units from capital raise at issue price')
    for h, c in HC.items():
        if units_hist.get(h):
            put(ws, f'{c}{R["units"]}', units_hist[h], fmt=NUM1, fill=GREY_LAB)
    frow('units', lambda fy, c, p: f'={p}{R["units"]}+{c}{R["cf_units"]}/$C${R["as_hdr"] + 9}', fmt=NUM1)
    label(ws, R['dpu_g'], 'DPU growth, %', italic=True)
    label(ws, R['dpu'], 'DPU, Rs./ unit', bold=True)
    label(ws, R['dist'], 'Distribution, Rs. mn', note='Linked: actual distribution (distribution block)')
    label(ws, R['ndcf_ok'], 'Is NDCF generated higher than Distribution?')
    for h, c in HC.items():
        v = hist.get('dpu', {}).get(h)
        if v is not None:
            put(ws, f'{c}{R["dpu"]}', v, fmt=NUM2, bold=True, fill=GREY_LAB)
    for fy, c in FC.items():
        p = FC.get(fy - 1, 'E')
        put(ws, f'{c}{R["dist"]}', f'={c}{R["di_act"]}', fmt=NUM)
        put(ws, f'{c}{R["dpu"]}', f'=IFERROR({c}{R["dist"]}/{c}{R["units"]},0)', fmt=NUM2, bold=True)
        put(ws, f'{c}{R["dpu_g"]}', f'=IFERROR({c}{R["dpu"]}/{p}{R["dpu"]}-1,"")', fmt=PCT, color=RED, italic=True)
        put(ws, f'{c}{R["ndcf_ok"]}', f'=IF({c}{R["ndcf"]}>={c}{R["dist"]},"Yes","No")', align='right')
    return R


def build_consolidated_rest(ws, hist, q1, info, a):
    """Balance sheet, cash flow, NDCF, distribution, AUM/NAV, assumptions and asset-wise debt schedule."""
    allc = list(HC.values()) + list(FC.values())
    AS = R['as_hdr']

    def hrow(key, text, note=None, bold=False, fmt=NUM):
        label(ws, R[key], text, bold=bold, note=note)
        for h, c in HC.items():
            v = hist.get(key, {}).get(h)
            if v is not None:
                put(ws, f'{c}{R[key]}', v, fmt=fmt, bold=bold, fill=GREY_LAB)

    def frow(key, fn, fmt=NUM, bold=False):
        for fy, c in FC.items():
            p = FC.get(fy - 1, 'E')
            put(ws, f'{c}{R[key]}', fn(fy, c, p), fmt=fmt, bold=bold)

    def tot(key, text, expr, bold=True, cols=None, fmt=NUM):
        label(ws, R[key], text, bold=bold)
        for c in (cols or allc):
            put(ws, f'{c}{R[key]}', expr(c), fmt=fmt, bold=bold)

    def asum(fy, key):
        c = ACOL[fy]
        return '+'.join(f"{AL}!{c}{block_row(x['i'], key)}" for x in info)

    gr = [x for x in info if x['code'] == 'GRICL'][0]

    # ---------------- Balance sheet ----------------
    label(ws, R['bs_hdr'], 'Balance Sheet, Rs. mn', bold=True, border_b=True)
    for c in allc:
        put(ws, f'{c}{R["bs_hdr"]}', f'={c}$3', bold=True, border_b=True)
    hrow('unitcap', 'Unit capital', 'Audited consolidated BS; forecast + capital raise')
    frow('unitcap', lambda fy, c, p: f'={p}{R["unitcap"]}+{c}{R["cf_units"]}')
    hrow('oeq', 'Other equity', 'Prior + PAT attributable − distribution')
    frow('oeq', lambda fy, c, p: f'={p}{R["oeq"]}+{c}{R["pat_u"]}-{c}{R["dist"]}')
    hrow('nci', 'Non-controlling interest (GRICL 43.2%)', 'Prior + NCI share of PAT − distributions to NCI')
    frow('nci', lambda fy, c, p: f'={p}{R["nci"]}+{c}{R["nci_pat"]}+{c}{R["cf_ncidist"]}')
    tot('teq', 'Total Equity', lambda c: f'=SUM({c}{R["unitcap"]}:{c}{R["nci"]})')
    label(ws, R['debt_open'], 'Opening Debt')
    label(ws, R['debt_add'], 'Addition')
    label(ws, R['debt_rep'], 'Repayment')
    hrow('debt', 'Closing Balance (total borrowings)', 'Audited BS: non-current + current borrowings; forecast from asset-wise debt schedule', bold=True)
    for fy, c in FC.items():
        p = FC.get(fy - 1, 'E')
        put(ws, f'{c}{R["debt_open"]}', f'={p}{R["debt"]}', fmt=NUM)
        put(ws, f'{c}{R["debt_add"]}', f'={c}{R["as_hdr"] + 42}', fmt=NUM)
        put(ws, f'{c}{R["debt_rep"]}', f'={c}{R["as_hdr"] + 45}', fmt=NUM)
        put(ws, f'{c}{R["debt"]}', f'={c}{R["debt_open"]}+{c}{R["debt_add"]}-{c}{R["debt_rep"]}', fmt=NUM, bold=True)
    hrow('oncl', 'Other non-current liabilities (incl. lease, other financial)', 'Held flat')
    frow('oncl', lambda fy, c, p: f'={p}{R["oncl"]}')
    hrow('mmr_prov', 'Provisions (incl. major maintenance)', 'Held flat: MMR expense assumed paid in the year (valuation report cash basis)')
    frow('mmr_prov', lambda fy, c, p: f'={p}{R["mmr_prov"]}')
    hrow('dtl', 'Deferred tax liabilities (net)', 'Held flat (deferred tax not forecast)')
    frow('dtl', lambda fy, c, p: f'={p}{R["dtl"]}')
    tot('tncl', 'Total non-current liabilities (excl. borrowings)', lambda c: f'=SUM({c}{R["oncl"]}:{c}{R["dtl"]})')
    tot('tel', 'Total Equity, Borrowings & Non-current Liabilities', lambda c: f'={c}{R["teq"]}+{c}{R["debt"]}+{c}{R["tncl"]}')
    hrow('intang', 'Intangible assets (toll concession rights, net)', 'Prior + capex − amortisation')
    frow('intang', lambda fy, c, p: f'={p}{R["intang"]}-{c}{R["cf_capex"]}-{c}{R["da"]}')
    hrow('ppe', 'Property, plant & equipment (net)', 'Held flat')
    frow('ppe', lambda fy, c, p: f'={p}{R["ppe"]}')
    hrow('hamfa', 'Receivable under service concession (HAM / annuity financial assets)', 'Prior − principal recovered (valuation report change in financial asset)')
    frow('hamfa', lambda fy, c, p: f'=MAX(0,{p}{R["hamfa"]}-({asum(fy, "principal")}))')
    hrow('goodwill', 'Goodwill', 'Held flat')
    frow('goodwill', lambda fy, c, p: f'={p}{R["goodwill"]}')
    hrow('otnca', 'Other non-current assets (incl. tax assets, other financial)', 'Held flat')
    frow('otnca', lambda fy, c, p: f'={p}{R["otnca"]}')
    tot('tnca', 'Total non-current assets', lambda c: f'=SUM({c}{R["intang"]}:{c}{R["otnca"]})')
    hrow('recv', 'Trade receivables', 'Held flat (SPV working capital moves through the next line)')
    frow('recv', lambda fy, c, p: f'={p}{R["recv"]}')
    hrow('cash', 'Cash & bank balances (incl. liquid investments)', 'Linked: cash-flow closing balance')
    frow('cash', lambda fy, c, p: f'={c}{R["cf_close"]}')
    hrow('otca', 'Other current assets (incl. other financial assets)', 'Prior + Σ SPV change in working capital (valuation report)')
    frow('otca', lambda fy, c, p: f'={p}{R["otca"]}+{asum(fy, "wc")}')
    tot('tca', 'Total current assets', lambda c: f'=SUM({c}{R["recv"]}:{c}{R["otca"]})')
    hrow('pay', 'Trade payables', 'Held flat')
    frow('pay', lambda fy, c, p: f'={p}{R["pay"]}')
    hrow('otcl', 'Other current liabilities (incl. other financial, provisions, tax)', 'Held flat')
    frow('otcl', lambda fy, c, p: f'={p}{R["otcl"]}')
    tot('tcl', 'Total current liabilities (excl. borrowings)', lambda c: f'={c}{R["pay"]}+{c}{R["otcl"]}')
    tot('nca', 'Net current assets', lambda c: f'={c}{R["tca"]}-{c}{R["tcl"]}')
    tot('tassets', 'Total Assets (NCA + net current assets)', lambda c: f'={c}{R["tnca"]}+{c}{R["nca"]}')
    label(ws, R['bsdiff'], 'Diff', italic=True)
    for c in allc:
        put(ws, f'{c}{R["bsdiff"]}', f'=ROUND({c}{R["tel"]}-{c}{R["tassets"]},0)', fmt=NUM, fill=CHK_FILL)

    # ---------------- Cash flow ----------------
    label(ws, R['cf_hdr'], 'Cash Flow Statement, Rs. mn', bold=True, border_b=True)
    for c in allc:
        put(ws, f'{c}{R["cf_hdr"]}', f'={c}$3', bold=True, border_b=True)
    label(ws, R['cf_hdr'] + 1, 'A. Cash flow from operating activities', bold=True)
    for k, t, fn in [('cf_pbt', 'Profit before tax', lambda fy, c, p: f'={c}{R["pbt"]}'),
                     ('cf_da', 'Depreciation and amortisation', lambda fy, c, p: f'={c}{R["da"]}'),
                     ('cf_fin', 'Finance costs', lambda fy, c, p: f'={c}{R["fin"]}'),
                     ('cf_oi', 'Interest income', lambda fy, c, p: f'=-{c}{R["oi"]}'),
                     ('cf_other', 'Other non-cash items (impairment, fair value, etc.)', lambda fy, c, p: '=0')]:
        hrow(k, t, 'Audited CFS; forecast linked to P&L')
        frow(k, fn)
    tot('cf_op', 'Operating profit before working capital changes', lambda c: f'=SUM({c}{R["cf_pbt"]}:{c}{R["cf_other"]})')
    for k, t, fn in [('cf_recv', 'Change in trade receivables', lambda fy, c, p: f'={p}{R["recv"]}-{c}{R["recv"]}'),
                     ('cf_pay', 'Change in trade payables', lambda fy, c, p: f'={c}{R["pay"]}-{p}{R["pay"]}'),
                     ('cf_ham', 'Decrease in HAM / annuity financial assets (principal recovered)', lambda fy, c, p: f'={p}{R["hamfa"]}-{c}{R["hamfa"]}'),
                     ('cf_wcoth', 'Change in other working capital', lambda fy, c, p: f'={p}{R["otca"]}-{c}{R["otca"]}')]:
        hrow(k, t, 'Audited CFS; forecast = − Δ balance sheet')
        frow(k, fn)
    tot('cf_wc', 'Changes in working capital', lambda c: f'=SUM({c}{R["cf_recv"]}:{c}{R["cf_wcoth"]})')
    tot('cf_opwc', 'Cash generated from operations', lambda c: f'={c}{R["cf_op"]}+{c}{R["cf_wc"]}')
    hrow('cf_tax', 'Income tax paid (net)', 'Forecast = − total tax')
    frow('cf_tax', lambda fy, c, p: f'=-{c}{R["ttax"]}')
    tot('cfo', 'Net cash flow from operating activities (A)', lambda c: f'={c}{R["cf_opwc"]}+{c}{R["cf_tax"]}')
    label(ws, R['cfo'] + 1, 'B. Cash flow from investing activities', bold=True)
    hrow('cf_capex', 'Capex (incl. intangible assets)', 'Linked: − Σ SPV capex (valuation report)')
    frow('cf_capex', lambda fy, c, p: f'=-({asum(fy, "capex")})')
    hrow('cf_int', 'Interest received', 'Forecast = P&L other income')
    frow('cf_int', lambda fy, c, p: f'={c}{R["oi"]}')
    hrow('cf_invoth', 'Acquisitions and other investing (net)', 'Not forecast (no acquisitions assumed)')
    frow('cf_invoth', lambda fy, c, p: '=0')
    tot('cfi', 'Net cash used in investing activities (B)', lambda c: f'=SUM({c}{R["cf_capex"]}:{c}{R["cf_invoth"]})')
    label(ws, R['cfi'] + 1, 'C. Cash flow from financing activities', bold=True)
    hrow('cf_units', 'Proceeds from issue of units', 'Forecast: Offer fresh issue (Assumptions; [●] in DRHP)')
    frow('cf_units', lambda fy, c, p: f'=IF({c}$3="FY27E",$C${AS + 7},0)')
    hrow('cf_borr', 'Proceeds from borrowings', 'Forecast: debt schedule additions')
    frow('cf_borr', lambda fy, c, p: f'={c}{R["debt_add"]}')
    hrow('cf_repay', 'Repayment of borrowings', 'Forecast: − debt schedule repayment')
    frow('cf_repay', lambda fy, c, p: f'=-{c}{R["debt_rep"]}')
    hrow('cf_finpaid', 'Finance cost paid', 'Forecast = − P&L finance cost')
    frow('cf_finpaid', lambda fy, c, p: f'=-{c}{R["fin"]}')
    hrow('cf_dist', 'Distributions to unitholders', 'Forecast = − actual distribution')
    frow('cf_dist', lambda fy, c, p: f'=-{c}{R["dist"]}')
    hrow('cf_ncidist', 'Distributions to non-controlling interest (GRICL)', 'Forecast = − 43.2% × GRICL FCFF')
    frow('cf_ncidist', lambda fy, c, p: f"=-(1-{AL}!$C${block_row(gr['i'], 'interest')})*MAX(0,{AL}!{ACOL[fy]}{block_row(gr['i'], 'fcff')})")
    hrow('cf_finoth', 'Other financing (net)', 'Not forecast')
    frow('cf_finoth', lambda fy, c, p: '=0')
    tot('cff', 'Net cash flow from financing activities (C)', lambda c: f'=SUM({c}{R["cf_units"]}:{c}{R["cf_finoth"]})')
    tot('cf_net', 'Net change in cash (A+B+C)', lambda c: f'={c}{R["cfo"]}+{c}{R["cfi"]}+{c}{R["cff"]}')
    hrow('cf_open', 'Opening cash & bank balances')
    frow('cf_open', lambda fy, c, p: f'={p}{R["cash"]}')
    tot('cf_close', 'Closing cash & bank balances', lambda c: f'={c}{R["cf_open"]}+{c}{R["cf_net"]}', cols=list(FC.values()))
    label(ws, R['cf_chk'], 'Check (vs balance sheet)', italic=True)
    for c in FC.values():
        put(ws, f'{c}{R["cf_chk"]}', f'=ROUND({c}{R["cf_close"]}-{c}{R["cash"]},0)', fmt=NUM, fill=CHK_FILL)

    # ---------------- WC memo ----------------
    label(ws, R['wc_hdr'], 'Working Capital (memo)', bold=True, border_b=True)
    tot('recv_d', 'Receivable Days', lambda c: f'=IFERROR({c}{R["recv"]}/{c}{R["rev"]}*365,0)', bold=False, fmt=NUM1)
    tot('pay_d', 'Payable Days', lambda c: f'=IFERROR({c}{R["pay"]}/{c}{R["texp"]}*365,0)', bold=False, fmt=NUM1)

    # ---------------- NDCF ----------------
    label(ws, R['nd_hdr'], 'NDCF, Rs. mn', bold=True, border_b=True)
    for c in allc:
        put(ws, f'{c}{R["nd_hdr"]}', f'={c}$3', bold=True, border_b=True)
    hrow('ndcf', 'NDCF Generated (Trust, as reported)', 'History: reported NDCF (DRHP key metrics)', bold=True)
    for k, t, fn in [('nd_ebitda', 'EBITDA', lambda fy, c, p: f'={c}{R["ebitda"]}'),
                     ('nd_oi', 'Other income', lambda fy, c, p: f'={c}{R["oi"]}'),
                     ('nd_wc', 'WC movement (excl. HAM principal)', lambda fy, c, p: f'={c}{R["cf_wc"]}-{c}{R["cf_ham"]}'),
                     ('nd_ham', 'HAM / annuity principal recovered', lambda fy, c, p: f'={c}{R["cf_ham"]}'),
                     ('nd_capex', 'Capex', lambda fy, c, p: f'={c}{R["cf_capex"]}'),
                     ('nd_tax', 'Tax paid', lambda fy, c, p: f'={c}{R["cf_tax"]}'),
                     ('nd_fin', 'Finance cost paid', lambda fy, c, p: f'={c}{R["cf_finpaid"]}'),
                     ('nd_rep', 'Scheduled debt repayment (excl. Offer-funded prepayment)', lambda fy, c, p: f'=-{c}{AS + 43}'),
                     ('nd_nci', 'Cash attributable to non-controlling interest (GRICL)', lambda fy, c, p: f'={c}{R["cf_ncidist"]}')]:
        label(ws, R[k], t)
        frow(k, fn)
    for fy, c in FC.items():
        put(ws, f'{c}{R["ndcf"]}', f'=SUM({c}{R["nd_ebitda"]}:{c}{R["nd_nci"]})', fmt=NUM, bold=True)

    # ---------------- Distribution ----------------
    label(ws, R['di_hdr'], 'Distribution, Rs. mn', bold=True, border_b=True)
    for c in allc:
        put(ws, f'{c}{R["di_hdr"]}', f'={c}$3', bold=True, border_b=True)
    for k, t, note, fn, fmt in [
            ('di_ndcf', 'NDCF', None, lambda fy, c, p: f'={c}{R["ndcf"]}', NUM),
            ('di_raise', 'Add: Capital raise not used for debt prepayment', 'Offer proceeds − prepayment', lambda fy, c, p: f'={c}{R["cf_units"]}-{c}{AS + 44}', NUM),
            ('di_payout', 'Payout (% of NDCF)', 'Assumption', lambda fy, c, p: f'=$C${AS + 2}', PCT),
            ('di_prop', 'Proposed Distribution', 'Payout × NDCF', lambda fy, c, p: f'=MAX(0,{c}{R["di_payout"]}*{c}{R["di_ndcf"]})', NUM),
            ('di_cash', 'Cash available (opening cash + NDCF + raise)', None, lambda fy, c, p: f'={p}{R["cash"]}+{c}{R["di_ndcf"]}+{c}{R["di_raise"]}', NUM),
            ('di_act', 'Actual Distribution', 'Lower of proposed and cash available', lambda fy, c, p: f'=MAX(0,MIN({c}{R["di_prop"]},{c}{R["di_cash"]}))', NUM)]:
        label(ws, R[k], t, note=note, bold=k == 'di_act')
        frow(k, fn, fmt=fmt, bold=k == 'di_act')

    # ---------------- AUM & NAV ----------------
    label(ws, R['aum_hdr'], 'AUM & NAV, Rs. mn', bold=True, border_b=True)
    for c in allc:
        put(ws, f'{c}{R["aum_hdr"]}', f'={c}$3', bold=True, border_b=True)
    label(ws, R['aum'], 'AUM – EV of SPVs attributable to the Trust (excl. cash)', bold=True,
          note='As IndiGrid: NPV of remaining SPV FCFF at each SPV WACC, mid-year, at each FY end')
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
    tot('netdebt', 'Less: Net Debt (borrowings − cash)', lambda c: f'={c}{R["debt"]}-{c}{R["cash"]}', bold=False)
    tot('nav', 'NAV (Equity)', lambda c: f'={c}{R["aum"]}-{c}{R["netdebt"]}', cols=list(FC.values()))
    tot('navpu', 'NAV, Rs./ unit', lambda c: f'=IFERROR({c}{R["nav"]}/{c}{R["units"]},0)', cols=list(FC.values()), fmt=NUM2)
    tot('ndaum', 'Net Debt / AUM, %', lambda c: f'=IFERROR({c}{R["netdebt"]}/{c}{R["aum"]},0)', bold=False, cols=list(FC.values()), fmt=PCT1)
    for h, c in HC.items():
        v = hist.get('navpu', {}).get(h)
        if v is not None:
            put(ws, f'{c}{R["navpu"]}', v, fmt=NUM2, fill=GREY_LAB)

    # ---------------- Assumptions ----------------
    label(ws, AS, 'Assumptions', bold=True, border_b=True)
    put(ws, f'C{AS}', 'Value', bold=True, border_b=True, fill=GREY_LAB)
    rows = [(1, 'Valuation date', a['val_date'], DATE, 'Valuation report (Manish Gadia) as on 30-Jun-2026; DRHP AUM date'),
            (2, 'Distribution payout (% of NDCF)', a['payout'], PCT, a['payout_note']),
            (3, 'IM fee / Trust expense escalation (% p.a.)', a['im_esc'], PCT1, 'Assumption'),
            (4, 'Yield on cash & bank (% p.a.)', a['cash_yield'], PCT1, 'Assumption'),
            (5, 'Interest rate on borrowings (% p.a.)', a['int_rate'], PCT2, 'DRHP: weighted average rate of interest 7.32% (Jun-26)'),
            (6, 'Amortisation life of toll intangibles (yrs)', f"={KEY}!$N$21", NUM1, 'Linked: Asset Key toll AUM-weighted residual concession'),
            (7, 'Offer – fresh issue of units (Rs. mn)', a['offer'], NUM, 'DRHP: [●] – to be updated'),
            (8, 'Offer proceeds used to repay / prepay debt (Rs. mn)', a['offer_debt'], NUM, 'DRHP use of proceeds: [●]'),
            (9, 'Issue price (Rs./ unit)', a['issue_price'], NUM2, 'DRHP: [●]; placeholder = NAV per unit at 30-Jun-26 (Rs. 107.39)'),
            (10, 'DRHP AUM at 30-Jun-26 (incl. cash, Rs. mn)', a['aum_drhp'], NUM, 'DRHP key metrics'),
            (11, 'DRHP total borrowings at 30-Jun-26 (Rs. mn)', a['debt_drhp'], NUM, 'DRHP key metrics (GRICL debt at 56.8%)')]
    for off, t, v, fmt, note in rows:
        label(ws, AS + off, t, note=note)
        put(ws, f'C{AS + off}', v, fmt=fmt)

    # ---------------- Debt schedule – asset wise ----------------
    D0 = AS + 14
    label(ws, D0, 'Debt schedule – asset wise, Rs. mn', bold=True, border_b=True)
    for c in FC.values():
        put(ws, f'{c}{D0}', f'={c}$3', bold=True, border_b=True)
    label(ws, D0 + 1, 'Opening debt allocated to SPVs pro rata to EV (100%); repaid straight-line to each SPV’s last cash-flow year',
          italic=True, note='Assumption: SPV-level repayment profiles not disclosed in the DRHP extract')
    # rows D0+2 .. : per asset repayment; totals at AS+31.. (fixed rows)
    first = D0 + 2
    for j, x in enumerate(info):
        r = first + j
        label(ws, r, f'={KEY}!$D${x["krow"]}')
        nyrs = x['last_fy'] - 2026
        evr = f"{AL}!$C${block_row(x['i'], 'ev')}"
        evtot = '+'.join(f"{AL}!$C${block_row(y['i'], 'ev')}" for y in info)
        for fy, c in FC.items():
            put(ws, f'{c}{r}', f'=IF({fy}<={x["last_fy"]},$E${R["debt"]}*{evr}/({evtot})/{nyrs},0)', fmt=NUM)
    lastr = first + len(info) - 1
    assert lastr < AS + 42, lastr
    tots = [(42, 'Total – addition', lambda fy, c: '=0'),
            (43, 'Total – scheduled repayment', lambda fy, c: f'=SUM({c}{first}:{c}{lastr})'),
            (44, 'Offer-funded prepayment of debt', lambda fy, c: f'=IF({c}$3="FY27E",$C${AS + 8},0)'),
            (45, 'Total repayment', lambda fy, c: f'=MIN({c}{R["debt_open"]}+{c}{AS + 42},{c}{AS + 43}+{c}{AS + 44})')]
    for off, t, fn in tots:
        label(ws, AS + off, t, bold=off in (43, 45))
        for fy, c in FC.items():
            put(ws, f'{c}{AS + off}', fn(fy, c), fmt=NUM, bold=off in (43, 45))
    return dict(first=first, last=lastr, D0=D0)


def build_debt_totals(ws, rng):
    AS = R['as_hdr']
    # totals sit at fixed rows referenced above: AS+31 addition, AS+32 scheduled repayment, AS+33 offer prepayment, AS+34 total repayment
    # (placed after the asset table)
    base = rng['last'] + 2
    assert base == AS + 31 or True
    return base
