"""Sheet-level clean-up of the demand-supply model at XML level.

usage: python3 -I cleanup.py SRC DST MODE [VALUES_XLSX]
MODE = main   : delete old sheets, rename Sheet1, repoint 3 charts
MODE = client : keep only Model with Storage + feeders; external-link and
                cross-sheet formulas to deleted sheets become values
"""
import sys, re, zipfile, posixpath, html

SRC, DST, MODE = sys.argv[1:4]
VALS = sys.argv[4] if len(sys.argv) > 4 else None

z = zipfile.ZipFile(SRC)
files = {n: z.read(n) for n in z.namelist()}
order = z.namelist()
T = lambda n: files[n].decode('utf8')
def W(n, s): files[n] = s.encode('utf8')

wb = T('xl/workbook.xml')
wbrels = T('xl/_rels/workbook.xml.rels')
rid2t = {m.group(1): m.group(2) for m in re.finditer(r'<Relationship [^>]*?Id="([^"]+)"[^>]*?Target="([^"]+)"', wbrels)}
rid2t.update({m.group(2): m.group(1) for m in re.finditer(r'<Relationship [^>]*?Target="([^"]+)"[^>]*?Id="([^"]+)"', wbrels)})
sheets = re.findall(r'(<sheet [^>]*?name="([^"]+)"[^>]*?r:id="([^"]+)"[^>]*/>)', wb)
names = [html.unescape(n) for _, n, _ in sheets]
sheetfile = {html.unescape(n): 'xl/' + rid2t[r] for _, n, r in sheets}

if MODE == 'main':
    delete = ['Model without Storage', 'Charts without storage', 'Sheet4']
    rename = {'Sheet1': 'Thermal Equipment'}
else:
    keep = ['Model with Storage', 'Under Construction Power Plants', 'PLFs']
    delete = [n for n in names if n not in keep]
    rename = {}

def qn(n):  # sheet name as written in formulas
    return "'" + n.replace("'", "''") + "'" if re.search(r"[^A-Za-z0-9_]", n) else n

# ---------- values for formulas that must become constants (client) ----------
conv_count = 0
if MODE == 'client':
    import openpyxl
    V = openpyxl.load_workbook(VALS, data_only=True, keep_links=False)
    dead = [re.escape(qn(n)) + '!' for n in delete] + [re.escape(n) + '!' for n in delete]
    bad = re.compile(r"\[\d+\]|" + "|".join(dead))
    for n in names:
        if n in delete: continue
        p = sheetfile[n]; x = T(p); ws = V[n]
        # shared-formula groups whose master is converted
        conv_si = set()
        for m in re.finditer(r'<c r="([A-Z]+\d+)"[^>]*>(?:(?!</c>).)*?<f([^>]*)>([^<]*)</f>', x, re.S):
            si = re.search(r'si="(\d+)"', m.group(2))
            if si and 't="shared"' in m.group(2) and bad.search(html.unescape(m.group(3))):
                conv_si.add(si.group(1))
        def fix(m):
            global conv_count
            cell = m.group(0)
            fm = re.search(r'<f([^>]*)(?:/>|>([^<]*)</f>)', cell)
            if not fm: return cell
            attrs, ftxt = fm.group(1), html.unescape(fm.group(2) or '')
            si = re.search(r'si="(\d+)"', attrs)
            if not (bad.search(ftxt) or (si and si.group(1) in conv_si)): return cell
            ref = re.match(r'<c r="([A-Z]+\d+)"', cell).group(1)
            v = ws[ref].value
            s = re.search(r' s="(\d+)"', cell); s = f' s="{s.group(1)}"' if s else ''
            conv_count += 1
            if v is None: return f'<c r="{ref}"{s}/>'
            if isinstance(v, bool): return f'<c r="{ref}"{s} t="b"><v>{int(v)}</v></c>'
            if isinstance(v, (int, float)): return f'<c r="{ref}"{s}><v>{repr(float(v)) if isinstance(v,float) else v}</v></c>'
            if hasattr(v, 'year'):
                from openpyxl.utils.datetime import to_excel
                return f'<c r="{ref}"{s}><v>{to_excel(v)}</v></c>'
            sv = str(v)
            if sv.startswith('#'): return f'<c r="{ref}"{s} t="e"><v>{html.escape(sv)}</v></c>'
            return f'<c r="{ref}"{s} t="inlineStr"><is><t xml:space="preserve">{html.escape(sv)}</t></is></c>'
        x = re.sub(r'<c r="[A-Z]+\d+"[^>]*?(?:/>|>.*?</c>)', fix, x, flags=re.S)
        W(p, x)
    # drop external references from the workbook
    wb = re.sub(r'<externalReferences>.*?</externalReferences>', '', wb, flags=re.S)
    for rid, t in list(rid2t.items()):
        if t.startswith('externalLinks/'):
            wbrels = re.sub(r'<Relationship [^>]*Id="%s"[^>]*/>' % rid, '', wbrels)

