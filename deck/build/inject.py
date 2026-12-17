import openpyxl, re, sys, os, zipfile, shutil
from xml.sax.saxutils import escape
CL, ORIG = sys.argv[1], sys.argv[2]
of = openpyxl.load_workbook(ORIG); ov = openpyxl.load_workbook(ORIG, data_only=True)
tmp = CL + '.dir'; shutil.rmtree(tmp, ignore_errors=True)
with zipfile.ZipFile(CL) as z: z.extractall(tmp)
wbx = open(f'{tmp}/xl/workbook.xml').read(); rels = open(f'{tmp}/xl/_rels/workbook.xml.rels').read()
rid = {}
for m in re.finditer(r'<Relationship [^>]*>', rels):
    t = m.group(0); rid[re.search(r'Id="([^"]+)"', t).group(1)] = re.search(r'Target="([^"]+)"', t).group(1)
n = skipped = 0
for name, r in re.findall(r'<sheet [^>]*name="([^"]+)"[^>]*r:id="([^"]+)"', wbx):
    name = name.replace('&amp;', '&')
    if name not in of.sheetnames: continue
    p = f'{tmp}/xl/' + rid[r].lstrip('/').replace('xl/', '')
    x = open(p, encoding='utf-8').read()
    wf, wv = of[name], ov[name]
    def rep(m):
        global n, skipped
        ref, attrs, f, rest = m.group(1), m.group(2), m.group(3), m.group(4)
        o = wf[ref].value; o = o.text if hasattr(o, 'text') else o
        if not (isinstance(o, str) and o.startswith('=') and o[1:] == f.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>').replace('&quot;', '"')):
            skipped += 1; return m.group(0)
        val = wv[ref].value
        if val is None or (isinstance(val, str) and val.startswith('#')): skipped += 1; return m.group(0)
        attrs2 = re.sub(r'\s*t="[^"]*"', '', attrs)
        if isinstance(val, bool): out = f'<c r="{ref}"{attrs2} t="b"><f>{f}</f><v>{int(val)}</v></c>'
        elif isinstance(val, (int, float)): out = f'<c r="{ref}"{attrs2}><f>{f}</f><v>{repr(float(val)) if isinstance(val, float) else val}</v></c>'
        else: out = f'<c r="{ref}"{attrs2} t="str"><f>{f}</f><v>{escape(str(val))}</v></c>'
        n += 1; return out
    x = re.sub(r'<c r="([A-Z]+\d+)"([^>]*)><f>([^<]*)</f>(.*?)</c>', rep, x, flags=re.S)
    open(p, 'w', encoding='utf-8').write(x)
os.remove(CL)
with zipfile.ZipFile(CL, 'w', zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(tmp):
        for fn in files:
            full = os.path.join(root, fn); z.write(full, os.path.relpath(full, tmp))
shutil.rmtree(tmp)
print('cached values set from original Excel:', n, '| left as recalculated:', skipped)
