"""JSW_Infra_2.xlsx: insert a GPWIS-style project/equity IRR section below the cash-flow statement of every
port sheet (pushing return ratios and the DCF down), with its own assumptions; cell comments with sources;
SOTP: FY25A/FY26A EBITDA columns, ROCE replaced by Project IRR / Equity IRR / Cumulative FCFF.
Edits the OOXML directly so the workbook's charts survive.
Usage: python3 build3.py <unzipped_dir> <values_xlsx_for_seeds>
"""
import re, sys, os, json
from xml.sax.saxutils import escape
import openpyxl

D = sys.argv[1]
VALS = openpyxl.load_workbook(sys.argv[2], data_only=True)
AFORM = openpyxl.load_workbook(sys.argv[2])['Assumptions']
REALROW = {4: 455, 5: 538, 6: 587, 7: 636, 8: 685, 9: 734, 10: 783, 11: 832, 12: 881, 13: 978, 15: 1077, 16: 1126, 17: 1175, 18: 1224, 19: 1273, 21: 1371, 22: 1420, 23: 1468, 24: 1517, 25: 1566}
X = lambda *p: os.path.join(D, *p)
rd = lambda p: open(p, encoding='utf-8').read()
def wr(p, s): open(p, 'w', encoding='utf-8').write(s)

def cidx(col):
    n = 0
    for ch in col: n = n * 26 + ord(ch) - 64
    return n
def cl(n):
    s = ''
    while n: n, r = divmod(n - 1, 26); s = chr(65 + r) + s
    return s

# ---------------------------------------------------------------- workbook map
wbx = rd(X('xl', 'workbook.xml'))
rels = rd(X('xl', '_rels', 'workbook.xml.rels'))
rid = {}
for m in re.finditer(r'<Relationship [^>]*>', rels):
    t = m.group(0); i = re.search(r'Id="([^"]+)"', t).group(1); g = re.search(r'Target="([^"]+)"', t).group(1); rid[i] = g
SHEETS = re.findall(r'<sheet [^>]*name="([^"]+)"[^>]*r:id="([^"]+)"', wbx)
SFILE = {n.replace('&amp;', '&'): X('xl', rid[i]) for n, i in SHEETS}

# ---------------------------------------------------------------- styles (GPWIS look)
sty = rd(X('xl', 'styles.xml'))
def add_numfmt(code):
    global sty
    m = re.search(r'<numFmts count="(\d+)">(.*?)</numFmts>', sty, re.S)
    for fid, c in re.findall(r'<numFmt numFmtId="(\d+)" formatCode="([^"]*)"/>', m.group(2)):
        if c == escape(code, {'"': '&quot;'}): return int(fid)
    ids = [int(v) for v in re.findall(r'numFmtId="(\d+)"', m.group(2))]
    nid = max(ids + [200]) + 1
    new = m.group(2) + f'<numFmt numFmtId="{nid}" formatCode="{escape(code, {chr(34): "&quot;"})}"/>'
    sty = sty[:m.start()] + f'<numFmts count="{int(m.group(1)) + 1}">' + new + '</numFmts>' + sty[m.end():]
    return nid
def add_item(tag, xml):
    global sty
    cont = 'cellXfs' if tag == 'xf' else tag + 's'
    m = re.search(rf'<{cont} count="(\d+)"([^>]*)>(.*?)</{cont}>', sty, re.S)
    n = len(re.findall(rf'<{tag}\b', m.group(3)))
    assert n == int(m.group(1)), (tag, n, m.group(1))
    sty = sty[:m.start()] + f'<{cont} count="{n + 1}"{m.group(2)}>' + m.group(3) + xml + f'</{cont}>' + sty[m.end():]
    return n
F = {}
def font(b=False, i=False, color='theme1'):
    key = (b, i, color)
    if key not in F:
        c = '<color theme="1"/>' if color == 'theme1' else f'<color rgb="{color}"/>'
        F[key] = add_item('font', f'<font>{"<b/>" if b else ""}{"<i/>" if i else ""}<sz val="9"/>{c}<name val="Arial"/><family val="2"/></font>')
    return F[key]
GREY = add_item('fill', '<fill><patternFill patternType="solid"><fgColor rgb="FFD9D9D9"/><bgColor indexed="64"/></patternFill></fill>')
HIGH = add_item('fill', '<fill><patternFill patternType="solid"><fgColor rgb="FFCEE6EE"/><bgColor indexed="64"/></patternFill></fill>')
SOTPFILL = add_item('fill', '<fill><patternFill patternType="solid"><fgColor rgb="FFDCE6F1"/><bgColor indexed="64"/></patternFill></fill>')
BNONE = 0
BBOT = add_item('border', '<border><left/><right/><top/><bottom style="thin"><color auto="1"/></bottom><diagonal/></border>')
BTOP = add_item('border', '<border><left/><right/><top style="thin"><color auto="1"/></top><bottom/><diagonal/></border>')
NF = dict(gen=0, n1=add_numfmt('#,##0.0;\\(#,##0.0\\);"–"'), n0=add_numfmt('#,##0;\\(#,##0\\);"–"'),
          p1=add_numfmt('0.0%;\\(0.0%\\);"–"'), p0=add_numfmt('0%;\\(0%\\);"–"'), x2=add_numfmt('0.00"x"'),
          yrs=add_numfmt('0 "yrs"'), yr=add_numfmt('"Yr "0'), fy=add_numfmt('"FY"00'), int=1)
XF = {}
def xf(nf='gen', b=False, i=False, color='theme1', fill='grey', border=None, align=None):
    key = (nf, b, i, color, fill, border, align)
    if key not in XF:
        fl = {'grey': GREY, 'high': HIGH, 'sotp': SOTPFILL, None: 0}[fill]
        bd = {None: BNONE, 'bot': BBOT, 'top': BTOP}[border]
        al = f'<alignment horizontal="{align}"/>' if align else ''
        XF[key] = add_item('xf', f'<xf numFmtId="{NF[nf]}" fontId="{font(b, i, color)}" fillId="{fl}" borderId="{bd}" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1"{" applyAlignment=\"1\"" if al else ""}>{al}</xf>' if al else f'<xf numFmtId="{NF[nf]}" fontId="{font(b, i, color)}" fillId="{fl}" borderId="{bd}" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1"/>')
    return XF[key]
BLUE, RED, GREEN = 'FF0000FF', 'FFFF0000', 'FF008000'
def clone_xf(base, nf=None, align=None):
    m = re.search(r'<cellXfs count="\d+"[^>]*>(.*?)</cellXfs>', sty, re.S)
    items = re.findall(r'<xf\b[^>]*?(?:/>|>.*?</xf>)', m.group(1), re.S)
    src = items[base]
    if nf: src = re.sub(r'numFmtId="\d+"', f'numFmtId="{NF[nf]}"', src); src = src.replace('<xf ', '<xf applyNumberFormat="1" ', 1) if 'applyNumberFormat' not in src else src
    if align:
        src = re.sub(r'<alignment[^>]*/>', '', src)
        if src.endswith('/>'): src = src[:-2] + f' applyAlignment="1"><alignment horizontal="{align}"/></xf>'
        else: src = src.replace('</xf>', f'<alignment horizontal="{align}"/></xf>')
    return add_item('xf', src)

# ---------------------------------------------------------------- reference shifting
REF = re.compile(r"((?:'(?:[^']|'')+'|[A-Za-z_][A-Za-z0-9_\.]*)!)?(\$?)([A-Z]{1,3})(\$?)(\d+)(?::(\$?)([A-Z]{1,3})(\$?)(\d+))?")
def _sheetname(prefix):
    p = prefix[:-1]
    return p[1:-1].replace("''", "'") if p.startswith("'") else p