# ---------- delete sheets ----------
old_idx = {n: i for i, n in enumerate(names)}
kept = [n for n in names if n not in delete]
new_idx = {n: i for i, n in enumerate(kept)}
for full, n, rid in sheets:
    if html.unescape(n) in delete:
        wb = wb.replace(full, '')
        wbrels = re.sub(r'<Relationship [^>]*Id="%s"[^>]*/>' % rid, '', wbrels)

# defined names: remap localSheetId, drop names tied to deleted sheets / externals
def dn(m):
    tag, body = m.group(1), m.group(2)
    ls = re.search(r'localSheetId="(\d+)"', tag)
    if ls:
        on = names[int(ls.group(1))]
        if on in delete: return ''
        tag = tag.replace(ls.group(0), f'localSheetId="{new_idx[on]}"')
    b = html.unescape(body)
    if any(qn(d) + '!' in b or d + '!' in b for d in delete): return ''
    if MODE == 'client' and (re.search(r'\[\d+\]', b) or '#REF!' in b): return ''
    return f'{tag}{body}</definedName>'
wb = re.sub(r'(<definedName [^>]*>)(.*?)</definedName>', dn, wb, flags=re.S)
wb = re.sub(r'<definedNames>\s*</definedNames>', '', wb)

# active tab = Model with Storage
act = new_idx['Model with Storage']
wb = re.sub(r'firstSheet="\d+"', 'firstSheet="0"', wb)
wb = re.sub(r'activeTab="\d+"', f'activeTab="{act}"', wb)
for n in kept:
    p = sheetfile[n]; x = T(p)
    x = re.sub(r' tabSelected="1"', '', x)
    if n == 'Model with Storage': x = x.replace('<sheetView ', '<sheetView tabSelected="1" ', 1)
    W(p, x)

# ---------- rename ----------
for a, b in rename.items():
    wb = wb.replace(f'name="{a}"', f'name="{b}"')
    for p in list(files):
        if p.endswith('.xml') and (p.startswith('xl/charts/') or p.startswith('xl/worksheets/') or p == 'xl/workbook.xml'):
            s = T(p) if p != 'xl/workbook.xml' else wb
            s2 = re.sub(r"(?<![A-Za-z0-9_'])%s!" % re.escape(a), qn(b) + '!', s)
            if p == 'xl/workbook.xml': wb = s2
            elif s2 != s: W(p, s2)

# ---------- charts on kept sheets that point to the deleted chart sheet ----------
if MODE == 'main':
    for c in ('chart55', 'chart68', 'chart107'):
        p = f'xl/charts/{c}.xml'; s = T(p)
        s = re.sub(r"<c:tx><c:strRef><c:f>'Charts without storage'![^<]*</c:f><c:strCache><c:ptCount val=\"1\"/><c:pt idx=\"0\"><c:v>([^<]*)</c:v></c:pt></c:strCache></c:strRef></c:tx>",
                   r'<c:tx><c:v>\1</c:v></c:tx>', s)
        s = s.replace("'Charts without storage'!$AW$1:$BB$1", "'Charts with Storage'!$AW$1:$BB$1").replace('<c:v>FY26E</c:v>', '<c:v>FY26</c:v>')
        assert 'Charts without storage' not in s, c
        W(p, s)

