"""Copy the C&I Database 'Captive' sheet into India_Power_Sector_DataBase_v2 and anchor FY25 on CEA provisional actuals."""
import sys, re, zipfile, copy
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/patch')
from lxml import etree
from xlsxpatch import Book, NS, RNS, PR, CT, q
from openpyxl.utils import get_column_letter as gl, column_index_from_string as ci

SRC = '/tmp/claude-0/s/825975579187/scratchpad/ci/ci.xlsx'
BASE = sys.argv[1]
OUT = sys.argv[2]
NAME = 'Captive'

src = zipfile.ZipFile(SRC)
sx = etree.fromstring(src.read('xl/worksheets/sheet1.xml'))
sst = etree.fromstring(src.read('xl/sharedStrings.xml'))
sis = sst.findall(q('si'))
sst_styles = etree.fromstring(src.read('xl/styles.xml'))

b = Book(BASE)
T = b.styles

# ---------------- style mapping ----------------
def kids(root, tag):
    el = root.find(q(tag)); return list(el) if el is not None else []

s_fonts, s_fills, s_borders, s_xfs = kids(sst_styles, 'fonts'), kids(sst_styles, 'fills'), kids(sst_styles, 'borders'), kids(sst_styles, 'cellXfs')
s_nf = {int(n.get('numFmtId')): n.get('formatCode') for n in kids(sst_styles, 'numFmts')}
dedupe = {}
def add_part(tag, el):
    key = (tag, etree.tostring(el))
    if key in dedupe: return dedupe[key]
    parent = T.find(q(tag)); parent.append(copy.deepcopy(el)); parent.set('count', str(len(parent)))
    dedupe[key] = len(parent) - 1; return dedupe[key]

xf_map = {}
def map_xf(i):
    i = int(i)
    if i in xf_map: return xf_map[i]
    xf = copy.deepcopy(s_xfs[i])
    xf.set('fontId', str(add_part('fonts', s_fonts[int(xf.get('fontId', 0))])))
    xf.set('fillId', str(add_part('fills', s_fills[int(xf.get('fillId', 0))])))
    xf.set('borderId', str(add_part('borders', s_borders[int(xf.get('borderId', 0))])))
    nid = int(xf.get('numFmtId', 0))
    if nid >= 164: xf.set('numFmtId', str(b.numfmt(s_nf[nid])))
    xf.set('xfId', '0')
    parent = T.find(q('cellXfs')); parent.append(xf); parent.set('count', str(len(parent)))
    xf_map[i] = len(parent) - 1; return xf_map[i]

for col in sx.find(q('cols')):
    if col.get('style'): col.set('style', str(map_xf(col.get('style'))))

# ---------------- cells ----------------
EXT = re.compile(r"\[1\]|'Solar & Wind Capacity'")
frozen = []
sd = sx.find(q('sheetData'))
for row in sd:
    if row.get('s'): row.set('s', str(map_xf(row.get('s'))))
    for c in row:
        if c.get('s'): c.set('s', str(map_xf(c.get('s'))))
        f = c.find(q('f'))
        if f is not None and f.text and EXT.search(f.text):
            assert f.get('t') != 'shared'
            frozen.append((c.get('r'), f.text)); c.remove(f)
        if c.get('t') == 's':
            v = c.find(q('v')); si = sis[int(v.text)]; c.remove(v)
            c.set('t', 'inlineStr'); is_ = etree.SubElement(c, q('is'))
            for ch in si: is_.append(copy.deepcopy(ch))
print('frozen to values:', len(frozen))

# sheet-level cleanup: drop selection/tab flags, re-point legacy drawing
sv = sx.find(q('sheetViews'))[0]
if 'tabSelected' in sv.attrib: del sv.attrib['tabSelected']
ld = sx.find(q('legacyDrawing')); ld.set(f'{{{RNS}}}id', 'rId1')

# ---------------- register sheet ----------------
b.add_sheet(NAME)
path = b.sheet_path(NAME)
b.sheets[path] = sx
n = 1
while f'xl/comments{n}.xml' in b.files: n += 1
vn = 1
while f'xl/drawings/vmlDrawing{vn}.vml' in b.files: vn += 1