def shift_text(f, target, own_is_target, k, N, kind='row'):
    """Shift references to sheet `target`: rows >= k by N (kind='row'), or columns >= k by N (kind='col')."""
    parts = re.split(r'("(?:[^"]|"")*")', f)
    out = []
    for p in parts:
        if p.startswith('"'):
            out.append(p); continue
        def rep(m):
            pre = m.group(1)
            hit = (pre is None and own_is_target) or (pre is not None and _sheetname(pre) == target)
            if not hit: return m.group(0)
            e = m.end()
            if e < len(p) and (p[e] == '(' or p[e].isalpha() or p[e] == '_'): return m.group(0)
            s0 = m.start()
            if pre is None and s0 > 0 and (p[s0 - 1].isalnum() or p[s0 - 1] in '_.'): return m.group(0)
            def mv(col, row):
                if kind == 'row':
                    r = int(row); return col, str(r + N if r >= k else r)
                c = cidx(col); return (cl(c + N) if c >= k else col), row
            c1, r1 = mv(m.group(3), m.group(5))
            s = (pre or '') + m.group(2) + c1 + m.group(4) + r1
            if m.group(7):
                c2, r2 = mv(m.group(7), m.group(9))
                s += ':' + m.group(6) + c2 + m.group(8) + r2
            return s
        out.append(REF.sub(rep, p))
    return ''.join(out)
def unx(s): return s.replace('&lt;', '<').replace('&gt;', '>').replace('&quot;', '"').replace('&apos;', "'").replace('&amp;', '&')
def rex(s): return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
def shift_formulas_in_xml(x, target, own, k, N, kind='row'):
    x = re.sub(r'(<f(?: [^>]*)?>)([^<]*)(</f>)', lambda m: m.group(1) + rex(shift_text(unx(m.group(2)), target, own, k, N, kind)) + m.group(3), x)
    return x

def insert_rows(target, k, N):
    path = SFILE[target]
    x = rd(path)
    # rows / cells in the target sheet
    def rowrep(m):
        r = int(m.group(1)); return f'<row r="{r + N if r >= k else r}"'
    x = re.sub(r'<row r="(\d+)"', rowrep, x)
    x = re.sub(r'<c r="([A-Z]+)(\d+)"', lambda m: f'<c r="{m.group(1)}{int(m.group(2)) + N if int(m.group(2)) >= k else m.group(2)}"', x)
    x = shift_formulas_in_xml(x, target, True, k, N)
    x = re.sub(r'(<f [^>]*ref=")([^"]+)(")', lambda m: m.group(1) + shift_text(m.group(2), target, True, k, N) + m.group(3), x)
    x = re.sub(r'(sqref=")([^"]+)(")', lambda m: m.group(1) + ' '.join(shift_text(t, target, True, k, N) for t in m.group(2).split()) + m.group(3), x)
    x = re.sub(r'<dimension ref="([^"]+)"/>', lambda m: f'<dimension ref="{shift_text(m.group(1), target, True, k, N)}"/>', x)
    x = re.sub(r'<brk id="(\d+)"', lambda m: f'<brk id="{int(m.group(1)) + N if int(m.group(1)) >= k else m.group(1)}"', x)
    wr(path, x)
    # other sheets
    for n, p in SFILE.items():
        if n == target: continue
        y = rd(p)
        if target not in y and escape(target) not in y: continue
        y2 = shift_formulas_in_xml(y, target, False, k, N)
        if y2 != y: wr(p, y2)
    # defined names
    global wbx
    wbx = re.sub(r'(<definedName [^>]*>)([^<]*)(</definedName>)', lambda m: m.group(1) + rex(shift_text(unx(m.group(2)), target, False, k, N)) + m.group(3), wbx)
    # comments + vml + drawings of the target
    srel = os.path.join(os.path.dirname(path), '_rels', os.path.basename(path) + '.rels')
    if os.path.exists(srel):
        for tgt in re.findall(r'Target="([^"]+)"', rd(srel)):
            fp = os.path.normpath(os.path.join(os.path.dirname(path), tgt))
            if 'comments' in tgt:
                c = rd(fp)
                c = re.sub(r'<comment ref="([A-Z]+)(\d+)"', lambda m: f'<comment ref="{m.group(1)}{int(m.group(2)) + N if int(m.group(2)) >= k else m.group(2)}"', c)
                wr(fp, c)
            elif tgt.endswith('.vml'):
                v = rd(fp)
                v = re.sub(r'<x:Row>(\d+)</x:Row>', lambda m: f'<x:Row>{int(m.group(1)) + N if int(m.group(1)) >= k - 1 else m.group(1)}</x:Row>', v)
                def anc(m):
                    a = [t.strip() for t in m.group(1).split(',')]
                    for j in (2, 6):
                        if int(a[j]) >= k - 1: a[j] = str(int(a[j]) + N)
                    return '<x:Anchor>\n    ' + ', '.join(a) + '</x:Anchor>'
                v = re.sub(r'<x:Anchor>\s*([^<]*)</x:Anchor>', anc, v)
                wr(fp, v)
            elif 'drawings/drawing' in tgt:
                d = rd(fp)
                d = re.sub(r'<xdr:row>(\d+)</xdr:row>', lambda m: f'<xdr:row>{int(m.group(1)) + N if int(m.group(1)) >= k - 1 else m.group(1)}</xdr:row>', d)
                wr(fp, d)

# ---------------------------------------------------------------- cell builders
def cN(ref, v, s): return f'<c r="{ref}" s="{s}"><v>{v}</v></c>'
def cF(ref, f, s): return f'<c r="{ref}" s="{s}"><f>{rex(f)}</f></c>'
def cFS(ref, f, s): return f'<c r="{ref}" s="{s}" t="str"><f>{rex(f)}</f></c>'
def cT(ref, t, s): return f'<c r="{ref}" s="{s}" t="inlineStr"><is><t xml:space="preserve">{escape(t)}</t></is></c>'
def cE(ref, s): return f'<c r="{ref}" s="{s}"/>'

# ---------------------------------------------------------------- seeds from the model (values)
def series(sh, yr_row, row):
    ws = VALS[sh]; m = {}
    for c in range(3, 70):
        y = ws.cell(yr_row, c).value
        if isinstance(y, int):
            v = ws.cell(row, c).value
            m[y] = v if isinstance(v, (int, float)) else 0
    return m
LAY = {'T': dict(yr=302, share=303, vol=304, g=305, cap=306, real=309, rev=310, marg=311, gcap=313, maint=314),
       'C': dict(yr=6, share=7, vol=8, g=9, cap=10, real=13, rev=14, marg=15, gcap=17, maint=18),
       'K2': dict(yr=342, share=343, vol=344, g=345, cap=346, real=349, rev=350, marg=351, gcap=353, maint=354)}
def seeds(sh, lay):
    L = LAY[lay]
    s = {k: series(sh, L['yr'], L[k]) for k in ('share', 'vol', 'cap', 'real', 'rev', 'marg', 'gcap', 'maint')}
    ws = VALS[sh]
    g = next((ws.cell(L['g'], c).value for c in range(3, 70) if isinstance(ws.cell(L['g'], c).value, (int, float))), 0.05)
    end = max(y for y, v in s['share'].items() if v and v > 0)
    u32 = (s['vol'].get(2032, 0) / s['cap'][2032]) if s['cap'].get(2032) else 0
    r33, r34 = s['real'].get(2033, 0), s['real'].get(2034, 0)
    rg = (r34 / r33 - 1) if r33 else 0.03
    m33 = s['marg'].get(2033, 0) or s['marg'].get(2032, 0)
    rv = s['rev'].get(2033, 0); mt = (s['maint'].get(2033, 0) / rv) if rv else 0.03
    return dict(s=s, g=round(g, 4), end=end, maxu=round(max(0.9, u32), 4), rg=round(rg, 4), m=round(m33, 4), mt=round(mt, 4))

