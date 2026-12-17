"""Add project/equity IRR blocks to every port sheet of JSW_Infra_2.xlsx and extend the SOTP sheet.

Works directly on the unzipped OOXML (openpyxl would drop the model's ~100 charts).
Usage: python3 build_model_irr.py <unzipped_dir>
"""
import re, sys, os
from xml.sax.saxutils import escape

D = sys.argv[1]
WS = os.path.join(D, 'xl', 'worksheets')

def cidx(col):
    n = 0
    for ch in col: n = n * 26 + ord(ch) - 64
    return n

def cl(n):
    s = ''
    while n: n, r = divmod(n - 1, 26); s = chr(65 + r) + s
    return s

# ---------------------------------------------------------------- styles: add blue-integer and green-% xfs
sty = open(os.path.join(D, 'xl', 'styles.xml')).read()
m = re.search(r'(<cellXfs count=")(\d+)(">)(.*?)(</cellXfs>)', sty, re.S)
xfs = re.findall(r'<xf [^>]*?(?:/>|>.*?</xf>)', m.group(4), re.S)
n0 = len(xfs)
blue_int = xfs[1647].replace('fontId="148"', 'fontId="146"')
green_pct = xfs[1642].replace(re.search(r'fontId="\d+"', xfs[1642]).group(0), re.search(r'fontId="\d+"', xfs[1454]).group(0))
new_xfs = m.group(4) + blue_int + green_pct
sty = sty[:m.start()] + m.group(1) + str(n0 + 2) + m.group(3) + new_xfs + m.group(5) + sty[m.end():]
open(os.path.join(D, 'xl', 'styles.xml'), 'w').write(sty)
S = dict(title=1633, lab=1637, bold=1651, yrtxt=1655, yrnum=1647, num=1639, numb=1641, vol=1640, pct=1642, pctb=1643,
         in_num=1320, in_pct=1645, in_int=n0, link=1454, link_pct=n0 + 1, hdr=1472, unit=1530, txt=1649)

def c_num(ref, v, s): return f'<c r="{ref}" s="{s}"><v>{v}</v></c>'
def c_f(ref, f, s): return f'<c r="{ref}" s="{s}"><f>{escape(f)}</f></c>'
def c_t(ref, t, s): return f'<c r="{ref}" s="{s}" t="inlineStr"><is><t xml:space="preserve">{escape(t)}</t></is></c>'
def c_ft(ref, f, s): return f'<c r="{ref}" s="{s}" t="str"><f>{escape(f)}</f></c>'

FC, LC = 3, 52            # block years in C..AZ = FY14..FY63
Y0 = 2014
NOTE = 54                 # column BB for notes
YR = lambda c: Y0 + c - FC
LASTC = cl(LC)

TEMPLATE = dict(yr=302, share=303, vol=304, rev=310, ebitda=312, capex=315, tax=319, hist=True)
COMPACT = dict(yr=6, share=7, vol=8, rev=14, ebitda=16, capex=19, tax=23, hist=False)
KCT2 = dict(yr=342, share=343, vol=344, rev=350, ebitda=352, capex=355, tax=359, hist=False)

