"""Client copy finishing: drop cell comments, add-in task pane, unused shared strings.
usage: python3 -I client_post.py SRC DST"""
import sys, re, zipfile, posixpath, html
SRC, DST = sys.argv[1:3]
z = zipfile.ZipFile(SRC); files = {n: z.read(n) for n in z.namelist()}; order = z.namelist()
T = lambda n: files[n].decode('utf8')
def W(n, s): files[n] = s.encode('utf8')

# 1. comments / vml / threaded comments off every sheet
for p in [n for n in files if re.match(r'xl/worksheets/sheet\d+\.xml$', n)]:
    x = re.sub(r'<legacyDrawing [^>]*/>', '', T(p)); W(p, x)
    rp = posixpath.join('xl/worksheets/_rels', posixpath.basename(p) + '.rels')
    if rp in files:
        r = re.sub(r'<Relationship [^>]*Type="[^"]*/(comments|vmlDrawing|threadedComment)"[^>]*/>', '', T(rp)); W(rp, r)
# 2. add-in task pane + persons
r = re.sub(r'<Relationship [^>]*webextensiontaskpanes[^>]*/>', '', T('_rels/.rels')); W('_rels/.rels', r)
r = re.sub(r'<Relationship [^>]*/person"[^>]*/>', '', T('xl/_rels/workbook.xml.rels')); W('xl/_rels/workbook.xml.rels', r)

# 3. shared strings: keep only used ones, re-index
ss = T('xl/sharedStrings.xml')
sis = re.findall(r'<si>.*?</si>|<si/>', ss, re.S)
used = {}
sheetps = [n for n in files if re.match(r'xl/worksheets/sheet\d+\.xml$', n)]
pat = re.compile(r'(<c [^>]*t="s"[^>]*>(?:<f[^>]*/>|<f[^>]*>[^<]*</f>)?<v>)(\d+)(</v>)')
for p in sheetps:
    for m in pat.finditer(T(p)): used.setdefault(int(m.group(2)), None)
keep = sorted(used); remap = {o: i for i, o in enumerate(keep)}
for p in sheetps:
    W(p, pat.sub(lambda m: m.group(1) + str(remap[int(m.group(2))]) + m.group(3), T(p)))
new_sis = [sis[i] for i in keep]
new_sis = [s.replace('our database', 'Avendus Spark Research') for s in new_sis]
head = re.match(r'(.*?<sst[^>]*>)', ss, re.S).group(1)
head = re.sub(r'count="\d+"', f'count="{len(new_sis)}"', head); head = re.sub(r'uniqueCount="\d+"', f'uniqueCount="{len(new_sis)}"', head)
W('xl/sharedStrings.xml', head + ''.join(new_sis) + '</sst>')

# 4. drop unreachable parts
def rels_of(p):
    return posixpath.join(posixpath.dirname(p), '_rels', posixpath.basename(p) + '.rels') if p else '_rels/.rels'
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
        if tp in files and tp not in reach: reach.add(tp); stack.append(tp)
reach.add('[Content_Types].xml')
gone = [p for p in files if p not in reach]
for p in gone: del files[p]
ct = re.sub(r'<Override PartName="/([^"]+)"[^>]*/>', lambda m: m.group(0) if m.group(1) in files else '', T('[Content_Types].xml'))
W('[Content_Types].xml', ct)
with zipfile.ZipFile(DST, 'w', zipfile.ZIP_DEFLATED) as o:
    for n in order:
        if n in files: o.writestr(n, files[n])
print('shared strings', len(sis), '->', len(new_sis), '| removed', gone)
