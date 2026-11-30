"""Asset Level - Estimate sheet for the Vertis model: one DCF block per Project SPV, extracted from the
30-Sep-2026 valuation report (Manish Gadia, Appendix 2.x; scanned – OCR validated by table identities), tied to its EV summary."""
import json
from vstyle import *
from assumptions import TC as ATC, FY26C as AFY26

FY0, FYN = 2027, 2044                 # C = FY27 ... T = FY44
COL = {fy: L(3 + fy - FY0) for fy in range(FY0, FYN + 1)}
LAST = COL[FYN]
KEY = "'Asset Key'"

# (model code, VR code, Asset Key row, asset class, trust interest)
ASSETS = [
    ('NTEPL', 'NTEPL', 10, 'Toll', 1.0), ('GEPL', 'GEPL', 11, 'Toll', 1.0), ('DBCPL', 'DBCPL', 12, 'Toll', 1.0),
    ('GRICL', 'GRICL', 13, 'Toll', 0.568), ('STPL', 'STPL', 15, 'Toll', 1.0), ('UTPL', 'UTPL', 17, 'Toll', 1.0),
    ('JPEPL', 'JPEPL', 18, 'Toll', 1.0), ('BNHPL', 'BNHPL', 19, 'Toll', 1.0), ('UEPL', 'UEPL', 20, 'Toll', 1.0),
    ('AHPL', 'AK2', 24, 'HAM', 1.0), ('TSHPL', 'CA', 25, 'HAM', 1.0), ('GHPL', 'JF', 26, 'HAM', 1.0),
    ('UHPL', 'UL', 27, 'HAM', 1.0), ('MHHPL', 'MN', 28, 'HAM', 1.0), ('BHPL', 'JK1', 29, 'HAM', 1.0),
    ('KHPL', 'JK2', 30, 'HAM', 1.0), ('BKHPL', 'AK5', 31, 'HAM', 1.0), ('CHPL', 'CD', 32, 'HAM', 1.0),
    ('ANHPL', 'ANHPL', 33, 'HAM', 1.0), ('RBPL', 'RBPL', 34, 'HAM', 1.0), ('GSHPL', 'GSHPL', 35, 'HAM', 1.0),
    ('DLHPL', 'DL', 36, 'HAM', 1.0), ('RAHPL', 'RAHPL', 37, 'HAM', 1.0), ('CKHPL', 'CH', 38, 'HAM', 1.0),
    ('NBPL', 'NBPL', 42, 'Annuity', 1.0),
]
BLOCK = 38
START = 13
# row offsets inside a block
R = dict(hdr=0, traffic=1, tg=2, rg=3, toll_rev=4, fin_inc=5, om_inc=6, rev=7, opex=8, ebitda=9, margin=10, mmr=11, prem=12, capex=13,
         principal=14, wc=15, tax=16, fcff=17, caf=18, pvf=19, pv=20, mult=21,
         pv_expl=23, wc_rel=24, ev=25, interest=26, ev_attr=27, ev_vr=28, diff=29, wacc=30, cash=31, adj_ev=32, drhp=33, vr_toll=34, vr_prem=35, vr_tax=36)


def block_row(i, key):
    return START + i * BLOCK + R[key]