CHET = "(9964.9+45)*{}/('Ennore Coal'!L23+'Ennore Bulk'!L23+'Mangalore Coal'!L23)"
P = 'JSWIL Prospectus 27-Sep-2023'
ASSETS = [
 dict(sh='Jaigarh', lay='T', k=180, lab='Jaigarh Port', first=2018, avr=4, dpct=0.714, ren=0,
      inv={2017: (20606.4, 'FY18 opening book net block + CWIP (FY18 closing 26,076.6 less FY18 capex 6,488.2 plus FY18 depreciation 1,018.0), from this sheet rows 89-94, 123, 147. Phase I build cost (2008-10) is not disclosed in the Prospectus, annual reports or CARE ratings. Debt share 2.5:1 per CARE PR on JSW Infrastructure, 28-Jan-2020, p.3 (Phase II Rs 1,939 cr).')}),
 dict(sh='Dharmtar', lay='T', k=180, lab='Dharamtar Port', first=2018, avr=5, dpct=0.70, ren=0,
      inv={2017: (3063.8, 'FY18 opening book fixed assets (3,146.9 less 237.9 plus 154.8), this sheet. Transfer value from the Dolvi plant on novation (25-Feb-2014) is not disclosed. Expansions Rs 254 cr + Rs 186 cr + Rs 200 cr (CARE PR 28-Jan-2020 p.3; 6-Jan-2021 p.3) are in the FY18-FY21 actual capex.')}),
 dict(sh='Goa', lay='T', k=180, lab='South West Port, Goa', first=2020, avr=6, dpct=0.70, ren=20,
      inv={2019: (4050.9, 'FY20 opening book fixed assets (3,636.4 less 19.5 plus 434.0), this sheet (FY18-19 rows copy Standalone, so history starts FY20). Original cost and the 2002/2010 acquisition prices are not disclosed. Licence 11-Apr-1999, 30 years from site handover; end disputed: Jun-2029 (arbitral award) or Mar-2031 (Prospectus p.216, p.466-467).')}),
 dict(sh='Paradip Iron', lay='T', k=180, lab='Paradip Iron Ore Terminal', first=2019, avr=7, dpct=0.75, ren=0,
      inv={2018: (2284.2, 'Pre-FY19 construction spend = FY19 closing CWIP + net block 4,593.8 less FY19 capex 2,310.8 plus depreciation 1.1 (this sheet). Ties to project cost Rs 719 cr (revised from Rs 582 cr), D:E 3:1, Rs 714 cr spent by Dec-2019: CARE PR on JSW Infrastructure, 28-Jan-2020, p.3.')}),
 dict(sh='Paradip Coal', lay='T', k=180, lab='Paradip East Quay Coal Terminal', first=2019, avr=8, dpct=0.70, ren=0,
      inv={2018: (638.8, 'Pre-FY19 construction spend = FY19 closing CWIP 2,637.4 less FY19 capex 1,998.7 (this sheet). Project cost Rs 1,255 cr, Rs 488 cr spent by Dec-2019 (CARE PR 28-Jan-2020 p.3; 6-Jan-2021 p.4). Govt approval shows Rs 1,437.76 cr (Paradip Port website).')}),
 dict(sh='Ennore Coal', lay='T', k=180, lab='Ennore Coal Terminal', first=2022, avr=9, dpct=0.70, ren=0,
      inv={2021: ('=' + CHET.format('L23'), f'Share of Chettinad acquisition: SPA-1 consideration Rs 9,964.90 mn (EV basis) + SPA-2 Rs 4.5 cr for last 10% of Ennore Bulk, completed 13-Nov-2020 ({P}, PDF p.244, p.408). Funded Rs 700 cr debt + Rs 300 cr equity (CARE PR 6-Jan-2021 p.1). Not split by terminal in filings: allocated by FY23 EBITDA (row 23).')}),
 dict(sh='Ennore Bulk', lay='T', k=180, lab='Ennore Bulk Terminal', first=2023, avr=10, dpct=0.70, ren=0,
      inv={2021: ('=' + CHET.format('L23'), f'Share of Chettinad acquisition (Rs 9,964.90 mn + Rs 45 mn, {P} PDF p.244, p.408), allocated by FY23 EBITDA. Model history for this terminal starts FY23.')}),
 dict(sh='Mangalore Coal', lay='T', k=180, lab='New Mangalore Coal Terminal', first=2022, avr=11, dpct=0.70, ren=0,
      inv={2021: ('=' + CHET.format('L23'), f'Share of Chettinad acquisition (Rs 9,964.90 mn + Rs 45 mn, {P} PDF p.244, p.408), allocated by FY23 EBITDA.')}),
 dict(sh='Mangalore Container', lay='T', k=180, lab='New Mangalore Container Terminal', first=2023, avr=12, dpct=0.70, ren=0,
      inv={2022: (2101.5, 'FY23 opening book fixed assets (2,047.1 less 63.8 plus 118.1), this sheet; includes the concession intangible. Planned capex Rs 152 cr (CARE PR 6-Jan-2021 p.4); expansion Rs 150-157 cr ({P} p.118, p.129; AR FY25 p.149) is in FY23-26 actual capex.')}),
 dict(sh='PNP', lay='T', k=180, lab='PNP Port', first=2025, avr=13, dpct=0.0, ren=20,
      inv={2024: (5920.5, 'Implied 100% EV: 2 x Rs 270 cr cash for 50% + 1 share + Rs 52.05 cr borrowings acquired (JSWIL Integrated Report FY24, Note 46.2, PDF p.374; BSE filing 26-Dec-2023). Funded from internal accruals (CARE rating rationale, Dec-2023). FV net assets Rs 240.11 cr; goodwill Rs 154.77 cr. Licence MMB 1-Oct-1999, 30 years (AR FY24 p.131); 20-year renewal assumed.')}),
 dict(sh='Fujairah', lay='T', k=180, lab='Fujairah Liquid Terminal', first=2025, avr=14, dpct=0.65, ren=0, fx={2024: 83.0, 2025: 84.6, 2026: 87.5},
      inv={2024: (15620, 'Acquisition EV USD 187 mn = Rs 1,562 cr, funded 65:35 debt:equity (BSE filing 3-Nov-2023 p.2; CARE PR Feb-2024 p.3). Cash paid Rs 1,249.67 cr (AR FY24 Note 46.1, PDF p.373). Completed 19-Dec-2023. Land lease tenure not disclosed.')}),
 dict(sh='Tuticorin', lay='T', k=180, lab='Tuticorin Dry Bulk Terminal (NCB-III)', first=2025, avr=15, dpct=0.70, ren=0,
      gap={2027: (4875, 'Gap between company-stated project cost Rs 600 cr (JSWIL Integrated Report FY25 p.149; Q1 FY27 presentation p.19) and Rs 1,125 mn of capex in the model. Port authority estimate Rs 265.15 cr (VOCPA press release Jul-2024).')}),
 dict(sh='JNPT Liquid', lay='T', k=180, lab='JNPA Liquid Terminal', first=2025, avr=16, dpct=0.70, ren=0,
      gap={2027: (351, 'Gap to stated cost Rs 100 cr (JSWIL Integrated Report FY25 p.149) vs Rs 649 mn in the model; completed 23-Feb-2026 within budget (AR FY26 p.19).')}),
 dict(sh='Jatadhar', lay='T', k=180, lab='Jatadhar Port', first=2024, avr=18, dpct=0.70, ren=0,
      gap={2027: (2220, 'Gap to stated cost Rs 3,050 cr (Q1 FY27 presentation p.21; Rs 3,000 cr in AR FY25 p.149) vs Rs 25,991 mn in the model, split over FY27-28.'), 2028: (2289, 'See FY27.')}),
 dict(sh='Keni', lay='T', k=180, lab='Keni Port', first=2024, avr=17, dpct=0.70, ren=0,
      gap={2031: (1806, 'Gap to stated cost Rs 4,119 cr (Q1 FY27 presentation p.21; AR FY24 p.121) vs Rs 39,384 mn in the model.')}),
 dict(sh='Murbe', lay='T', k=180, lab='Murbe Port', first=2024, avr=21, dpct=0.70, ren=0,
      gap={2028: (5207, 'Gap to Rs 42,590 mn (model Assumptions project table; ~Rs 4,259 cr per news, Maritime Gateway Oct-2024; not in a JSWIL filing) vs Rs 31,942 mn in the forecast.'), 2029: (5207, 'See FY28.')}),
 dict(sh='Kolkata', lay='T', k=180, lab='Kolkata Container Terminal (NSD berths 7-8)', first=2026, avr=23, dpct=0.70, ren=0,
      gap={2028: (2063, 'Gap to stated cost Rs 740 cr for NSD berths 7-8 (Q1 FY27 presentation p.19; AR FY26 p.25) vs Rs 5,337 mn in the model.')}),
 dict(sh='Kolkata', lay='K2', k=None, lab='Kolkata Container Terminal 2 (outer terminal + berths 1-5)', first=2027, avr=24, dpct=0.70, ren=0, hist=False),
 dict(sh='Fujairah', skip=True),
 dict(sh='Slurry Pipeline', lay='C', k=3, lab='Slurry Pipeline Phase I', first=2027, avr=19, dpct=0.70, ren=0, hist=False,
      inv={2025: (16170, 'Acquired as an under-construction project from JSW Utkal Steel by slump sale, BTA 25-Mar-2025, for Rs 1,617 cr (JSWIL Integrated Report FY25; related-party payment Rs 1,660.98 cr in AR FY26). Total project cost Rs 4,000 cr. 20-year take-or-pay with JSW Steel.')}),
 dict(sh='Oman', lay='C', k=3, lab='Oman Port (Ash Shiwaymiyyah)', first=2027, avr=22, dpct=0.70, ren=0, hist=False,
      gap={2028: (4260, 'Gap to stated project capex USD 419 mn (100% SPV; JSW 51%) at Rs 88/USD = Rs 36.9 bn vs Rs 28.35 bn in the model (NSE filing 17-Nov-2025, p.2-4).'), 2029: (4260, 'See FY28.')}),
 dict(sh='Ramayapatnam', lay='T', k=300, lab='Ramayapatnam Port', first=2027, avr=25, dpct=0.79, ren=0, hist=False,
      capnote='Project capex as in this model (Phase I Rs 67 bn incl. Rs 1,500 cr upfront premium; Phase II Rs 25 bn). LoA terms: Rs 1,500 cr premium, 30+20 years, 10.08% revenue share, APMB 12% (JSWIL Reg 30 filing, 9-Dec-2026). Debt share 79% per our report funding split.'),
]
ASSETS = [a for a in ASSETS if not a.get('skip')]