W('xl/workbook.xml', wb); W('xl/_rels/workbook.xml.rels', wbrels)

# client: remove charts (drawing anchors) on kept sheets that read deleted sheets
if MODE == 'client':
    dead = [qn(n) + '!' for n in delete] + [n + '!' for n in delete]
    for n in kept:
        sp = sheetfile[n]; srel = posixpath.join(posixpath.dirname(sp), '_rels', posixpath.basename(sp) + '.rels')
        if srel not in files: continue
        for d in re.findall(r'Target="([^"]*drawings/drawing\d+\.xml)"', T(srel)):
            dp = posixpath.normpath(posixpath.join(posixpath.dirname(sp), d))
            drel = posixpath.join(posixpath.dirname(dp), '_rels', posixpath.basename(dp) + '.rels')
            rmap = dict(re.findall(r'Id="([^"]+)"[^>]*Target="\.\./charts/(chart\d+\.xml)"', T(drel)))
            rmap.update({a: b for b, a in re.findall(r'Target="\.\./charts/(chart\d+\.xml)"[^>]*Id="([^"]+)"', T(drel))})
            dx = T(dp); drx = T(drel)
            for rid, ch in rmap.items():
                cx = T('xl/charts/' + ch)
                if any(dd in cx for dd in dead) or re.search(r'<c:f>[^<]*\[\d+\]', cx):
                    dx = re.sub(r'<xdr:(twoCellAnchor|oneCellAnchor|absoluteAnchor)\b(?:(?!</xdr:\1>).)*?r:id="%s"(?:(?!</xdr:\1>).)*?</xdr:\1>' % rid, '', dx, flags=re.S)
                    drx = re.sub(r'<Relationship [^>]*Id="%s"[^>]*/>' % rid, '', drx)
            W(dp, dx); W(drel, drx)

# ---------- drop unreachable parts ----------
def rels_of(p):
    d, b = posixpath.dirname(p), posixpath.basename(p)
    return posixpath.join(d, '_rels', b + '.rels') if p else '_rels/.rels'
reach, stack = set(), ['']
while stack:
    p = stack.pop(); rp = rels_of(p)
    if rp not in files: continue
    reach.add(rp)
    for m in re.finditer(r'<Relationship ([^>]*)/>', T(rp)):
        a = m.group(1)
        if 'TargetMode="External"' in a: continue
        t = re.search(r'Target="([^"]+)"', a).group(1)
        tp = t.lstrip('/') if t.startswith('/') else posixpath.normpath(posixpath.join(posixpath.dirname(p), t))
        if tp in files and tp not in reach:
            reach.add(tp); stack.append(tp)
reach.add('[Content_Types].xml')
removed = [p for p in files if p not in reach]
for p in removed: del files[p]
ct = T('[Content_Types].xml')
ct = re.sub(r'<Override PartName="/([^"]+)"[^>]*/>', lambda m: m.group(0) if m.group(1) in files else '', ct)
W('[Content_Types].xml', ct)

# app.xml titles
if 'docProps/app.xml' in files:
    a = T('docProps/app.xml')
    titles = ''.join(f'<vt:lpstr>{html.escape(rename.get(n, n))}</vt:lpstr>' for n in kept)
    a = re.sub(r'<TitlesOfParts>.*?</TitlesOfParts>', f'<TitlesOfParts><vt:vector size="{len(kept)}" baseType="lpstr">{titles}</vt:vector></TitlesOfParts>', a, flags=re.S)
    a = re.sub(r'<HeadingPairs>.*?</HeadingPairs>', f'<HeadingPairs><vt:vector size="2" baseType="variant"><vt:variant><vt:lpstr>Worksheets</vt:lpstr></vt:variant><vt:variant><vt:i4>{len(kept)}</vt:i4></vt:variant></vt:vector></HeadingPairs>', a, flags=re.S)
    W('docProps/app.xml', a)

with zipfile.ZipFile(DST, 'w', zipfile.ZIP_DEFLATED) as o:
    for n in order:
        if n in files: o.writestr(n, files[n])
print('kept', kept, '| removed parts', len(removed), '| formulas to values', conv_count)
