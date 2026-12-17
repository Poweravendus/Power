"""Clean-up pass on the unzipped model: AI-style notes, 'Source' comments, Excel error cells."""
import re, os, sys, json
import openpyxl
D = sys.argv[1]; ORIG = sys.argv[2]
X = lambda *p: os.path.join(D, *p)
rd = lambda p: open(p, encoding='utf-8').read()
def wr(p, s): open(p, 'w', encoding='utf-8').write(s)

wb = rd(X('xl', 'workbook.xml')); rels = rd(X('xl', '_rels', 'workbook.xml.rels'))
rid = {}
for m in re.finditer(r'<Relationship [^>]*>', rels):
    t = m.group(0); rid[re.search(r'Id="([^"]+)"', t).group(1)] = re.search(r'Target="([^"]+)"', t).group(1)
SF = {n.replace('&amp;', '&'): X('xl', rid[i]) for n, i in re.findall(r'<sheet [^>]*name="([^"]+)"[^>]*r:id="([^"]+)"', wb)}

# ---------------- shared strings
ssp = X('xl', 'sharedStrings.xml'); ss = rd(ssp)
items = re.findall(r'<si>.*?</si>', ss, re.S)
def si_text(si): return ''.join(re.findall(r'<t[^>]*>(.*?)</t>', si, re.S))
from xml.sax.saxutils import escape, unescape
texts = [unescape(si_text(s)) for s in items]
RELABEL = {
 'Check: CF closing cash - BS cash (row 105)': 'Check: CF closing cash vs BS cash',
 'Steady-state ROCE on project cost, FY32E (EBITDA less project-table depreciation, post-tax / project cost)': 'Steady-state ROCE on project cost, FY32E',
 'Steady-state ROCE on project cost, FY33E (EBITDA less project-table depreciation, post-tax / project cost)': 'Steady-state ROCE on project cost, FY33E',
 'Volume cap = capacity x max(cap utilisation, FY32E utilisation)': 'Volume cap, MT',
 'Growth capex (Assumptions project table)': 'Growth capex',
 'Volume growth from FY33E = historical CAGR (floor 0%)': 'Volume growth from FY33E',
 'FCFF (EBITDA - tax - capex)': 'FCFF',
 'Discount factor (WACC, to valuation date)': 'Discount factor',
 'Depreciation (straight line to concession end)': 'Depreciation',
 'Enterprise value (sum of PV), Rs mn': 'Enterprise value, Rs mn',
 'Slurry Pipeline Phase I (projections only - no filing)': 'Slurry Pipeline Phase I',
 'Oman Port (projections only - no filing)': 'Oman Port',
 'Memo: TP at 18x FY29E EBITDA (Valuation sheet), Rs': 'TP at 18x FY29E EBITDA, Rs',
 'Memo: Two-stage DCF value, Rs': 'Two-stage DCF value, Rs',
 'Memo: SOTP target price (EV/EBITDA), Rs': 'SOTP target price (EV/EBITDA), Rs',
 'EV/EBITDA on FY29E; post-FY28 capex not deducted (growth beyond FY29 not valued)': 'EV/EBITDA on FY29E',
 'Rs mn unless stated. Blue = input. Valued at 31-Mar of the valuation year (key inputs below).': 'Rs mn',
 'Return ratios (Consol rows 218-226 layout; rows 218-226 here hold project schedules)': 'Return ratios',
 'Volumes, MT (capacity × utilisation × days operational / 365)': 'Volumes, MT',
 'GST credit utilised (total GST ÷ recovery years × days operational / 365)': 'GST credit utilised',
 'Debt drawn (gross block × debt share + GST × GST debt share)': 'Debt drawn',
 'Memo: Phase 1 debt drawn, cumulative': 'Phase 1 debt drawn, cumulative',
 'ROCE of subsidiaries - first two years of operation (actuals to FY26; standalone filings)': 'ROCE of subsidiaries – first two years of operation',
}
changed = 0
for i, t in enumerate(texts):
    nt = RELABEL.get(t.strip())
    if nt:
        items[i] = f'<si><t xml:space="preserve">{escape(nt)}</t></si>'; changed += 1
head = ss[:ss.index('<si>')] if '<si>' in ss else ss
ss = head + ''.join(items) + '</sst>'
wr(ssp, ss)
print('relabelled shared strings:', changed)

# ---------------- clear note cells
CLEAR = {'SOTP': [f'B{r}' for r in range(54, 69)],
         'DCF': [f'M{r}' for r in range(60, 82)] + [f'B{r}' for r in range(85, 90)] + ['D57'],
         'ROCE Summary': [f'M{r}' for r in range(5, 22)] + ['B23', 'B24', 'B25'],
         'Ramayapatnam Valuation': ['B3', 'B4']}
def clear_cell(x, ref):
    m = re.search(rf'<c r="{ref}"([^>]*?)(/>|>(.*?)</c>)', x, re.S)
    if not m: return x, False
    attrs = re.sub(r'\s*t="[^"]*"', '', m.group(1))
    if m.group(2) != '/>' and '<f' in (m.group(3) or ''):
        return x, False          # never clear a formula cell
    return x[:m.start()] + f'<c r="{ref}"{attrs}/>' + x[m.end():], True
for sh, refs in CLEAR.items():
    p = SF[sh]; x = rd(p); n = 0
    for ref in refs:
        x, ok = clear_cell(x, ref); n += ok
    wr(p, x); print('cleared', n, 'note cells in', sh)