# ---------------------------------------------------------------- build one section
def pl_cols(sh):
    """Map fiscal year -> column letter for the P&L/BS (row 2) and cash-flow (row 120) history of a port sheet."""
    ws = VALS[sh]
    m2, m120 = {}, {}
    for c in range(3, 70):
        for row, mp in ((2, m2), (120, m120)):
            t = ws.cell(row, c).value
            if isinstance(t, str) and re.fullmatch(r'FY\d\d', t.strip()):
                mp[2000 + int(t.strip()[2:])] = cl(c)
    return m2, m120

AV_COL = {2018 + i: cl(4 + i) for i in range(9)}      # Assumptions!D..L = FY18..FY26

def build_section(a, R0, fv):
    sh = a['sh']; sd = seeds(sh, a['lay'])
    hist = a.get('hist', True)
    inv = a.get('inv', {}); gap = a.get('gap', {}); fx = a.get('fx')
    end = sd['end'] + a['ren']
    UC = cl(fv); V = fv + 1; VC = cl(V)
    gcap = {y: v for y, v in sd['s']['gcap'].items() if v}
    Y0 = min([a['first']] + list(inv) + list(gap) + list(gcap) + [2027])
    cols = list(range(V, V + (end - Y0) + 1))
    LAST = cl(cols[-1]); W = cl(V + 1)
    m2, m120 = pl_cols(sh) if hist else ({}, {})
    rows = {}; comments = []
    def put(r, x): rows.setdefault(r, []).append(x)
    r = R0; R = {}
    def nxt(key=None):
        nonlocal r
        cur = r; r += 1
        if key: R[key] = cur
        return cur
    g = lambda **k: xf(**k)
    lab = lambda row, t, **k: put(row, cT(f'B{row}', t, g(**k)))
    unit = lambda row, t, **k: put(row, cT(f'{UC}{row}', t, g(**k)))
    t = nxt('title'); lab(t, f'{a["lab"]} – project and equity IRR, inception to concession end (Rs. mn)', b=True, border='bot')
    nxt()
    h = nxt('ret'); lab(h, 'Returns', b=True, border='bot'); unit(h, 'Unit', b=True, border='bot')
    for key, l, u in [('pirr', 'Project IRR (post-tax, unlevered)', '%'), ('eirr', 'Equity IRR (post-tax)', '%'), ('pnpv', 'Project NPV @ WACC', 'Rs. mn'),
                      ('enpv', 'Equity NPV @ cost of equity', 'Rs. mn'), ('wacc', 'WACC', '%'), ('pay', 'Equity payback', 'years'),
                      ('mind', 'Minimum DSCR', 'x'), ('avgd', 'Average DSCR', 'x'), ('cumf', 'Cumulative FCFF to model end', 'Rs. mn')]:
        rr = nxt(key); hi = key in ('pirr', 'eirr')
        lab(rr, l, b=hi, fill='high' if hi else 'grey'); unit(rr, u, b=hi, fill='high' if hi else 'grey')
    nxt()
    h = nxt('ass'); lab(h, 'Assumptions', b=True, border='bot'); unit(h, 'Unit', b=True, border='bot')
    for key, l, u, v, nf in [('cend', 'Concession end, current term', 'FY', sd['end'], 'int'),
                             ('ren', 'Licence renewal assumed', 'years', a['ren'], 'int'),
                             ('mend', 'Model end (concession end + renewal)', 'FY', None, 'int'),
                             ('lg', 'Volume growth after FY32', '%', 0.05, 'p1'),
                             ('peak', 'Peak utilisation (volumes stop growing)', '%', round(max(0.9, sd['maxu']), 3), 'p0'),
                             ('lrg', 'Realisation growth after FY32', '%', 0.03, 'p1'),
                             ('mt', 'Maintenance capex', '% of revenue', sd['mt'], 'p1'),
                             ('tax', 'Tax rate', '%', TAXR[a['lab']][1], 'p1'),
                             ('dpct', 'Debt share of funding need', '%', a['dpct'], 'p0'),
                             ('rate', 'Interest rate', '%', 0.085, 'p1'),
                             ('ten', 'Loan tenor (equal principal)', 'years', 12, 'n0'),
                             ('coe', 'Cost of equity', '%', None, 'p1')]:
        rr = nxt(key); lab(rr, l); unit(rr, u)
        if key == 'mend': put(rr, cF(f'{VC}{rr}', f'{VC}{R["cend"]}+{VC}{R["ren"]}', g(nf='int')))
        elif key == 'coe': put(rr, cF(f'{VC}{rr}', 'SOTP!$C$8', g(nf='p1', color=GREEN)))
        else: put(rr, cN(f'{VC}{rr}', v, g(nf=nf, color=BLUE)))
    nxt()
    A_ = lambda k: f'${VC}${R[k]}'
    hy = nxt('yr'); lab(hy, 'Cash flow, Rs. mn', b=True, border='bot'); unit(hy, 'Year', b=True, border='bot')
    hf = nxt('fy'); lab(hf, 'Fiscal year ending March')
    keys = []
    if fx: keys.append(('fx', 'FX, Rs per USD (history filed in USD mn)'))
    keys += [('cap', 'Capacity, MTPA'), ('vg', 'Volume growth, %'), ('vol', 'Volumes, MT'), ('util', 'utilisation, %'),
             ('rg', 'Realisation growth, %'), ('real', 'Realisation, Rs/t'), ('rev', 'Revenue'), ('marg', 'EBITDA margin, %'), ('ebitda', 'EBITDA'),
             ('tax_', 'Taxes (actual paid; forecast on EBITDA less tax depreciation)'), ('wc', 'Working capital and other (actual years)'),
             ('ocf', 'Operating cash flow'), ('inv', 'Original investment / acquisition'), ('capx', 'Capex – project (actual years: total capex)'),
             ('gap', 'Capex gap to company-stated project cost'), ('mcap', 'Capex – maintenance'), ('fcff', 'Project cash flow (FCFF)'), ('cum', 'cumulative'), (None, None),
             ('tbh', 'Tax depreciation'), ('life', 'Remaining life to model end, years'), ('tbo', 'Tax block, opening'), ('tba', 'Additions (forecast capex)'),
             ('tbd', 'Depreciation (straight line to model end)'), ('tbc', 'Tax block, closing'), (None, None),
             ('dh', 'Debt'), ('dop', 'Opening'), ('ddd', 'Drawdown (debt share x funding need)'), ('drp', 'Repayment'), ('dcl', 'Closing'), ('dint', 'Interest'), (None, None),
             ('eh', 'Equity'), ('efc', 'Project cash flow (FCFF)'), ('edd', 'Debt drawdown'), ('erp', 'Debt repayment'), ('ein', 'Interest'), ('esh', 'Tax shield on interest'),
             ('ecf', 'Equity cash flow'), ('ecum', 'cumulative'), ('dscr', 'DSCR, x'), (None, None), ('chk', 'Check: debt fully repaid')]
    for key, l in keys:
        rr = nxt(key)
        if not key: continue
        st = {}
        if key in ('rev', 'ebitda', 'ocf', 'tbc', 'dcl', 'tbh', 'dh', 'eh'): st = dict(b=True)
        if key in ('fcff', 'ecf'): st = dict(b=True, border='top')
        if key in ('util', 'cum', 'ecum', 'dscr'): st = dict(i=True, color=RED)
        if key == 'chk': st = dict(b=True, color=RED)
        lab(rr, l, **st)
    end_row = r
    for c in cols:
        C = cl(c); y = Y0 + c - V
        put(hy, cN(f'{C}{hy}', c - V, g(nf='yr', b=True, border='bot')))
        put(hf, cN(f'{C}{hf}', y - 2000, g(nf='fy', b=True)))

    # seeds: model forecast series and the last actual values
    S_ = sd['s']
    act_vol = {y: VALS['Assumptions'][f'{AV_COL[y]}{a["avr"]}'].value or 0 for y in AV_COL}
    ws = VALS[sh]
    act_rev = {y: (ws[f'{m2[y]}16'].value or 0) * (fx.get(y, 1) if fx else 1) for y in m2} if hist else {}
    sv, sr = {}, {}
    for y in range(Y0 - 1, 2027):
        v_ = act_vol.get(y, 0) if (hist and y >= a['first']) else 0
        sv[y] = v_; sr[y] = (act_rev.get(y, 0) / v_) if v_ else 0
    last_cap = last_m = 0
    for c in cols:
        C = cl(c); Pc = cl(c - 1); y = Y0 + c - V
        actual = hist and a['first'] <= y <= 2026 and y in m2
        fore = y >= 2027
        Sx = lambda nf='n1', **k: g(nf=nf, **k)
        fxm = (f'*{C}{R["fx"]}' if fx else '')
        if fx:
            put(R['fx'], cN(f'{C}{R["fx"]}', fx.get(y, 1), Sx('n1', color=BLUE if y in fx else 'theme1')))
        if actual:
            pc, cc = m2[y], m120.get(y)
            put(R['vol'], cF(f'{C}{R["vol"]}', f'Assumptions!{AV_COL[y]}{a["avr"]}', Sx('n1', color=GREEN)) if y in AV_COL else cN(f'{C}{R["vol"]}', 0, Sx('n1')))
            if c > V: put(R['vg'], cFS(f'{C}{R["vg"]}', f'IFERROR({C}{R["vol"]}/{Pc}{R["vol"]}-1,"")', Sx('p1')))
            put(R['real'], cF(f'{C}{R["real"]}', f'IFERROR({C}{R["rev"]}/{C}{R["vol"]},0)', Sx('n0')))
            if c > V: put(R['rg'], cFS(f'{C}{R["rg"]}', f'IFERROR({C}{R["real"]}/{Pc}{R["real"]}-1,"")', Sx('p1')))
            put(R['rev'], cF(f'{C}{R["rev"]}', f'{pc}16{fxm}', Sx('n1', b=True)))
            put(R['ebitda'], cF(f'{C}{R["ebitda"]}', f'{pc}23{fxm}', Sx('n1', b=True)))
            put(R['marg'], cFS(f'{C}{R["marg"]}', f'IFERROR({C}{R["ebitda"]}/{C}{R["rev"]},"")', Sx('p1')))
            if cc:
                put(R['tax_'], cF(f'{C}{R["tax_"]}', f'{cc}140{fxm}', Sx('n1')))
                put(R['wc'], cF(f'{C}{R["wc"]}', f'{cc}141{fxm}-{C}{R["ebitda"]}-{C}{R["tax_"]}', Sx('n1')))
                put(R['capx'], cF(f'{C}{R["capx"]}', f'({cc}147+{cc}143){fxm}', Sx('n1')))
        elif fore:
            in_m = y <= sd['end']
            vr = a['avr']; ac = {2027: 'M', 2028: 'N', 2029: 'O', 2030: 'P', 2031: 'Q', 2032: 'R'}.get(y)
            AS = VALS['Assumptions']
            num = lambda ref: (AS[ref].value if isinstance(AS[ref].value, (int, float)) else 0)
            pv = sv.get(y - 1, 0)
            if ac:
                put(R['cap'], cF(f'{C}{R["cap"]}', f'N(Assumptions!{ac}{vr + 84})', Sx('n1', color=GREEN)))
                last_cap = num(f'{ac}{vr + 84}')
                cv = num(f'{ac}{vr}')
                if pv == 0:
                    put(R['vol'], cF(f'{C}{R["vol"]}', f'N(Assumptions!{ac}{vr})', Sx('n1', color=GREEN)))
                else:
                    put(R['vg'], cF(f'{C}{R["vg"]}', f'N(Assumptions!{ac}{vr + 31})', Sx('p1', color=GREEN)))
                    put(R['vol'], cF(f'{C}{R["vol"]}', f'{Pc}{R["vol"]}*(1+{C}{R["vg"]})', Sx('n1')))
                sv[y] = cv
                rrw = REALROW.get(vr)
                fml = str(AFORM[f'{ac}{rrw}'].value) if rrw else ''
                growth_driven = rrw and pv != 0 and sr.get(y - 1, 0) and re.fullmatch(rf'=[A-Z]+{rrw}\*\(1\+{ac}{rrw + 1}\)', fml.replace(' ', ''))
                if growth_driven:
                    put(R['rg'], cF(f'{C}{R["rg"]}', f'N(Assumptions!{ac}{rrw + 1})', Sx('p1', color=GREEN)))
                    put(R['real'], cF(f'{C}{R["real"]}', f'{Pc}{R["real"]}*(1+{C}{R["rg"]})', Sx('n0')))
                else:
                    put(R['real'], cF(f'{C}{R["real"]}', f'IFERROR(N(Assumptions!{ac}{vr + 204})/N(Assumptions!{ac}{vr}),0)', Sx('n0', color=GREEN)))
                    if c > V: put(R['rg'], cFS(f'{C}{R["rg"]}', f'IFERROR({C}{R["real"]}/{Pc}{R["real"]}-1,"")', Sx('p1')))
                av, avv = num(f'{ac}{vr + 204}'), num(f'{ac}{vr}')
                sr[y] = (av / avv) if avv else 0
                put(R['marg'], cF(f'{C}{R["marg"]}', f'N(Assumptions!{ac}{vr + 316})', Sx('p1', color=GREEN)))
            else:
                mcap = S_['cap'].get(y, 0) if in_m else 0
                if in_m and mcap and abs(mcap - last_cap) > 1e-6:
                    put(R['cap'], cN(f'{C}{R["cap"]}', round(mcap, 2), Sx('n1', color=BLUE))); last_cap = mcap
                else:
                    put(R['cap'], cF(f'{C}{R["cap"]}', f'{Pc}{R["cap"]}', Sx('n1')))
                put(R['vg'], cF(f'{C}{R["vg"]}', A_('lg'), Sx('p1')))
                mv, pm = S_['vol'].get(y, 0), S_['vol'].get(y - 1, 0)
                if y == 2033 and in_m and pm and mv / pm - 1 > 0.5:
                    put(R['vol'], cN(f'{C}{R["vol"]}', round(mv, 3), Sx('n1', color=BLUE)))
                else:
                    put(R['vol'], cF(f'{C}{R["vol"]}', f'MIN({Pc}{R["vol"]}*(1+{C}{R["vg"]}),MAX({Pc}{R["vol"]},{C}{R["cap"]}*{A_("peak")}))', Sx('n1')))
                put(R['rg'], cF(f'{C}{R["rg"]}', A_('lrg'), Sx('p1')))
                put(R['real'], cF(f'{C}{R["real"]}', f'{Pc}{R["real"]}*(1+{C}{R["rg"]})', Sx('n0')))
                put(R['marg'], cF(f'{C}{R["marg"]}', f'{Pc}{R["marg"]}', Sx('p1')))
            put(R['rev'], cF(f'{C}{R["rev"]}', f'{C}{R["vol"]}*{C}{R["real"]}', Sx('n1', b=True)))
            put(R['ebitda'], cF(f'{C}{R["ebitda"]}', f'{C}{R["rev"]}*{C}{R["marg"]}', Sx('n1', b=True)))
            put(R['tax_'], cF(f'{C}{R["tax_"]}', f'-MAX(0,{C}{R["ebitda"]}-{C}{R["tbd"]})*{A_("tax")}', Sx('n1')))
            put(R['mcap'], cF(f'{C}{R["mcap"]}', f'-{C}{R["rev"]}*{A_("mt")}', Sx('n1')))
            if y in gcap: put(R['capx'], cN(f'{C}{R["capx"]}', -round(gcap[y], 1), Sx('n1', color=BLUE)))
            # tax block
            put(R['life'], cF(f'{C}{R["life"]}', f'{A_("mend")}-2000-{C}{hf}+1', Sx('n0')))
            if y == 2027:
                bn = f'{m2[2026]}89+{m2[2026]}90+{m2[2026]}92+{m2[2026]}93+{m2[2026]}94' if hist and 2026 in m2 else '0'
                put(R['tbo'], cF(f'{C}{R["tbo"]}', bn, Sx('n1')) if bn != '0' else cN(f'{C}{R["tbo"]}', 0, Sx('n1')))
            else:
                put(R['tbo'], cF(f'{C}{R["tbo"]}', f'{Pc}{R["tbc"]}', Sx('n1')))
            put(R['tba'], cF(f'{C}{R["tba"]}', f'-({C}{R["inv"]}+{C}{R["capx"]}+{C}{R["gap"]}+{C}{R["mcap"]})', Sx('n1')))
            put(R['tbd'], cF(f'{C}{R["tbd"]}', f'({C}{R["tbo"]}+{C}{R["tba"]})/{C}{R["life"]}', Sx('n1')))
            put(R['tbc'], cF(f'{C}{R["tbc"]}', f'{C}{R["tbo"]}+{C}{R["tba"]}-{C}{R["tbd"]}', Sx('n1', b=True)))
        put(R['util'], cFS(f'{C}{R["util"]}', f'IFERROR({C}{R["vol"]}/{C}{R["cap"]},"")', Sx('p0', i=True, color=RED)))
        put(R['ocf'], cF(f'{C}{R["ocf"]}', f'{C}{R["ebitda"]}+{C}{R["tax_"]}+{C}{R["wc"]}', Sx('n1', b=True)))
        if y in inv:
            v = inv[y][0]
            put(R['inv'], cF(f'{C}{R["inv"]}', '-' + v[1:], Sx('n1', color=BLUE)) if isinstance(v, str) else cN(f'{C}{R["inv"]}', -v, Sx('n1', color=BLUE)))
            comments.append((f'{C}{R["inv"]}', inv[y][1]))
        if y in gap:
            put(R['gap'], cN(f'{C}{R["gap"]}', -gap[y][0], Sx('n1', color=BLUE)))
            comments.append((f'{C}{R["gap"]}', gap[y][1]))
        put(R['fcff'], cF(f'{C}{R["fcff"]}', f'{C}{R["ocf"]}+{C}{R["inv"]}+{C}{R["capx"]}+{C}{R["gap"]}+{C}{R["mcap"]}', Sx('n1', b=True, border='top')))
        put(R['cum'], cF(f'{C}{R["cum"]}', (f'{Pc}{R["cum"]}+' if c > V else '') + f'{C}{R["fcff"]}', Sx('n1', i=True, color=RED)))
        put(R['dop'], cF(f'{C}{R["dop"]}', f'{Pc}{R["dcl"]}', Sx('n1')) if c > V else cN(f'{C}{R["dop"]}', 0, Sx('n1')))
        put(R['ddd'], cF(f'{C}{R["ddd"]}', f'IF({C}{R["fcff"]}<0,-{C}{R["fcff"]}*{A_("dpct")},0)', Sx('n1')))
        put(R['drp'], cF(f'{C}{R["drp"]}', f'-IF({C}{R["fcff"]}>=0,MIN({C}{R["dop"]},SUM(${VC}{R["ddd"]}:{C}{R["ddd"]})/{A_("ten")}),0)', Sx('n1')))
        put(R['dcl'], cF(f'{C}{R["dcl"]}', f'{C}{R["dop"]}+{C}{R["ddd"]}+{C}{R["drp"]}', Sx('n1', b=True)))
        put(R['dint'], cF(f'{C}{R["dint"]}', f'-{C}{R["dop"]}*{A_("rate")}', Sx('n1')))
        put(R['efc'], cF(f'{C}{R["efc"]}', f'{C}{R["fcff"]}', Sx('n1')))
        put(R['edd'], cF(f'{C}{R["edd"]}', f'{C}{R["ddd"]}', Sx('n1')))
        put(R['erp'], cF(f'{C}{R["erp"]}', f'{C}{R["drp"]}', Sx('n1')))
        put(R['ein'], cF(f'{C}{R["ein"]}', f'{C}{R["dint"]}', Sx('n1')))
        put(R['esh'], cF(f'{C}{R["esh"]}', f'-{C}{R["ein"]}*{A_("tax")}', Sx('n1')))
        put(R['ecf'], cF(f'{C}{R["ecf"]}', f'SUM({C}{R["efc"]}:{C}{R["esh"]})', Sx('n1', b=True, border='top')))
        put(R['ecum'], cF(f'{C}{R["ecum"]}', (f'{Pc}{R["ecum"]}+' if c > V else '') + f'{C}{R["ecf"]}', Sx('n1', i=True, color=RED)))
        put(R['dscr'], cFS(f'{C}{R["dscr"]}', f'IF({C}{R["erp"]}=0,"",{C}{R["ocf"]}/-({C}{R["erp"]}+{C}{R["ein"]}))', Sx('x2', i=True, color=RED)))
    put(R['chk'], cF(f'{VC}{R["chk"]}', f'ROUND({LAST}{R["dcl"]},6)', g(nf='n1', b=True, color=RED)))
    rng = lambda k: f'{VC}{R[k]}:{LAST}{R[k]}'
    put(R['pirr'], cFS(f'{VC}{R["pirr"]}', f'IFERROR(IRR({rng("fcff")}),"n.m.")', g(nf='p1', b=True, fill='high')))
    put(R['eirr'], cFS(f'{VC}{R["eirr"]}', f'IFERROR(IRR({rng("ecf")}),"n.m.")', g(nf='p1', b=True, fill='high')))
    put(R['wacc'], cF(f'{VC}{R["wacc"]}', f'{A_("coe")}*(1-{A_("dpct")})+{A_("rate")}*(1-{A_("tax")})*{A_("dpct")}', g(nf='p1')))
    put(R['pnpv'], cF(f'{VC}{R["pnpv"]}', f'NPV({VC}{R["wacc"]},{W}{R["fcff"]}:{LAST}{R["fcff"]})+{VC}{R["fcff"]}', g(nf='n1')))
    put(R['enpv'], cF(f'{VC}{R["enpv"]}', f'NPV({A_("coe")},{W}{R["ecf"]}:{LAST}{R["ecf"]})+{VC}{R["ecf"]}', g(nf='n1')))
    put(R['pay'], cF(f'{VC}{R["pay"]}', f'COUNTIF({rng("ecum")},"<0")', g(nf='yrs')))
    put(R['mind'], cFS(f'{VC}{R["mind"]}', f'IF(COUNT({rng("dscr")})=0,"n.a.",MIN({rng("dscr")}))', g(nf='x2')))
    put(R['avgd'], cFS(f'{VC}{R["avgd"]}', f'IF(COUNT({rng("dscr")})=0,"n.a.",AVERAGE({rng("dscr")}))', g(nf='x2')))
    put(R['cumf'], cF(f'{VC}{R["cumf"]}', f'{LAST}{R["cum"]}', g(nf='n1')))
    if a.get('capnote'):
        fc = next((cl(c) for c in cols if (Y0 + c - V) in gcap), VC)
        comments.append((f'{fc}{R["capx"]}', a['capnote']))
    maxc = max(cols[-1], fv + 2)
    grey = g()
    for hr_ in (R['title'], R['ret'], R['ass']):
        for C_ in (UC, VC):
            if not any(re.match(rf'<c r="{C_}{hr_}"', z) for z in rows.get(hr_, [])):
                put(hr_, cE(f'{C_}{hr_}', g(b=True, border='bot')))
    final = {}
    for rr in range(R0, end_row + 3):
        cells = {re.match(r'<c r="([A-Z]+)', x).group(1): x for x in rows.get(rr, [])}
        for c in range(1, maxc + 1):
            C = cl(c)
            if C not in cells: cells[C] = cE(f'{C}{rr}', grey)
        final[rr] = ''.join(cells[k] for k in sorted(cells, key=cidx))
    return final, end_row + 3 - R0, R, VC, LAST, comments