# comments: keep the 85 source notes; threaded comment folded into its legacy fallback
cm = src.read('xl/comments1.xml').decode()
tc = etree.fromstring(src.read('xl/threadedComments/threadedComment1.xml'))
TNS = 'http://schemas.microsoft.com/office/spreadsheetml/2018/threadedcomments'
for t in tc.findall(f'{{{TNS}}}threadedComment'):
    txt = t.find(f'{{{TNS}}}text').text
    esc = txt.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    cm = re.sub(rf'(<comment ref="{t.get("ref")}"[^>]*><text>).*?(</text></comment>)', lambda m: m.group(1) + f'<t xml:space="preserve">{esc}</t>' + m.group(2), cm, flags=re.S)
cm = cm.replace('<author>tc={90EE40C8-020A-4C3B-9A19-5FBCD0D0DA89}</author>', '<author>Bharanidhar Vijaykumar</author>')

# update notes on the FY25 cells that now carry actuals
def set_note(ref, text):
    global cm
    esc = text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    new, k = re.subn(rf'(<comment ref="{ref}"[^>]*><text>).*?(</text></comment>)', lambda m: m.group(1) + f'<r><rPr><sz val="9"/><color indexed="81"/><rFont val="Tahoma"/><family val="2"/></rPr><t xml:space="preserve">{esc}</t></r>' + m.group(2), cm, flags=re.S)
    assert k == 1, ref; cm = new
set_note('AB148', 'FY25 now anchored on CEA provisional actual (Dec-2026 update): Utilities sales = FY25 total consumption actual (AB164, from input AN168) less the non-utilities estimate (AB159). FY26 (AC148) now holds the FY25 implied eliminated ratio (AB150) instead of FY24.')
set_note('AB164', 'FY25 = CEA provisional actual, 1,623 TWh total electricity consumption incl. non-utilities (input AN168). Source: BEE/CLASP report, May 2026, citing CEA provisional data for FY2024-25. FY26 (AC164) now holds the FY25 eliminated ratio (AB165).')
set_note('AB168', 'FY25 Domestic = FY24 CEA domestic (AA186) grown at the FY25 residential growth published by BEE (409/375 TWh = +9.1%, inputs AN169:AN171). Growth is used rather than 409 TWh directly because BEE\'s FY24 base (375) differs from CEA GR Table 9.1 (369). Other categories: FY25 total less domestic, split at the FY24 non-domestic mix (CEA has not published the FY25 category split; BEE only gives rounded % shares). FY26 rows now use the FY25 mix.')
b.files[f'xl/comments{n}.xml'] = cm.encode(); b.order.append(f'xl/comments{n}.xml')

vml = src.read('xl/drawings/vmlDrawing1.vml').decode()
used = set()
for k, v in b.files.items():
    if k.endswith('.vml'): used |= {int(x) for x in re.findall(rb'data="(\d+)"', v)}
newid = max(used) + 10
vml = vml.replace('data="3"', f'data="{newid}"')
vml = re.sub(r'_x0000_s(\d+)', lambda m: f'_x0000_s{newid*1024 + int(m.group(1)) - 3072}', vml)
b.files[f'xl/drawings/vmlDrawing{vn}.vml'] = vml.encode(); b.order.append(f'xl/drawings/vmlDrawing{vn}.vml')

relp = path.replace('worksheets/', 'worksheets/_rels/') + '.rels'
b.files[relp] = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="{PR}">'
                 f'<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/vmlDrawing" Target="../drawings/vmlDrawing{vn}.vml"/>'
                 f'<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/comments" Target="../comments{n}.xml"/></Relationships>').encode()
b.order.append(relp)
o = etree.SubElement(b.ct, f'{{{CT}}}Override'); o.set('PartName', f'/xl/comments{n}.xml')
o.set('ContentType', 'application/vnd.openxmlformats-officedocument.spreadsheetml.comments+xml')