# ---------------- comments authored "Source"
CT = rd(X('[Content_Types].xml'))
removed = 0
for sh, p in SF.items():
    srel = os.path.join(os.path.dirname(p), '_rels', os.path.basename(p) + '.rels')
    if not os.path.exists(srel): continue
    r = rd(srel)
    cm = re.search(r'<Relationship [^>]*Target="\.\./(comments\d+\.xml)"[^>]*/>', r)
    vm = re.search(r'<Relationship [^>]*Id="([^"]+)"[^>]*Target="\.\./drawings/(vmlDrawing\d+\.vml)"[^>]*/>', r) or \
         re.search(r'<Relationship [^>]*Target="\.\./drawings/(vmlDrawing\d+\.vml)"[^>]*Id="([^"]+)"[^>]*/>', r)
    if not cm: continue
    cp = X('xl', cm.group(1)); c = rd(cp)
    authors = re.findall(r'<author>(.*?)</author>', c)
    src_ids = {i for i, a in enumerate(authors) if a == 'Source'}
    if not src_ids: continue
    comments = re.findall(r'<comment [^>]*>.*?</comment>', c, re.S)
    keep = [k for k in comments if int(re.search(r'authorId="(\d+)"', k).group(1)) not in src_ids]
    gone = [re.search(r'ref="([A-Z]+)(\d+)"', k).groups() for k in comments if k not in keep]
    removed += len(gone)
    vname = [g for g in (vm.groups() if vm else ()) if g.endswith('.vml')][0] if vm else None
    vp = X('xl', 'drawings', vname) if vname else None
    if not keep:
        # drop comments part, vml part, rels and legacyDrawing
        os.remove(cp)
        CT = re.sub(rf'<Override PartName="/xl/{cm.group(1)}"[^>]*/>', '', CT)
        r = re.sub(rf'<Relationship [^>]*Target="\.\./{cm.group(1)}"[^>]*/>', '', r)
        if vp and os.path.exists(vp):
            os.remove(vp)
            r = re.sub(rf'<Relationship [^>]*Target="\.\./drawings/{vname}"[^>]*/>', '', r)
            sx = rd(p); sx = re.sub(r'<legacyDrawing [^>]*/>', '', sx); wr(p, sx)
        wr(srel, r)
    else:
        c = re.sub(r'<commentList>.*</commentList>', '<commentList>' + ''.join(keep) + '</commentList>', c, flags=re.S)
        wr(cp, c)
        if vp:
            v = rd(vp)
            for col, row in gone:
                ci = 0
                for ch in col: ci = ci * 26 + ord(ch) - 64
                v = re.sub(rf'<v:shape [^>]*>(?:(?!</v:shape>).)*<x:Row>{int(row) - 1}</x:Row>\s*<x:Column>{ci - 1}</x:Column>.*?</v:shape>', '', v, flags=re.S)
            wr(vp, v)
wr(X('[Content_Types].xml'), CT)
print('removed Source comments:', removed)

# ---------------- Excel error cells (cached in the original) -> IFERROR / clear constants
o = openpyxl.load_workbook(ORIG, data_only=True)
fixed = cleared = 0
for ws in o.worksheets:
    errs = [c.coordinate for row in ws.iter_rows() for c in row if isinstance(c.value, str) and re.fullmatch(r'#(DIV/0!|N/A|NUM!|VALUE!|REF!|NAME\?|NULL!)', c.value)]
    if not errs: continue
    p = SF[ws.title]; x = rd(p)
    masters = {}
    for ref in errs:
        m = re.search(rf'<c r="{ref}"([^>]*?)(/>|>(.*?)</c>)', x, re.S)
        if not m: continue
        inner = m.group(3) or ''
        if 'vm="' in m.group(1):
            continue            # Excel rich data type (e.g. Stocks) - stored as #VALUE! on disk, not an error
        fm = re.search(r'<f([^>]*)>([^<]*)</f>', inner)
        fs = re.search(r'<f t="shared"[^>]*si="(\d+)"[^>]*/>', inner)
        if fm and 'IFERROR(' not in fm.group(2)[:8]:
            new_inner = inner.replace(fm.group(0), f'<f{fm.group(1)}>IFERROR({fm.group(2)},"")</f>')
            new_inner = re.sub(r'<v>[^<]*</v>', '', new_inner)
            attrs = re.sub(r'\s*t="e"', '', m.group(1))
            x = x[:m.start()] + f'<c r="{ref}"{attrs}>{new_inner}</c>' + x[m.end():]; fixed += 1
        elif fs:
            masters[fs.group(1)] = True
            attrs = re.sub(r'\s*t="e"', '', m.group(1))
            x = x[:m.start()] + f'<c r="{ref}"{attrs}>{re.sub(r"<v>[^<]*</v>", "", inner)}</c>' + x[m.end():]; fixed += 1
        elif not fm:
            attrs = re.sub(r'\s*t="[^"]*"', '', m.group(1))
            x = x[:m.start()] + f'<c r="{ref}"{attrs}/>' + x[m.end():]; cleared += 1
    for si in masters:
        mm = re.search(rf'<f t="shared"([^>]*?)si="{si}"([^>]*)>([^<]+)</f>', x)
        if mm and not mm.group(3).startswith('IFERROR('):
            x = x[:mm.start()] + f'<f t="shared"{mm.group(1)}si="{si}"{mm.group(2)}>IFERROR({mm.group(3)},"")</f>' + x[mm.end():]
    wr(p, x)
print('error cells wrapped in IFERROR:', fixed, '; error constants cleared:', cleared)