# ---------------------------------------------------------------- comments helper
CT = rd(X('[Content_Types].xml'))
def add_comments(sheetname, items):
    global CT
    if not items: return
    path = SFILE[sheetname]
    srel = os.path.join(os.path.dirname(path), '_rels', os.path.basename(path) + '.rels')
    relx = rd(srel) if os.path.exists(srel) else '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"></Relationships>'
    com = re.search(r'Target="\.\./(comments\d+\.xml)"', relx)
    vml = re.search(r'Target="\.\./drawings/(vmlDrawing\d+\.vml)"', relx)
    if not com:
        n = 900 + len([f for f in os.listdir(X('xl')) if f.startswith('comments')])
        cname, vname = f'comments{n}.xml', f'vmlDrawing{n}.vml'
        wr(X('xl', cname), '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<comments xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><authors><author>Source</author></authors><commentList></commentList></comments>')
        wr(X('xl', 'drawings', vname), f'<xml xmlns:v="urn:schemas-microsoft-com:vml" xmlns:o="urn:schemas-microsoft-com:office:office" xmlns:x="urn:schemas-microsoft-com:office:excel"><o:shapelayout v:ext="edit"><o:idmap v:ext="edit" data="{n}"/></o:shapelayout><v:shapetype id="_x0000_t202" coordsize="21600,21600" o:spt="202" path="m,l,21600r21600,l21600,xe"><v:stroke joinstyle="miter"/><v:path gradientshapeok="t" o:connecttype="rect"/></v:shapetype></xml>')
        relx = relx.replace('</Relationships>', f'<Relationship Id="rIdC{n}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/comments" Target="../{cname}"/><Relationship Id="rIdV{n}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/vmlDrawing" Target="../drawings/{vname}"/></Relationships>')
        os.makedirs(os.path.dirname(srel), exist_ok=True); wr(srel, relx)
        CT = CT.replace('</Types>', f'<Override PartName="/xl/{cname}" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.comments+xml"/></Types>')
        if 'Extension="vml"' not in CT:
            CT = CT.replace('</Types>', '<Default Extension="vml" ContentType="application/vnd.openxmlformats-officedocument.vmlDrawing"/></Types>')
        sx = rd(path)
        tag = f'<legacyDrawing r:id="rIdV{n}"/>'
        if '<legacyDrawing' not in sx:
            m = re.search(r'(<legacyDrawingHF|<picture|<oleObjects|<controls|<webPublishItems|<tableParts|<extLst)', sx)
            sx = sx[:m.start()] + tag + sx[m.start():] if m else sx.replace('</worksheet>', tag + '</worksheet>')
        if 'xmlns:r=' not in sx[:600]:
            sx = sx.replace('<worksheet ', '<worksheet xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" ', 1)
        wr(path, sx)
    else:
        cname, vname = com.group(1), vml.group(1)
    cp, vp = X('xl', cname), X('xl', 'drawings', vname)
    c = rd(cp); v = rd(vp)
    aid = len(re.findall(r'<author>', c))
    c = c.replace('</authors>', '<author>Avendus Spark</author></authors>', 1)
    ids = [int(t) for t in re.findall(r'_x0000_s(\d+)', v)]
    base = (max(ids) if ids else int(re.search(r'data="(\d+)"', v).group(1)) * 1024) + 1
    newc, newv = '', ''
    for j, (ref, text) in enumerate(items):
        col, row = re.match(r'([A-Z]+)(\d+)', ref).groups()
        newc += f'<comment ref="{ref}" authorId="{aid}" shapeId="0"><text><r><rPr><sz val="9"/><rFont val="Tahoma"/></rPr><t xml:space="preserve">{escape(text)}</t></r></text></comment>'
        ci, ri = cidx(col) - 1, int(row) - 1
        newv += (f'<v:shape id="_x0000_s{base + j}" type="#_x0000_t202" style="position:absolute;margin-left:80pt;margin-top:10pt;width:260pt;height:110pt;z-index:{base + j};visibility:hidden" fillcolor="infoBackground [80]" strokecolor="none [81]" o:insetmode="auto">'
                 f'<v:fill color2="infoBackground [80]"/><v:shadow color="none [81]" obscured="t"/><v:path o:connecttype="none"/><v:textbox style="mso-direction-alt:auto"><div style="text-align:left"></div></v:textbox>'
                 f'<x:ClientData ObjectType="Note"><x:MoveWithCells/><x:SizeWithCells/><x:Anchor>{ci + 1}, 15, {ri}, 2, {ci + 6}, 15, {ri + 8}, 2</x:Anchor><x:AutoFill>False</x:AutoFill><x:Row>{ri}</x:Row><x:Column>{ci}</x:Column></x:ClientData></v:shape>')
    c = c.replace('</commentList>', newc + '</commentList>', 1)
    v = v.replace('</xml>', newv + '</xml>', 1)
    wr(cp, c); wr(vp, v)