# ---------------- FY25 actuals ----------------
blue = b.style(color='0000FF', fmt='#,##0')
blue1 = b.style(color='0000FF', fmt='#,##0.0')
blk_pct = b.style(fmt='0.0%')
bold = b.style(bold=True)
txt = b.style()
note = b.style(italic=True, color='595959')
blk = b.style(fmt='#,##0')

# widen AM for the input labels: split the B:XFD col range
cols = sx.find(q('cols')); last = cols[-1]
assert last.get('min') == '2' and last.get('max') == '16384'
last.set('max', '38')
for mn, mx, w in ((39, 39, '58'), (40, 16384, last.get('width'))):
    e = copy.deepcopy(last); e.set('min', str(mn)); e.set('max', str(mx)); e.set('width', w)
    if mn == 39: e.set('customWidth', '1')
    cols.append(e)

S = NAME
b.set_cell(S, 'AM166', string='FY25 actual inputs (CEA provisional) – Dec-2026 update', style=bold)
b.set_cell(S, 'AM167', string='Total electricity consumption incl. non-utilities, FY25, MU', style=txt)
b.set_cell(S, 'AN167', value=1623000, style=blue)
b.set_cell(S, 'AM168', string='Residential consumption FY24, TWh (BEE basis)', style=txt)
b.set_cell(S, 'AN168', value=375, style=blue1)
b.set_cell(S, 'AM169', string='Residential consumption FY25, TWh (BEE basis)', style=txt)
b.set_cell(S, 'AN169', value=409, style=blue1)
b.set_cell(S, 'AM170', string='Residential growth FY25 (applied to CEA domestic)', style=txt)
b.set_cell(S, 'AN170', formula='AN169/AN168-1', style=blk_pct)
b.set_cell(S, 'AM171', string='Source: BEE/CLASP report (May 2026) citing CEA provisional data for FY2024-25.', style=note)
b.set_cell(S, 'AM172', string='CEA has not published the FY25 category split: non-domestic categories use the FY24 mix.', style=note)
b.set_cell(S, 'AM173', string='Check: FY25 total (AB192) less input (nil expected)', style=txt)
b.set_cell(S, 'AN173', formula='AB192-AN167', style=blk)

b.set_cell(S, 'AB164', formula='$AN$167')
b.set_cell(S, 'AB148', formula='IF(COUNT(AB164,AB159)<2," ",AB164-AB159)')
b.set_cell(S, 'AB168', formula='AA186*(1+$AN$170)-AB177')
for r in range(169, 174):
    b.set_cell(S, f'AB{r}', formula=f'AA{r}/(AA$174-AA$168)*(AB$148-AB$168)')
# FY26 estimate rolls forward from the FY25 actual
b.set_cell(S, 'AC148', formula='IF(COUNT(AC144,$AB$150)<2," ",AC144*(1-$AB$150))')
b.set_cell(S, 'AC164', formula='IF(COUNT(AC162,$AB$165)<2," ",AC162*(1-$AB$165))')
for r in range(168, 174):
    b.set_cell(S, f'AC{r}', formula=f'AB{r}/AB$174*$AC$148')
# keep cached values: the source has circular FY27P+ captive formulas (iterate=1) that hold their cached values
# frozen cells keep their cached value

# ---------------- S1_Consumption_Mix / S1_Industrial_Captive now link to Captive ----------------
M = 'S1_Consumption_Mix'
link = {5: 186, 6: 187, 7: 188, 8: 189, 9: 190, 11: 192}
fycol = dict(zip('EFGHIJK', ['U', 'V', 'W', 'X', 'Y', 'Z', 'AA']))
for r, cr in link.items():
    for c, cc in fycol.items():
        b.set_cell(M, f'{c}{r}', formula=f"Captive!{cc}{cr}/1000")
    b.set_cell(M, f'L{r}', formula=f"Captive!AB{cr}/1000", style=b.style(fmt='#,##0.0_);(#,##0.0)'))
    b.set_cell(M, f'M{r}', formula=f"Captive!AC{cr}/1000")