CH = "(9964.9+45)*{s}L23/('Ennore Coal'!L23+'Ennore Bulk'!L23+'Mangalore Coal'!L23)"
ASSETS = [
 # sheet, layout, first FY, debt %, renewal yrs, growth, inv{fy:(value or formula, note)}, gap{fy:(v,note)}, label
 ('Jaigarh', TEMPLATE, 2018, 0.714, 0, 0, {2017: (20606.4, 'FY18 opening book net block+CWIP (FY18 close 26,076.6 – capex 6,488.2 + dep 1,018.0); Phase I cost not public. D:E 2.5:1 per CARE Jan-20 p.3')}, {}, 'Jaigarh'),
 ('Dharmtar', TEMPLATE, 2018, 0.70, 0, 0, {2017: (3063.8, 'FY18 opening book fixed assets (3,146.9 – 237.9 + 154.8); transfer value from Dolvi not public')}, {}, 'Dharamtar'),
 ('Goa', TEMPLATE, 2020, 0.70, 20, 0.03, {2019: (4050.9, 'FY20 opening book fixed assets (3,636.4 – 19.5 + 434.0); FY18-19 rows copy Standalone. Licence 11-Apr-1999 (Prospectus p.216)')}, {}, 'South West Port'),
 ('Paradip Iron', TEMPLATE, 2019, 0.75, 0, 0, {2018: (2284.2, 'Pre-FY19 spend = FY19 CWIP+net block 4,593.8 – FY19 capex 2,310.8 + dep 1.1; ties to Rs 719 cr cost, D:E 3:1 (CARE Jan-20 p.3)')}, {}, 'Paradip Iron Ore'),
 ('Paradip Coal', TEMPLATE, 2019, 0.70, 0, 0, {2018: (638.8, 'Pre-FY19 spend = FY19 CWIP 2,637.4 – FY19 capex 1,998.7; project cost Rs 1,255 cr (CARE Jan-20 p.3)')}, {}, 'Paradip East Quay Coal'),
 ('Ennore Coal', TEMPLATE, 2022, 0.70, 0, 0, {2021: ('=' + CH.format(s=''), "Chettinad deal EV Rs 9,964.9 mn + Rs 45 mn (Prospectus p.244/408), split by FY23 EBITDA; funded Rs 700 cr debt / 300 cr equity (CARE Jan-21 p.1)")}, {}, 'Ennore Coal'),
 ('Ennore Bulk', TEMPLATE, 2023, 0.70, 0, 0, {2021: ('=' + CH.format(s=''), 'Share of Chettinad deal EV by FY23 EBITDA (see Ennore Coal)')}, {}, 'Ennore Bulk'),
 ('Mangalore Coal', TEMPLATE, 2022, 0.70, 0, 0, {2021: ('=' + CH.format(s=''), 'Share of Chettinad deal EV by FY23 EBITDA (see Ennore Coal)')}, {}, 'Mangalore Coal'),
 ('Mangalore Container', TEMPLATE, 2023, 0.70, 0, 0, {2022: (2101.5, 'FY23 opening book fixed assets (2,047.1 – 63.8 + 118.1); planned capex Rs 152 cr (CARE Jan-21 p.4)')}, {}, 'Mangalore Container'),
 ('PNP', TEMPLATE, 2025, 0.0, 20, 0.03, {2024: (5920.5, 'Implied 100% EV: 2 x Rs 270 cr for 50%+1 + Rs 52.05 cr debt (AR FY24 Note 46.2); funded from internal accruals (CARE Dec-23). Licence 1-Oct-1999, 30 yrs (AR FY24 p.131)')}, {}, 'PNP'),
 ('Fujairah', TEMPLATE, 2025, 0.65, 0, 0, {2024: (15620, 'Acquisition EV USD 187 mn = Rs 1,562 cr, funded 65:35 debt:equity (BSE 3-Nov-23 p.2; CARE Feb-24 p.3). History in USD x FX row')}, {}, 'Fujairah'),
 ('Tuticorin', TEMPLATE, 2025, 0.70, 0, 0, {}, {2027: (4875, 'Gap to stated cost Rs 600 cr (AR FY25 p.149) vs Rs 1,125 mn in model')}, 'Tuticorin'),
 ('JNPT Liquid', TEMPLATE, 2025, 0.70, 0, 0, {}, {2027: (351, 'Gap to stated Rs 100 cr (AR FY25 p.149); completed Feb-26 within budget')}, 'JNPA Liquid'),
 ('Jatadhar', TEMPLATE, 2024, 0.70, 0, 0, {}, {2027: (2220, 'Gap to stated Rs 3,050 cr (Q1FY27 pres. p.21)'), 2028: (2289, '')}, 'Jatadhar'),
 ('Keni', TEMPLATE, 2024, 0.70, 0, 0, {}, {2031: (1806, 'Gap to stated Rs 4,119 cr (Q1FY27 pres. p.21)')}, 'Keni'),
 ('Murbe', TEMPLATE, 2024, 0.70, 0, 0, {}, {2028: (5207, 'Gap to Rs 42,590 mn (Assumptions!M1638; news Oct-24)'), 2029: (5207, '')}, 'Murbe'),
 ('Kolkata', TEMPLATE, 2026, 0.70, 0, 0, {}, {2028: (2063, 'Gap to stated Rs 740 cr for NSD berths 7-8 (Q1FY27 pres. p.19)')}, 'Kolkata KCT'),
 ('Kolkata#2', KCT2, 2027, 0.70, 0, 0, {}, {}, 'Kolkata KCT2'),
 ('Slurry Pipeline', COMPACT, 2027, 0.70, 0, 0, {2025: (16170, 'Bought from JSW Utkal Steel for Rs 1,617 cr, BTA 25-Mar-25 (AR FY25); total project Rs 4,000 cr')}, {}, 'Slurry Pipeline'),
 ('Oman', COMPACT, 2027, 0.70, 0, 0, {}, {2028: (4260, 'Gap to USD 419 mn at Rs 88 (NSE 17-Nov-25 p.2-4)'), 2029: (4260, '')}, 'Oman'),
 ('Ramayapatnam', TEMPLATE, 2027, 0.79, 0, 0, {}, {}, 'Ramayapatnam'),
]