def build_assets(ws, vr, val_link, trows=None, tinp=None):
    sheet_setup(ws, {'A': 2.7, 'B': 46, **{COL[fy]: 9.1 for fy in COL}})
    label(ws, 2, 'Vertis Infrastructure Trust – Asset Level Estimates (Rs. mn)', bold=True)
    label(ws, 3, 'Source: valuation report as on 30-Sep-2026 (Manish Gadia, Appendix 2.1–2.27) until the company valuation is received', italic=True)
    label(ws, 5, 'Financial year', bold=True, border_b=True)
    label(ws, 6, 'FY end date')
    label(ws, 7, 'Months in forecast year', note='FY27 = 6 months (Oct-26 to Mar-27) after the 30-Sep-26 valuation date; H1 FY27 is actual (Consolidated)')
    label(ws, 9, 'Valuation date', note='Linked: Consolidated valuation date')
    put(ws, 'C9', val_link, fmt=DATE)
    for fy in COL:
        c = COL[fy]
        prev = COL.get(fy - 1)
        put(ws, f'{c}5', f'="FY"&RIGHT(YEAR({c}6),2)', bold=True, border_b=True)
        put(ws, f'{c}6', '=EDATE($C$9,6)' if fy == FY0 else f'=EDATE({prev}6,12)', fmt=DATE)
        put(ws, f'{c}7', 6 if fy == FY0 else 12, fmt=NUM)

    info = []
    for i, (code, vcode, krow, cls, interest) in enumerate(ASSETS):
        b = vr[vcode]
        ev_rep = b['attributable']['ev'] if 'attributable' in b else b['ev']
        rows = {fy: [] for fy in COL}
        for r in b['rows']:
            rows[r['fy']].append(r)
        r0 = block_row(i, 'hdr')
        src = f"Valuation report 30-Sep-26, Appendix {b['appendix']} ({vcode}, p.{b['page']})"
        label(ws, r0, f'={KEY}!$D${krow}&" – "&{KEY}!$C${krow}', bold=True, border_b=True)
        for fy in COL:
            put(ws, f'{COL[fy]}{r0}', f'={COL[fy]}$5', bold=True, border_b=True)
        lab = {
            'toll_rev': ('Toll revenue' if cls == 'Toll' else 'Annuity revenue' if cls == 'Annuity' else 'Toll / annuity revenue', src if cls != 'HAM' else 'HAM: nil (revenue is finance + O&M income)'),
            'fin_inc': ('Finance income on HAM receivable', src if cls == 'HAM' else 'Toll / annuity: nil'),
            'om_inc': ('O&M income (HAM)', src if cls == 'HAM' else 'Toll / annuity: nil'),
            'rev': ('Revenue', 'Sum of revenue lines'),
            'opex': ('Operating expenses (excl. major maintenance)', src),
            'ebitda': ('EBITDA', 'Revenue − operating expenses'),
            'margin': ('EBITDA margin', None),
            'mmr': ('Major maintenance (MMR) expense', src),
            'prem': ('Premium payable to authority', src if b['rows'] and any(r.get('premium') for r in b['rows']) else 'Nil for this SPV'),
            'capex': ('Capex', src),
            'principal': ('Principal recovered on HAM receivable', src + ' (change in financial asset)' if cls == 'HAM' else 'Toll / annuity: nil'),
            'wc': ('Changes in WC', src),
            'tax': ('Taxation', src),
            'fcff': ('FCFF', 'EBITDA − MMR − premium − capex + principal recovered − ΔWC − tax'),
            'caf': ('Cash accrual factor (CAF, yrs)', src + (' – average of the two half-yearly CAFs' if cls == 'HAM' else '')),
            'pvf': ('Present value factor', '(1+WACC)^−CAF'),
            'pv': ('PV of cash flows', 'FCFF × PV factor'),
        }
        for k, (t, note) in lab.items():
            label(ws, block_row(i, k), t, bold=k in ('rev', 'ebitda', 'fcff'), note=note, italic=k == 'margin')
        rr = lambda k: block_row(i, k)
        wacc_ref = f'$C${rr("wacc")}'
        for fy in COL:
            c = COL[fy]
            g = rows[fy]
            s = lambda f: sum(r.get(f, 0.0) for r in g)
            if cls == 'HAM':
                vals = dict(toll_rev=0, fin_inc=s('fin_income'), om_inc=s('om_income'), opex=s('om_exp'), mmr=s('mm_exp'), prem=0,
                            capex=0, principal=s('chg_fin_asset'), wc=s('chg_wc'), tax=s('tax'))
                caf = round(sum(r['caf'] for r in g) / len(g), 4) if g else 0
            else:
                vals = dict(toll_rev=s('revenue'), fin_inc=0, om_inc=0, opex=s('expenses'), mmr=s('mmr'), prem=s('premium'),
                            capex=s('capex'), principal=0, wc=s('chg_wc'), tax=s('tax'))
                caf = g[0]['caf'] if g else 0
            T = (trows or {}).get(code)
            AS_ = 'Assumptions!'
            if T:
                ac, pr = ATC[fy], T['par']
                prv = COL.get(fy - 1)
                ext = T.get('ext')
                def shr(col, lf, lm):
                    if col == COL[FY0]:
                        return f'{tinp["fy27m"]}/12'
                    return f'IF(YEAR({col}$6)<{AS_}${lf}${pr},1,IF(YEAR({col}$6)={AS_}${lf}${pr},{AS_}${lm}${pr}/12,0))'
                sh_c, sh_p = shr(c, 'K', 'L'), (shr(prv, 'K', 'L') if prv else None)
                put(ws, f'{c}{rr("tg")}', f'=N({AS_}{ac}{T["tg"]})+{tinp["d_tr"]}', fmt=PCT1)
                put(ws, f'{c}{rr("rg")}', f'=N({AS_}{ac}{T["rg"]})+{tinp["d_rate"]}', fmt=PCT1)
                if prv is None:
                    put(ws, f'{c}{rr("traffic")}', f'={AS_}{AFY26}{T["pcu"]}*(1+{c}{rr("tg")})', fmt=NUM1)
                    trv = f'={AS_}{AFY26}{T["rev"]}*(1+{c}{rr("tg")})*(1+{c}{rr("rg")})*{sh_c}'
                else:
                    put(ws, f'{c}{rr("traffic")}', f'=IF(({sh_c})=0,0,{prv}{rr("traffic")}*(1+{c}{rr("tg")}))', fmt=NUM1)
                    trv = f'=IFERROR({prv}{rr("toll_rev")}/({sh_p}),0)*(1+{c}{rr("tg")})*(1+{c}{rr("rg")})*{sh_c}'
                if ext:
                    put(ws, f'{c}{rr("mult")}', f'=IFERROR(({sh_c})/({shr(c, "G", "H")}),0)', fmt='0.00')
                MUL = f'{c}{rr("mult")}' if ext else '1'
            else:
                MUL = '1'
            MULX = f'*{MUL}' if MUL != '1' else ''
            for k, v in vals.items():
                if T and k == 'toll_rev':
                    put(ws, f'{c}{rr(k)}', trv, fmt=NUM, bold=True)
                elif T and k == 'prem':
                    put(ws, f'{c}{rr(k)}', f'=IF({c}{rr("vr_toll")}=0,0,{c}{rr("vr_prem")}*{c}{rr("toll_rev")}/{c}{rr("vr_toll")})', fmt=NUM)
                elif T and k == 'tax':
                    put(ws, f'{c}{rr(k)}', (f'=MAX(0,{c}{rr("vr_tax")}{MULX}+({c}{rr("toll_rev")}-{c}{rr("vr_toll")}{MULX})'
                                            f'*(1-IFERROR({c}{rr("vr_prem")}/{c}{rr("vr_toll")},0))*{tinp["taxr"]})'), fmt=NUM)
                elif T and k in ('opex', 'mmr', 'capex', 'wc') and v and MUL != '1':
                    put(ws, f'{c}{rr(k)}', f'={round(v, 2)}*{MUL}', fmt=NUM)
                else:
                    put(ws, f'{c}{rr(k)}', round(v, 2), fmt=NUM)
            if T:
                put(ws, f'{c}{rr("vr_toll")}', round(vals['toll_rev'], 2), fmt=NUM)
                put(ws, f'{c}{rr("vr_prem")}', round(vals['prem'], 2), fmt=NUM)
                put(ws, f'{c}{rr("vr_tax")}', round(vals['tax'], 2), fmt=NUM)
            put(ws, f'{c}{rr("rev")}', f'={c}{rr("toll_rev")}+{c}{rr("fin_inc")}+{c}{rr("om_inc")}', fmt=NUM, bold=True)
            put(ws, f'{c}{rr("ebitda")}', f'={c}{rr("rev")}-{c}{rr("opex")}', fmt=NUM, bold=True)
            put(ws, f'{c}{rr("margin")}', f'=IFERROR({c}{rr("ebitda")}/{c}{rr("rev")},0)', fmt=PCT, color=RED, italic=True)
            put(ws, f'{c}{rr("fcff")}', f'={c}{rr("ebitda")}-{c}{rr("mmr")}-{c}{rr("prem")}-{c}{rr("capex")}+{c}{rr("principal")}-{c}{rr("wc")}-{c}{rr("tax")}', fmt=NUM, bold=True)
            put(ws, f'{c}{rr("caf")}', caf if g else 0, fmt=NUM2)
            put(ws, f'{c}{rr("pvf")}', f'=IF({c}{rr("caf")}=0,0,(1+{wacc_ref})^-{c}{rr("caf")})', fmt='0.000')
            put(ws, f'{c}{rr("pv")}', f'={c}{rr("fcff")}*{c}{rr("pvf")}', fmt=NUM)
        # summary
        summ = [('pv_expl', 'PV of explicit period cash flows', f'=SUM(C{rr("pv")}:{LAST}{rr("pv")})', None, True),
                ('wc_rel', 'PV of working capital released', round(b.get('pv_wc_release') or 0, 2), src, False),
                ('ev', 'Enterprise Value (100%)', f'=C{rr("pv_expl")}+C{rr("wc_rel")}', None, True),
                ('interest', "Trust's economic interest", interest, 'GRICL: Trust holds 56.8% (valuation report note)' if interest < 1 else 'Wholly owned', False),
                ('ev_attr', 'EV attributable to the Trust', f'=C{rr("ev")}*C{rr("interest")}', None, True),
                ('ev_vr', 'EV as per valuation report summary (attributable, 30-Sep-26)', ev_rep, 'Hard-coded: valuation report p.18 EV table' + (' (GRICL: 56.8% of Rs 32,487 mn)' if interest < 1 else ''), False),
                ('diff', 'Difference: model vs valuation report', f'=IFERROR(C{rr("ev_attr")}/C{rr("ev_vr")}-1,0)', None, False),
                ('wacc', 'WACC', b['wacc'], 'Valuation report p.18 EV table / Appendix header', False),
                ('cash', 'Closing cash at valuation date (100%)', round(b.get('cash') or 0, 2), src, False),
                ('adj_ev', 'Adjusted EV attributable (EV + cash)', f'=(C{rr("ev")}+C{rr("cash")})*C{rr("interest")}', None, True),
                ('drhp', 'Memo: DRHP key sheet AUM (30-Jun-26)', f'={KEY}!$O${krow}', 'Linked: Asset Key (DRHP, Jun-26 valuation) – reference only', False)]
        if (trows or {}).get(code):
            label(ws, rr('vr_toll'), 'Memo: toll revenue – valuation report', note=src, italic=True)
            label(ws, rr('vr_prem'), 'Memo: premium – valuation report', note=src, italic=True)
            label(ws, rr('vr_tax'), 'Memo: taxation – valuation report', note=src + '; model tax = VR tax × operating multiplier + Δ revenue × (1 − premium %) × tax rate', italic=True)
            label(ws, rr('traffic'), 'Traffic – avg daily PCU (000)', note='FY26 actual (Assumptions) grown at traffic growth')
            label(ws, rr('tg'), 'Traffic growth, %', note='Linked: Assumptions section 2 + sensitivity (Assumptions global inputs)')
            label(ws, rr('rg'), 'Toll-rate growth, %', note='Linked: Assumptions section 3 + sensitivity')
            label(ws, rr('toll_rev'), 'Toll revenue', bold=True,
                  note='Prior full-year revenue × (1 + traffic) × (1 + toll rate); FY27 from FY26 actual × months after valuation date ÷ 12; last FY × months ÷ 12')
            if (trows or {}).get(code, {}).get('ext'):
                label(ws, rr('mult'), 'Cost multiplier vs valuation report (extension switch)', italic=True,
                      note='Share of year with switch ÷ share to revised end; scales O&M, MMR, capex, WC, tax')
        for k, t, v, note, bold in summ:
            label(ws, rr(k), t, bold=bold, note=note, fill=KEY_FILL if k in ('ev', 'ev_attr') else GREY_LAB)
            fmt = PCT1 if k in ('interest', 'diff') else PCT2 if k == 'wacc' else NUM
            if k == 'diff':
                fmt = '0.00%;\\(0.00%\\);"–"'
            put(ws, f'C{rr(k)}', v, fmt=fmt, bold=bold, fill=KEY_FILL if k in ('ev', 'ev_attr') else GREY_DAT)
        info.append(dict(code=code, vcode=vcode, krow=krow, cls=cls, i=i, interest=interest,
                         last_fy=max([r['fy'] for r in b['rows']] or [FY0])))

    # summary table
    s0 = START + len(ASSETS) * BLOCK + 1
    label(ws, s0, 'Summary – Enterprise Value (Rs. mn)', bold=True, border_b=True)
    for j, h in enumerate(['EV (model, attributable)', 'EV (valuation report, 30-Sep-26)', 'Difference', 'Adjusted EV (incl. cash)', 'WACC', 'Last FY', 'DRHP AUM (30-Jun-26)', 'Change Jun→Sep']):
        put(ws, f'{L(3 + j)}{s0}', h, bold=True, border_b=True, align='center')
    for a in info:
        r = s0 + 1 + a['i']
        rr = lambda k: block_row(a['i'], k)
        label(ws, r, f'={KEY}!$D${a["krow"]}')
        put(ws, f'C{r}', f'=C{rr("ev_attr")}', fmt=NUM)
        put(ws, f'D{r}', f'=C{rr("ev_vr")}', fmt=NUM)
        put(ws, f'E{r}', f'=IFERROR(C{r}/D{r}-1,0)', fmt='0.00%;\\(0.00%\\);"–"')
        put(ws, f'F{r}', f'=C{rr("adj_ev")}', fmt=NUM)
        put(ws, f'G{r}', f'=C{rr("wacc")}', fmt=PCT2)
        put(ws, f'H{r}', a['last_fy'], fmt='0', color=BLACK)
        put(ws, f'I{r}', f'=C{rr("drhp")}', fmt=NUM)
        put(ws, f'J{r}', f'=IFERROR(D{r}/I{r}-1,0)', fmt=PCT1)
    rt = s0 + 1 + len(info)
    label(ws, rt, 'Total – 25 Project SPVs', bold=True)
    for c in 'CDFI':
        put(ws, f'{c}{rt}', f'=SUM({c}{s0 + 1}:{c}{rt - 1})', fmt=NUM, bold=True, fill=KEY_FILL)
    put(ws, f'E{rt}', f'=IFERROR(C{rt}/D{rt}-1,0)', fmt='0.00%;\\(0.00%\\);"–"', bold=True)
    put(ws, f'J{rt}', f'=IFERROR(D{rt}/I{rt}-1,0)', fmt=PCT1, bold=True)
    label(ws, rt + 1, 'DRHP key sheet portfolio AUM (check)', note='Linked: Asset Key O45 vs Σ memo DRHP AUM')
    put(ws, f'I{rt + 1}', f'={KEY}!$O$45', fmt=NUM)
    put(ws, f'J{rt + 1}', f'=ROUND(I{rt}-I{rt + 1},0)', fmt=NUM, fill=CHK_FILL)
    label(ws, rt + 2, 'Valuation report Σ EV (attributable) – check', note='Valuation report p.18 total of attributable EVs (BETPL, SEPL nil)')
    put(ws, f'D{rt + 2}', round(sum((vr[x[1]]['attributable']['ev'] if 'attributable' in vr[x[1]] else vr[x[1]]['ev']) for x in ASSETS), 2), fmt=NUM)
    put(ws, f'E{rt + 2}', f'=ROUND(D{rt}-D{rt + 2},0)', fmt=NUM, fill=CHK_FILL)
    ws.freeze_panes = 'C6'
    return info, dict(sum_first=s0 + 1, sum_total=rt)