for r in list(range(3, 12)) + list(range(13, 21)):
    if b.get_cell(M, f'N{r}') is not None: b.get_cell(M, f'N{r}').getparent().remove(b.get_cell(M, f'N{r}'))
for r in (3, 13):
    b.set_cell(M, f'L{r}', string='FY25 (CEA prov.)'); b.set_cell(M, f'M{r}', string='FY26E')
b.set_cell(M, 'B2', string='All values link to the Captive sheet (CEA General Review Tables 9.1/9.3A, utilities + non-utilities). FY25: CEA provisional total and residential growth; other FY25 categories and FY26 estimated (shaded).')
b.set_cell(M, 'B31', string='FY25: total 1,623bn units is CEA provisional (via BEE, May 2026); domestic grown at BEE residential growth (+9.1%); other categories at FY24 non-domestic mix.')
b.set_cell(M, 'B32', string='FY26E: Captive sheet estimate = FY26 generation x (1 – FY25 eliminated ratio), FY25 category mix.')

I = 'S1_Industrial_Captive'
for c, cc in zip('EFGHIJKL', ['V', 'W', 'X', 'Y', 'Z', 'AA', 'AB', 'AC']):
    b.set_cell(I, f'{c}5', formula=f"(Captive!{cc}170-Captive!{cc}156)/1000")
    b.set_cell(I, f'{c}6', formula=f"Captive!{cc}156/1000")
    b.set_cell(I, f'{c}7', formula=f"Captive!{cc}159/1000")
b.set_cell(I, 'B2', string='Links to the Captive sheet: grid industry without captive = row 170 – row 156; grid imports by captive users = row 156; captive self-generation = row 159. FY25–FY26 per Avendus Spark Research (channel checks), treated as actuals.')

# ---------------- change log ----------------
L = 'S1_Change_Log'
ws = b.sheet(L); last_row = max(int(r.get('r')) for r in ws.find(q('sheetData')))
st = b.get_cell(L, f'B{last_row}').get('s')
LOG = [
    ('Captive', 'whole sheet', 'Copied from CI_Database_1.xlsx (Captive sheet): all values, formulas, formats and 85 source notes.',
     'Consumption by category / captive data now lives in this database (user request).'),
    ('Captive', 'AD17:AI26, AB46:AC47', f'{len(frozen)} cells converted from formulas to values',
     "They linked to another workbook ('Model with Storage', FY27P+ additions) and to the C&I sheet 'Solar & Wind Capacity'; neither exists here."),
    ('Captive', 'AM166:AN173', 'New FY25 actual input block: total 1,623,000 MU; BEE residential 375 to 409 TWh', 'CEA provisional FY25 actuals (BEE/CLASP report, May 2026)'),
    ('Captive', 'AB148, AB164, AB168:AB173', 'FY25 now actual-anchored: total = 1,623,000 MU; domestic = FY24 × BEE residential growth; others at FY24 non-domestic mix',
     'Was estimate: FY25 generation × FY24 loss ratio, FY24 mix (1,615,738 MU). CEA FY25 category split not yet published.'),
    ('Captive', 'AC148, AC164, AC168:AC173', 'FY26E now rolls forward from FY25 (FY25 eliminated ratio and mix) instead of FY24',
     'Keep the estimate anchored on the latest actual year'),
    ('S1_Consumption_Mix', 'E5:M11', 'Values replaced with links to the Captive sheet; FY25E (C&I DB) column removed', 'Single source for consumption data'),
    ('S1_Industrial_Captive', 'E5:L7', 'Hardcoded values replaced with links to the Captive sheet', 'Single source; FY24 ties to the old values (321/129/190bn units)'),
    ('All S1_ sheets', 'layout', 'Reformatted to the house layout of this database: red notes rows 1–2, FY header row 3 from column E, bold underlined block titles in column B, Arial 9, #,##0 formats, gridlines off, frozen panes', 'Consistency with the original sheets (user request)'),
]
for i, rec in enumerate(LOG):
    for j, v in enumerate(rec): b.set_cell(L, f'{gl(2+j)}{last_row+1+i}', string=v, style=int(st))

b.save(OUT)
print('saved', OUT)