wb = open(os.path.join(D, 'xl', 'workbook.xml')).read()
rels = open(os.path.join(D, 'xl', '_rels', 'workbook.xml.rels')).read()
rid = {a: b for a, b in re.findall(r'Id="([^"]+)"[^>]*Target="([^"]+)"', rels)}
rid.update({b: a for a, b in re.findall(r'Target="([^"]+)"[^>]*Id="([^"]+)"', rels)})
sheetfile = {n: os.path.join(D, 'xl', rid[i]) for n, i in re.findall(r'<sheet [^>]*name="([^"]+)"[^>]*r:id="([^"]+)"', wb)}

anchor = {}        # sheet label -> (sheet name, R0)
pending = {}       # sheet file -> list of row xml
r0_used = {}

for sh, L, first, dpct, ren, g, inv, gap, label in ASSETS:
    name = sh.split('#')[0]
    path = sheetfile[name]
    x = open(path).read()
    hidden = set()
    for a_, b_, t_ in re.findall(r'<col min="(\d+)" max="(\d+)"([^>]*)/>', x):
        if 'hidden="1"' in t_: hidden.update(range(int(a_), int(b_) + 1))
    fv = 3
    while fv in hidden: fv += 1
    VC = cl(fv); NC = cl(fv + 1)
    first_flow = min([first] + list(inv.keys()) + list(gap.keys()))
    Y0 = first_flow - (fv - 3)
    LC = 3 + (2063 - Y0)
    LASTC = cl(LC)
    NOTE = LC + 2
    maxr = max(int(v) for v in re.findall(r'<row r="(\d+)"', x))
    R0 = max(maxr, r0_used.get(name, 0)) + 4
    q = lambda c: f"'{name}'!" if ' ' in name else f"{name}!"
    rows = {}
    def put(r, xml): rows.setdefault(r, []).append(xml)
    yr, share = L['yr'], L['share']
    A = lambda k: R0 + k
    # ---- title and inputs
    put(A(0), c_t(f'B{A(0)}', f'Project and equity IRR – {label}, inception to concession end (Rs mn)', S['title']))
    put(A(1), c_t(f'B{A(1)}', 'Inputs (blue = input)', S['bold']))
    inputs = [
        (2, 'First fiscal year of JSW cash flows (actuals before this are ignored)', first, S['in_int']),
        (3, 'Debt share of funding requirement, %', dpct, S['in_pct']),
        (4, 'Interest rate on project debt, %', 0.085, S['in_pct']),
        (5, 'Debt repayment period, years', 12, S['in_int']),
    ]
    for k, lab, v, st in inputs:
        put(A(k), c_t(f'B{A(k)}', lab, S['lab'])); put(A(k), c_num(f'{VC}{A(k)}', v, st))
    put(A(6), c_t(f'B{A(6)}', 'Tax rate for interest shield, %', S['lab'])); put(A(6), c_f(f'{VC}{A(6)}', 'DCF!$H$82', S['link_pct']))
    put(A(7), c_t(f'B{A(7)}', 'Concession end, FY (last year with share of year > 0 in DCF block)', S['lab']))
    put(A(7), c_f(f'{VC}{A(7)}', f'SUMPRODUCT(MAX(($C${share}:$BZ${share}>0)*$C${yr}:$BZ${yr}))', S['yrnum']))
    put(A(8), c_t(f'B{A(8)}', 'Licence renewal after concession end, years (base case)', S['lab'])); put(A(8), c_num(f'{VC}{A(8)}', ren, S['in_int']))
    put(A(9), c_t(f'B{A(9)}', 'FCFF growth during renewal, %', S['lab'])); put(A(9), c_num(f'{VC}{A(9)}', g, S['in_pct']))
    # ---- timeline headers
    T = A(12)
    put(T, c_t(f'B{T}', 'Fiscal year', S['bold']))
    put(T + 1, c_t(f'B{T+1}', 'Year ending March', S['lab']))
    put(T + 2, c_t(f'B{T+2}', 'A = actual (company filings), E = model forecast', S['lab']))
    put(T + 3, c_t(f'B{T+3}', 'Helper: column in P&L history (row 2)', S['lab']))
    put(T + 4, c_t(f'B{T+4}', 'Helper: column in cash-flow history (row 120)', S['lab']))
    put(T + 5, c_t(f'B{T+5}', f'Helper: column in DCF block (row {yr})', S['lab']))
    fx = (name == 'Fujairah')
    put(T + 6, c_t(f'B{T+6}', 'FX, Rs/USD (history in USD mn)' if fx else 'FX multiplier for history (1 = Rs mn)', S['lab']))
    R = dict(vol=T + 7, real=T + 8, rev=T + 9, ebitda=T + 10, margin=T + 11, tax=T + 12, wc=T + 13, ocf=T + 14, capex=T + 15,
             inv=T + 16, gap=T + 17, ren=T + 18, fcff=T + 19, cum=T + 20, pirr=T + 21,
             eqh=T + 23, dd=T + 24, op=T + 25, rep=T + 26, cl=T + 27, intr=T + 28, fcfe=T + 29, cume=T + 30, eirr=T + 31)
    labels = dict(vol='Volumes, MT', real='Realisation, Rs/t', rev='Revenue', ebitda='EBITDA', margin='EBITDA margin, %',
                  tax='Taxes (actual paid; forecast tax on EBIT)', wc='Working capital and other (reconciles to reported CFO)',
                  ocf='Operating cash flow', capex='Capex incl. intangibles, net of disposals',
                  inv='Original investment / acquisition / pre-history capex (input)', gap='Capex gap to company-stated cost (input)',
                  ren='Licence renewal FCFF (base case)', fcff='FCFF', cum='Cumulative FCFF', pirr='Project IRR',
                  eqh='Equity cash flows', dd='Debt drawdown (debt share x funding need)', op='Opening debt',
                  rep='Repayment (straight line over repayment period)', cl='Closing debt', intr='Interest',
                  fcfe='FCFE (FCFF + drawdown – repayment – post-tax interest)', cume='Cumulative FCFE', eirr='Equity IRR')
    for k, r in R.items():
        st = S['bold'] if k in ('rev', 'ebitda', 'fcff', 'pirr', 'eqh', 'fcfe', 'eirr', 'ocf') else S['lab']
        put(r, c_t(f'B{r}', labels[k], st))
    for c in range(FC, LC + 1):
        C = cl(c); y = YR(c); P = cl(c - 1)
        put(T, c_t(f'{C}{T}', f'FY{str(y)[2:]}', S['yrtxt']))
        put(T + 1, c_num(f'{C}{T+1}', y, S['yrnum']))
        put(T + 2, c_ft(f'{C}{T+2}', f'IF({C}${T+1}>2026,"E",IF({C}${T+1}>=${VC}${A(2)},"A",""))', S['yrnum']))
        put(T + 3, c_f(f'{C}{T+3}', f'IFERROR(MATCH("FY"&RIGHT({C}${T+1},2),$C$2:$BZ$2,0),0)', S['yrnum']))
        put(T + 4, c_f(f'{C}{T+4}', f'IFERROR(MATCH("FY"&RIGHT({C}${T+1},2),$C$120:$BZ$120,0),0)', S['yrnum']))
        put(T + 5, c_f(f'{C}{T+5}', f'IFERROR(MATCH({C}${T+1},$C${yr}:$BZ${yr},0),0)', S['yrnum']))
        if fx:
            put(T + 6, c_num(f'{C}{T+6}', {2024: 83.0, 2025: 84.6, 2026: 87.5}.get(y, 1), S['in_num'] if y in (2024, 2025, 2026) else S['num']))
        else:
            put(T + 6, c_num(f'{C}{T+6}', 1, S['num']))
        a, e = f'{C}${T+2}="A"', f'{C}${T+2}="E"'
        ip, ic, idc, fxr = f'{C}${T+3}', f'{C}${T+4}', f'{C}${T+5}', f'{C}${T+6}'
        H = lambda row, idx: f'IF({idx}>0,N(INDEX($C${row}:$BZ${row},{idx})),0)'
        put(R['vol'], c_f(f'{C}{R["vol"]}', f'IF({C}${T+2}="",0,{H(L["vol"], idc)})', S['vol']))
        put(R['real'], c_f(f'{C}{R["real"]}', f'IFERROR({C}{R["rev"]}/{C}{R["vol"]},0)', S['num']))
        if L['hist']:
            put(R['rev'], c_f(f'{C}{R["rev"]}', f'IF({a},{H(16, ip)}*{fxr},IF({e},{H(L["rev"], idc)},0))', S['numb']))
            put(R['ebitda'], c_f(f'{C}{R["ebitda"]}', f'IF({a},{H(23, ip)}*{fxr},IF({e},{H(L["ebitda"], idc)},0))', S['numb']))
            put(R['tax'], c_f(f'{C}{R["tax"]}', f'IF({a},{H(140, ic)}*{fxr},IF({e},-{H(L["tax"], idc)},0))', S['num']))
            put(R['wc'], c_f(f'{C}{R["wc"]}', f'IF({a},{H(141, ic)}*{fxr}-{C}{R["ebitda"]}-{C}{R["tax"]},0)', S['num']))
            put(R['capex'], c_f(f'{C}{R["capex"]}', f'IF({a},({H(147, ic)}+{H(143, ic)})*{fxr},IF({e},-{H(L["capex"], idc)},0))', S['num']))
        else:
            put(R['rev'], c_f(f'{C}{R["rev"]}', f'IF({e},{H(L["rev"], idc)},0)', S['numb']))
            put(R['ebitda'], c_f(f'{C}{R["ebitda"]}', f'IF({e},{H(L["ebitda"], idc)},0)', S['numb']))
            put(R['tax'], c_f(f'{C}{R["tax"]}', f'IF({e},-{H(L["tax"], idc)},0)', S['num']))
            put(R['wc'], c_num(f'{C}{R["wc"]}', 0, S['num']))
            put(R['capex'], c_f(f'{C}{R["capex"]}', f'IF({e},-{H(L["capex"], idc)},0)', S['num']))
        put(R['margin'], c_f(f'{C}{R["margin"]}', f'IFERROR({C}{R["ebitda"]}/{C}{R["rev"]},0)', S['pct']))
        put(R['ocf'], c_f(f'{C}{R["ocf"]}', f'{C}{R["ebitda"]}+{C}{R["tax"]}+{C}{R["wc"]}', S['numb']))
        # inputs
        if y in inv:
            v, note = inv[y]
            if isinstance(v, str):
                put(R['inv'], c_f(f'{C}{R["inv"]}', '-' + v[1:].replace('{s}', ''), S['in_num']))
            else:
                put(R['inv'], c_num(f'{C}{R["inv"]}', -v, S['in_num']))
        else:
            put(R['inv'], c_num(f'{C}{R["inv"]}', 0, S['in_num']))
        put(R['gap'], c_num(f'{C}{R["gap"]}', -gap[y][0] if y in gap else 0, S['in_num']))
        base = (f'INDEX($C${R["ocf"]}:${LASTC}${R["ocf"]},MATCH(${VC}${A(7)},$C${T+1}:${LASTC}${T+1},0))'
                f'+INDEX($C${R["capex"]}:${LASTC}${R["capex"]},MATCH(${VC}${A(7)},$C${T+1}:${LASTC}${T+1},0))')
        put(R['ren'], c_f(f'{C}{R["ren"]}', f'IF(AND(${VC}${A(8)}>0,{C}${T+1}>${VC}${A(7)},{C}${T+1}<=${VC}${A(7)}+${VC}${A(8)}),IFERROR(({base})*(1+${VC}${A(9)})^({C}${T+1}-${VC}${A(7)}),0),0)', S['num']))
        put(R['fcff'], c_f(f'{C}{R["fcff"]}', f'{C}{R["ocf"]}+{C}{R["capex"]}+{C}{R["inv"]}+{C}{R["gap"]}+{C}{R["ren"]}', S['numb']))
        put(R['cum'], c_f(f'{C}{R["cum"]}', (f'{P}{R["cum"]}+' if c > FC else '') + f'{C}{R["fcff"]}', S['num']))
        # equity
        put(R['dd'], c_f(f'{C}{R["dd"]}', f'IF({C}{R["fcff"]}<0,-{C}{R["fcff"]}*${VC}${A(3)},0)', S['num']))
        put(R['op'], c_f(f'{C}{R["op"]}', f'{P}{R["cl"]}', S['num']) if c > FC else c_num(f'{C}{R["op"]}', 0, S['num']))
        put(R['rep'], c_f(f'{C}{R["rep"]}', f'IF({C}{R["fcff"]}>=0,MIN({C}{R["op"]},SUM($C{R["dd"]}:{C}{R["dd"]})/${VC}${A(5)}),0)', S['num']))
        put(R['cl'], c_f(f'{C}{R["cl"]}', f'{C}{R["op"]}+{C}{R["dd"]}-{C}{R["rep"]}', S['num']))
        put(R['intr'], c_f(f'{C}{R["intr"]}', f'{C}{R["op"]}*${VC}${A(4)}', S['num']))
        put(R['fcfe'], c_f(f'{C}{R["fcfe"]}', f'{C}{R["fcff"]}+{C}{R["dd"]}-{C}{R["rep"]}-{C}{R["intr"]}*(1-${VC}${A(6)})', S['numb']))
        put(R['cume'], c_f(f'{C}{R["cume"]}', (f'{P}{R["cume"]}+' if c > FC else '') + f'{C}{R["fcfe"]}', S['num']))
    put(R['pirr'], c_f(f'{VC}{R["pirr"]}', f'IFERROR(IRR(C{R["fcff"]}:{LASTC}{R["fcff"]},0.05),"n.m.")', S['pctb']))
    put(R['eirr'], c_f(f'{VC}{R["eirr"]}', f'IFERROR(IRR(C{R["fcfe"]}:{LASTC}{R["fcfe"]},0.05),"n.m.")', S['pctb']))
    put(R['pirr'], c_t(f'{NC}{R["pirr"]}', 'Unlevered, post-tax, nominal; whole row to FY63 (zeros outside the asset life do not change the IRR). Renewal years shown as FCFF only', S['lab']))
    put(R['eirr'], c_t(f'{NC}{R["eirr"]}', 'Illustrative project-level debt on the inputs above; not the actual subsidiary debt', S['lab']))
    # notes for inputs
    for y, (v, note) in list(inv.items()) + list(gap.items()):
        if note:
            rr = R['inv'] if y in inv else R['gap']
            put(rr, c_t(f'{cl(NOTE)}{rr}', f'FY{str(y)[2:]}: {note}', S['lab']))
    # ---- assemble rows, cells sorted by column
    xml = ''
    for r in sorted(rows):
        cells = sorted(rows[r], key=lambda s: cidx(re.match(r'<c r="([A-Z]+)', s).group(1)))
        xml += f'<row r="{r}">' + ''.join(cells) + '</row>'
    pending.setdefault(path, []).append(xml)
    r0_used[name] = max(rows)
    anchor[label] = (name, R0, R['pirr'], R['eirr'], R['cum'], VC, LASTC)