# ---------------------------------------------------------------- run: per sheet, insert rows then write sections
TAXR = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taxrates.json')))
anchors = {}
by_sheet = {}
for a in ASSETS: by_sheet.setdefault(a['sh'], []).append(a)
for sh, items in by_sheet.items():
    path = SFILE[sh]
    x0 = rd(path)
    hidden = set()
    for a_, b_, t_ in re.findall(r'<col min="(\d+)" max="(\d+)"([^>]*)/>', x0):
        if 'hidden="1"' in t_: hidden.update(range(int(a_), int(b_) + 1))
    fv = 3
    while fv in hidden: fv += 1
    k = items[0]['k']
    built = []
    R0 = k
    for a in items:
        sec, n, R, VC, LAST, coms = build_section(a, R0, fv)
        built.append((a, sec, n, R, VC, LAST, coms, R0))
        R0 += n
    Ntot = R0 - k
    insert_rows(sh, k, Ntot)
    x = rd(path)
    allrows = ''
    for a, sec, n, R, VC, LAST, coms, r0 in built:
        allrows += ''.join(f'<row r="{rr}">{sec[rr]}</row>' for rr in sorted(sec))
        anchors[a['lab']] = dict(sheet=sh, VC=VC, pirr=R['pirr'], eirr=R['eirr'], cumf=R['cumf'], R0=r0)
    # place rows: before the first existing row with r >= k+Ntot (or at end of sheetData)
    m = None
    for mm in re.finditer(r'<row r="(\d+)"', x):
        if int(mm.group(1)) >= k:
            m = mm; break
    x = x[:m.start()] + allrows + x[m.start():] if m else x.replace('</sheetData>', allrows + '</sheetData>', 1)
    wr(path, x)
    for a, sec, n, R, VC, LAST, coms, r0 in built:
        add_comments(sh, coms)
    print(f'{sh}: inserted {Ntot} rows at {k}; sections at', [b[7] for b in built])