for path, chunks in pending.items():
    x = open(path).read()
    x = x.replace('</sheetData>', ''.join(chunks) + '</sheetData>', 1)
    # widen dimension
    x = re.sub(r'<dimension ref="([A-Z]+\d+):[A-Z]+(\d+)"/>', lambda m: f'<dimension ref="{m.group(1)}:BK{max(int(v) for v in re.findall(r"<row r=\"(\d+)\"", x))}"/>', x, count=1)
    open(path, 'w').write(x)

# ---------------------------------------------------------------- SOTP: insert column E, add hist EBITDA and IRR columns
REF = re.compile(r"((?:'[^']+'|[A-Za-z_][A-Za-z0-9_\.]*)!)?(\$?)([A-Z]{1,3})(\$?)(\d+)(?::(\$?)([A-Z]{1,3})(\$?)(\d+))?")

def shift_formula(f, own):
    """Shift refs to SOTP columns >= E by +1. own=True: unqualified refs are SOTP refs."""
    out, i = [], 0
    parts = re.split(r'("[^"]*")', f)
    res = []
    for p in parts:
        if p.startswith('"'):
            res.append(p); continue
        def rep(m):
            sheet = m.group(1)
            is_sotp = (sheet is None and own) or (sheet is not None and sheet.strip("'!") == 'SOTP')
            if not is_sotp: return m.group(0)
            # avoid function names like LOG10( : a ref is never followed by '('
            end = m.end()
            if end < len(p) and p[end] == '(':
                return m.group(0)
            c1 = m.group(3); c2 = m.group(7)
            n1 = cl(cidx(c1) + 1) if cidx(c1) >= 5 else c1
            s = (sheet or '') + m.group(2) + n1 + m.group(4) + m.group(5)
            if c2:
                n2 = cl(cidx(c2) + 1) if cidx(c2) >= 5 else c2
                s += ':' + m.group(6) + n2 + m.group(8) + m.group(9)
            return s
        res.append(REF.sub(rep, p))
    return ''.join(res)

sp = sheetfile['SOTP']
x = open(sp).read()
x = re.sub(r' spans="[^"]*"', '', x)
x = re.sub(r'<ignoredErrors>.*?</ignoredErrors>', '', x, flags=re.S)
# shift cell refs
def shift_cell(m):
    col, row = m.group(1), m.group(2)
    return f'<c r="{cl(cidx(col) + 1) if cidx(col) >= 5 else col}{row}"'
x = re.sub(r'<c r="([A-Z]+)(\d+)"', shift_cell, x)
x = re.sub(r'(<f[^>]*>)([^<]*)(</f>)', lambda m: m.group(1) + shift_formula(m.group(2).replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>'), True).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;') + m.group(3), x)
x = re.sub(r'(<f [^>]*ref=")([A-Z]+)(\d+):([A-Z]+)(\d+)(")', lambda m: m.group(1) + (cl(cidx(m.group(2)) + 1) if cidx(m.group(2)) >= 5 else m.group(2)) + m.group(3) + ':' + (cl(cidx(m.group(4)) + 1) if cidx(m.group(4)) >= 5 else m.group(4)) + m.group(5) + m.group(6), x)
x = x.replace('<dimension ref="A1:Q68"/>', '<dimension ref="A1:U68"/>')
x = x.replace('<col min="3" max="14" width="11.85546875" customWidth="1"/><col min="15" max="15" width="32.42578125" customWidth="1"/><col min="16" max="16" width="11" customWidth="1"/><col min="17" max="17" width="12" customWidth="1"/>',
              '<col min="3" max="15" width="11.85546875" customWidth="1"/><col min="16" max="16" width="32.42578125" customWidth="1"/><col min="17" max="17" width="11" customWidth="1"/><col min="18" max="18" width="12" customWidth="1"/><col min="19" max="21" width="12.7109375" customWidth="1"/>')