# ---------------------------------------------------------------- SOTP
sp = SFILE['SOTP']
x = rd(sp)
x = re.sub(r' spans="[^"]*"', '', x)
x = re.sub(r'<ignoredErrors>.*?</ignoredErrors>', '', x, flags=re.S)
x = re.sub(r'<c r="([A-Z]+)(\d+)"', lambda m: f'<c r="{cl(cidx(m.group(1)) + 1) if cidx(m.group(1)) >= 5 else m.group(1)}{m.group(2)}"', x)
x = shift_formulas_in_xml(x, 'SOTP', True, 5, 1, kind='col')
x = re.sub(r'(<f [^>]*ref=")([^"]+)(")', lambda m: m.group(1) + shift_text(m.group(2), 'SOTP', True, 5, 1, kind='col') + m.group(3), x)
x = re.sub(r'<dimension ref="[^"]+"/>', '<dimension ref="A1:S68"/>', x)
x = x.replace('<col min="3" max="14" width="11.85546875" customWidth="1"/><col min="15" max="15" width="32.42578125" customWidth="1"/><col min="16" max="16" width="11" customWidth="1"/><col min="17" max="17" width="12" customWidth="1"/>',
              '<col min="3" max="15" width="11.85546875" customWidth="1"/><col min="16" max="16" width="32.42578125" customWidth="1"/><col min="17" max="19" width="12.7109375" customWidth="1"/>')