def set_cell(x, ref, newxml):
    """Replace cell ref in its row (or insert in order)."""
    col, row = re.match(r'([A-Z]+)(\d+)', ref).groups()
    rm = re.search(rf'<row r="{row}"[^>]*?(?:/>|>.*?</row>)', x, re.S)
    if not rm:
        return x  # row missing: skip
    rowxml = rm.group(0)
    if rowxml.endswith('/>'):
        rowxml_new = rowxml[:-2] + '>' + newxml + '</row>'
    else:
        cm = re.search(rf'<c r="{ref}"[^>]*?(?:/>|>.*?</c>)', rowxml, re.S)
        if cm:
            rowxml_new = rowxml[:cm.start()] + newxml + rowxml[cm.end():]
        else:
            cells = list(re.finditer(r'<c r="([A-Z]+)\d+"', rowxml))
            pos = None
            for c in cells:
                if cidx(c.group(1)) > cidx(col):
                    pos = c.start(); break
            if pos is None: pos = rowxml.rfind('</row>')
            rowxml_new = rowxml[:pos] + newxml + rowxml[pos:]
    return x[:rm.start()] + rowxml_new + x[rm.end():]

def style_of(x, ref):
    m = re.search(rf'<c r="{ref}" s="(\d+)"', x)
    return int(m.group(1)) if m else None

# headers
x = set_cell(x, 'D11', c_t('D11', 'EBITDA', S['hdr']))
x = set_cell(x, 'E11', c_t('E11', 'EBITDA', S['hdr']))
x = set_cell(x, 'F11', c_t('F11', 'EBITDA', S['hdr']))
x = set_cell(x, 'D12', c_t('D12', 'Rs. mn', S['unit']))
x = set_cell(x, 'E12', c_t('E12', 'Rs. mn', S['unit']))
for ref, t in [('S11', 'Project IRR'), ('T11', 'Equity IRR'), ('U11', 'Cumulative FCFF')]:
    x = set_cell(x, ref, c_t(ref, t, S['hdr']))
for ref, t in [('S12', 'inception–end'), ('T12', 'inception–end'), ('U12', 'Rs. mn, to end')]:
    x = set_cell(x, ref, c_t(ref, t, S['unit']))
s14 = style_of(x, 'B14') or 1529
for ref, t in [('D14', 'FY25A'), ('E14', 'FY26A'), ('F14', 'FY29E')]:
    x = set_cell(x, ref, c_t(ref, t, S['unit']))
for ref, t in [('D33', 'First full year'), ('F33', 'EBITDA')]:
    x = set_cell(x, ref, c_t(ref, t, S['unit']))