for n, p in SFILE.items():
    if n == 'SOTP': continue
    y = rd(p)
    if 'SOTP!' in y:
        y2 = shift_formulas_in_xml(y, 'SOTP', False, 5, 1, kind='col')
        if y2 != y: wr(p, y2); print('SOTP refs shifted in', n)
wbx = re.sub(r'(<definedName [^>]*>)([^<]*)(</definedName>)', lambda m: m.group(1) + rex(shift_text(unx(m.group(2)), 'SOTP', False, 5, 1, kind='col')) + m.group(3), wbx)

def set_cell(x, ref, newxml):
    col, row = re.match(r'([A-Z]+)(\d+)', ref).groups()
    rm = re.search(rf'<row r="{row}"[^>]*?(?:/>|>.*?</row>)', x, re.S)
    if not rm: return x
    rowxml = rm.group(0)
    if rowxml.endswith('/>'):
        new = rowxml[:-2] + '>' + newxml + '</row>'
    else:
        cm = re.search(rf'<c r="{ref}"[^>]*?(?:/>|>.*?</c>)', rowxml, re.S)
        if cm: new = rowxml[:cm.start()] + newxml + rowxml[cm.end():]
        else:
            pos = next((c.start() for c in re.finditer(r'<c r="([A-Z]+)\d+"', rowxml) if cidx(c.group(1)) > cidx(col)), rowxml.rfind('</row>'))
            new = rowxml[:pos] + newxml + rowxml[pos:]
    return x[:rm.start()] + new + x[rm.end():]
def style_of(x, ref):
    m = re.search(rf'<c r="{ref}" s="(\d+)"', x); return int(m.group(1)) if m else None

HDR, UNIT = style_of(x, 'B11'), style_of(x, 'P12')
HDR = style_of(x, 'D11'); UNIT = style_of(x, 'Q12') or UNIT
sotp_pct = clone_xf(1610, nf='p1')
sotp_num = 1610
sotp_txt = clone_xf(1610, nf='gen', align='right')
grey_hdr = clone_xf(style_of(x, 'B14') or 1529, align='right')
x = set_cell(x, 'D11', cT('D11', 'EBITDA', HDR)); x = set_cell(x, 'E11', cT('E11', 'EBITDA', HDR)); x = set_cell(x, 'F11', cT('F11', 'EBITDA', HDR))
x = set_cell(x, 'D12', cT('D12', 'Rs. mn', UNIT)); x = set_cell(x, 'E12', cT('E12', 'Rs. mn', UNIT))
for ref, t in [('Q11', 'Project IRR'), ('R11', 'Equity IRR'), ('S11', 'Cumulative FCFF')]: x = set_cell(x, ref, cT(ref, t, HDR))
for ref, t in [('Q12', 'inception–end'), ('R12', 'inception–end'), ('S12', 'Rs. mn, to end')]: x = set_cell(x, ref, cT(ref, t, UNIT))
for ref, t in [('D14', 'FY25A'), ('E14', 'FY26A'), ('F14', 'FY29E'), ('D33', 'First full year'), ('F33', 'EBITDA')]:
    x = set_cell(x, ref, cT(ref, t, xf(nf='gen', b=True, fill=None, align='right') if False else grey_hdr))
AROW = {15: 265, 16: 266, 17: 267, 18: 268, 19: 269, 20: 270, 21: 271, 22: 272, 23: 273, 24: 274, 25: 275, 26: 276, 27: 277, 28: 278, 29: 280, 30: 281, 31: 285}
for r, ar in AROW.items():
    x = set_cell(x, f'D{r}', cF(f'D{r}', f'Assumptions!K{ar}', 1610))
    x = set_cell(x, f'E{r}', cF(f'E{r}', f'Assumptions!L{ar}', 1610))
x = set_cell(x, 'D32', cF('D32', 'SUM(D15:D31)', 1611)); x = set_cell(x, 'E32', cF('E32', 'SUM(E15:E31)', 1611))
for r in list(range(34, 39)) + [39, 41, 42, 44]:
    st = style_of(x, f'D{r}')
    if st is not None: x = set_cell(x, f'E{r}', f'<c r="E{r}" s="{st}"/>')
MAP = {16: 'Jaigarh Port', 17: 'Dharamtar Port', 18: 'South West Port, Goa', 19: 'Paradip Iron Ore Terminal', 20: 'Paradip East Quay Coal Terminal',
       21: 'Ennore Coal Terminal', 22: 'Ennore Bulk Terminal', 23: 'New Mangalore Coal Terminal', 24: 'New Mangalore Container Terminal', 25: 'PNP Port',
       26: 'Fujairah Liquid Terminal', 27: 'Tuticorin Dry Bulk Terminal (NCB-III)', 28: 'JNPA Liquid Terminal', 29: 'Jatadhar Port', 30: 'Slurry Pipeline Phase I',
       31: 'Kolkata Container Terminal (NSD berths 7-8)', 34: 'Kolkata Container Terminal 2 (outer terminal + berths 1-5)', 35: 'Murbe Port',
       36: 'Oman Port (Ash Shiwaymiyyah)', 37: 'Ramayapatnam Port', 38: 'Keni Port'}
for r in range(13, 53):
    for c in 'QRS':
        if re.search(rf'<c r="{c}{r}"', x) and r not in (11, 12):
            x = set_cell(x, f'{c}{r}', cE(f'{c}{r}', style_of(x, f'P{r}') or 0))
for r, labn in MAP.items():
    an = anchors[labn]; q = f"'{an['sheet']}'!" if ' ' in an['sheet'] else f"{an['sheet']}!"
    x = set_cell(x, f'Q{r}', cF(f'Q{r}', f'{q}${an["VC"]}${an["pirr"]}', sotp_pct))
    x = set_cell(x, f'R{r}', cF(f'R{r}', f'{q}${an["VC"]}${an["eirr"]}', sotp_pct))
    x = set_cell(x, f'S{r}', cF(f'S{r}', f'{q}${an["VC"]}${an["cumf"]}', sotp_num))
for r in (15, 41):
    for c in 'QRS': x = set_cell(x, f'{c}{r}', cT(f'{c}{r}', 'n.a.', sotp_txt))
for r in (14, 33, 40):
    st = style_of(x, f'B{r}')
    for c in 'QRS': x = set_cell(x, f'{c}{r}', cE(f'{c}{r}', st or 0))
for r in (32, 39, 42, 44):
    st = style_of(x, f'P{r}') or style_of(x, f'O{r}')
    for c in 'QRS': x = set_cell(x, f'{c}{r}', cE(f'{c}{r}', st or 0))
wr(sp, x)

# ---------------------------------------------------------------- finalize
wr(X('xl', 'styles.xml'), sty)
wr(X('xl', 'workbook.xml'), re.sub(r'<calcPr ([^>]*?)/>', lambda m: '<calcPr ' + re.sub(r'\s*fullCalcOnLoad="[^"]*"', '', m.group(1)) + ' fullCalcOnLoad="1"/>', wbx))
cc = X('xl', 'calcChain.xml')
if os.path.exists(cc): os.remove(cc)
wr(X('xl', '_rels', 'workbook.xml.rels'), re.sub(r'<Relationship [^>]*calcChain[^>]*/>', '', rd(X('xl', '_rels', 'workbook.xml.rels'))))
CT = re.sub(r'<Override [^>]*calcChain[^>]*/>', '', CT)
wr(X('[Content_Types].xml'), CT)
json.dump(anchors, open(os.path.join(os.path.dirname(os.path.abspath(D)), 'anchors3.json'), 'w'), indent=1)
print('done')