# operational rows: D = FY25, E = FY26 from the same Assumptions row as the valuation EBITDA (now column F)
AROW = {15: 265, 16: 266, 17: 267, 18: 268, 19: 269, 20: 270, 21: 271, 22: 272, 23: 273, 24: 274, 25: 275, 26: 276,
        27: 277, 28: 278, 29: 280, 30: 281, 31: 285}
for r, ar in AROW.items():
    x = set_cell(x, f'D{r}', c_f(f'D{r}', f'Assumptions!K{ar}', 1610))
    x = set_cell(x, f'E{r}', c_f(f'E{r}', f'Assumptions!L{ar}', 1610))
x = set_cell(x, 'D32', c_f('D32', 'SUM(D15:D31)', 1611))
x = set_cell(x, 'E32', c_f('E32', 'SUM(E15:E31)', 1611))
# growth rows: keep year text in D, styled blank E
for r in list(range(34, 39)) + [39, 41, 42, 44]:
    st = style_of(x, f'D{r}')
    if st is not None:
        x = set_cell(x, f'E{r}', f'<c r="E{r}" s="{st}"/>')
# IRR columns
SOTP_MAP = {16: 'Jaigarh', 17: 'Dharamtar', 18: 'South West Port', 19: 'Paradip Iron Ore', 20: 'Paradip East Quay Coal',
            21: 'Ennore Coal', 22: 'Ennore Bulk', 23: 'Mangalore Coal', 24: 'Mangalore Container', 25: 'PNP', 26: 'Fujairah',
            27: 'Tuticorin', 28: 'JNPA Liquid', 29: 'Jatadhar', 30: 'Slurry Pipeline', 31: 'Kolkata KCT', 34: 'Kolkata KCT2',
            35: 'Murbe', 36: 'Oman', 37: 'Ramayapatnam', 38: 'Keni'}
for r, lab in SOTP_MAP.items():
    name, R0, pr, er, cr, VC, LASTC = anchor[lab]
    q = f"'{name}'!" if ' ' in name else f"{name}!"
    x = set_cell(x, f'S{r}', c_f(f'S{r}', f'{q}${VC}${pr}', S['link_pct']))
    x = set_cell(x, f'T{r}', c_f(f'T{r}', f'{q}${VC}${er}', S['link_pct']))
    x = set_cell(x, f'U{r}', c_f(f'U{r}', f'{q}${LASTC}${cr}', S['link']))
for r in (15, 41):
    for c in 'STU':
        x = set_cell(x, f'{c}{r}', c_t(f'{c}{r}', 'n.a.', S['txt']))
open(sp, 'w').write(x)

# other sheets referring to SOTP
for name, path in sheetfile.items():
    if name == 'SOTP': continue
    y = open(path).read()
    if 'SOTP!' not in y: continue
    y2 = re.sub(r'(<f[^>]*>)([^<]*)(</f>)', lambda m: m.group(1) + shift_formula(m.group(2).replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>'), False).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;') + m.group(3), y)
    open(path, 'w').write(y2)
    print('shifted SOTP refs in', name)

# calc chain off, full recalc on load
cc = os.path.join(D, 'xl', 'calcChain.xml')
if os.path.exists(cc): os.remove(cc)
rels = re.sub(r'<Relationship [^>]*calcChain[^>]*/>', '', open(os.path.join(D, 'xl', '_rels', 'workbook.xml.rels')).read())
open(os.path.join(D, 'xl', '_rels', 'workbook.xml.rels'), 'w').write(rels)
ct = re.sub(r'<Override [^>]*calcChain[^>]*/>', '', open(os.path.join(D, '[Content_Types].xml')).read())
open(os.path.join(D, '[Content_Types].xml'), 'w').write(ct)
wbx = open(os.path.join(D, 'xl', 'workbook.xml')).read()
wbx = re.sub(r'<calcPr ([^>]*?)/>', lambda m: '<calcPr ' + re.sub(r'\s*fullCalcOnLoad="[^"]*"', '', m.group(1)) + ' fullCalcOnLoad="1"/>', wbx)
open(os.path.join(D, 'xl', 'workbook.xml'), 'w').write(wbx)
import json
json.dump(anchor, open(os.path.join(D, '..', 'anchors.json'), 'w'))
print('done', len(anchor), 'blocks')
