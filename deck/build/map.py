"""Update transplanted JSW portfolio map on slide1 (in place on given unpacked dir)."""
import copy, sys
from lxml import etree

D = sys.argv[1]
NSP = 'http://schemas.openxmlformats.org/presentationml/2006/main'
NSA = 'http://schemas.openxmlformats.org/drawingml/2006/main'
NS = {'p': NSP, 'a': NSA}
EMU = 914400
path = f'{D}/ppt/slides/slide1.xml'
t = etree.parse(path)
tree = t.find('.//p:spTree', NS)

def px(x, y):  # debug-crop pixel (150 dpi, origin 6.33in,1.2in) -> EMU
    return int((6.33 + x / 150) * EMU), int((1.2 + y / 150) * EMU)

def byid(i):
    for e in tree:
        c = e.find('.//p:cNvPr', NS)
        if c is not None and c.get('id') == str(i):
            return e

REMOVE = [1281, 1284, 1285, 1286, 1287, 1311, 1312, 1313, 1314, 1315, 1316, 1317, 1318, 1319,
          1320, 1321, 1322, 1323, 1324, 1325, 1326, 1327, 1328, 1329, 1330, 1331, 1332, 1333,
          1334, 1335, 1571, 1337, 1015]
for i in REMOVE:
    e = byid(i)
    if e is not None:
        tree.remove(e)

nid = [3000]
def newid():
    nid[0] += 1
    return nid[0]

def light_blue():
    sf = etree.Element(f'{{{NSA}}}solidFill')
    sc = etree.SubElement(sf, f'{{{NSA}}}schemeClr', val='accent6')
    etree.SubElement(sc, f'{{{NSA}}}lumMod', val='40000')
    etree.SubElement(sc, f'{{{NSA}}}lumOff', val='60000')
    return sf

def set_fill(spPr, fill):
    for tag in ('solidFill', 'noFill', 'grpFill', 'gradFill'):
        for f in spPr.findall(f'a:{tag}', NS):
            spPr.remove(f)
    geo = spPr.find('a:custGeom', NS)
    if geo is None:
        geo = spPr.find('a:prstGeom', NS)
    if geo is not None:
        geo.addnext(fill)
    else:
        xf = spPr.find('a:xfrm', NS)
        xf.addnext(fill)

# --- shade West Bengal (1042) light blue; Andhra Pradesh (group 1061) in new-asset tint
set_fill(byid(1042).find('p:spPr', NS), light_blue())
ap = [e for e in byid(1061).iter(f'{{{NSP}}}sp') if e.find('.//p:cNvPr', NS).get('id') == '1063'][0]
fill = etree.Element(f'{{{NSA}}}solidFill'); etree.SubElement(fill, f'{{{NSA}}}srgbClr', val='F6C9C9')
set_fill(ap.find('p:spPr', NS), fill)

# --- helpers to make shapes
def box(x, y, w, h, text, fill='accent2', sz=1000, txt_col=None, dash=False, outline=None):
    fillxml = (f'<a:solidFill><a:schemeClr val="{fill}"/></a:solidFill>' if not fill.startswith('#')
               else f'<a:solidFill><a:srgbClr val="{fill[1:]}"/></a:solidFill>')
    ln = '<a:ln><a:noFill/></a:ln>'
    if outline:
        ln = (f'<a:ln w="12700"><a:solidFill><a:schemeClr val="{outline}"/></a:solidFill>'
              + ('<a:prstDash val="dash"/>' if dash else '') + '</a:ln>')
    col = (f'<a:solidFill><a:schemeClr val="{txt_col}"/></a:solidFill>' if txt_col and not txt_col.startswith('#')
           else f'<a:solidFill><a:srgbClr val="{txt_col[1:]}"/></a:solidFill>' if txt_col else '')
    return etree.fromstring(f'''<p:sp xmlns:p="{NSP}" xmlns:a="{NSA}"><p:nvSpPr><p:cNvPr id="{newid()}" name="Map Box {text}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>
<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/></a:xfrm><a:prstGeom prst="roundRect"><a:avLst><a:gd name="adj" fmla="val 13331"/></a:avLst></a:prstGeom>{fillxml}{ln}</p:spPr>
<p:style><a:lnRef idx="2"><a:schemeClr val="accent1"><a:shade val="15000"/></a:schemeClr></a:lnRef><a:fillRef idx="1"><a:schemeClr val="accent1"/></a:fillRef><a:effectRef idx="0"><a:schemeClr val="accent1"/></a:effectRef><a:fontRef idx="minor"><a:schemeClr val="lt1"/></a:fontRef></p:style>
<p:txBody><a:bodyPr lIns="18288" tIns="0" rIns="18288" bIns="0" rtlCol="0" anchor="ctr"/><a:lstStyle/><a:p><a:pPr algn="ctr"/><a:r><a:rPr lang="en-US" sz="{sz}" b="1" dirty="0">{col}</a:rPr><a:t>{text}</a:t></a:r></a:p></p:txBody></p:sp>''')

def label(x, y, w, h, lines, align='r', sz=800, bold_first=False, color=None):
    runs = []
    for i, ln in enumerate(lines):
        b = ' b="1"' if (bold_first and i == 0) else ''
        c = f'<a:solidFill><a:srgbClr val="{color}"/></a:solidFill>' if color else ''
        runs.append(f'<a:r><a:rPr lang="en-US" sz="{sz}"{b} dirty="0">{c}</a:rPr><a:t>{ln}</a:t></a:r>')
        if i < len(lines) - 1:
            runs.append(f'<a:br><a:rPr lang="en-US" sz="{sz}"/></a:br>')
    return etree.fromstring(f'''<p:sp xmlns:p="{NSP}" xmlns:a="{NSA}"><p:nvSpPr><p:cNvPr id="{newid()}" name="Map Label"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>
<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>
<p:txBody><a:bodyPr wrap="square" lIns="0" tIns="0" rIns="0" bIns="0" rtlCol="0" anchor="ctr"><a:noAutofit/></a:bodyPr><a:lstStyle/><a:p><a:pPr algn="{align}"><a:lnSpc><a:spcPct val="90000"/></a:lnSpc></a:pPr>{''.join(runs)}</a:p></p:txBody></p:sp>''')

def line(x1, y1, x2, y2, color='accent4'):
    fh = ' flipH="1"' if x2 < x1 else ''
    fv = ' flipV="1"' if y2 < y1 else ''
    clr = (f'<a:schemeClr val="{color}"/>' if not color.startswith('#') else f'<a:srgbClr val="{color[1:]}"/>')
    return etree.fromstring(f'''<p:cxnSp xmlns:p="{NSP}" xmlns:a="{NSA}"><p:nvCxnSpPr><p:cNvPr id="{newid()}" name="Map Connector"/><p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr>
<p:spPr><a:xfrm{fh}{fv}><a:off x="{min(x1,x2)}" y="{min(y1,y2)}"/><a:ext cx="{abs(x2-x1)}" cy="{abs(y2-y1)}"/></a:xfrm><a:prstGeom prst="straightConnector1"><a:avLst/></a:prstGeom>
<a:ln w="9525"><a:solidFill>{clr}</a:solidFill><a:prstDash val="dash"/><a:tailEnd type="triangle" w="sm" len="sm"/></a:ln></p:spPr></p:cxnSp>''')

icon_tpl = byid(1210)
def icon(cx, cy):
    g = copy.deepcopy(icon_tpl)
    for c in g.iter(f'{{{NSP}}}cNvPr'):
        c.set('id', str(newid()))
    xf = g.find('p:grpSpPr/a:xfrm', NS)
    ext = xf.find('a:ext', NS)
    off = xf.find('a:off', NS)
    off.set('x', str(cx - int(ext.get('cx')) // 2)); off.set('y', str(cy - int(ext.get('cy')) // 2))
    return g

frame = byid(1572)
def add(e):
    frame.addprevious(e)
    return e

BW, BH = int(0.42 * EMU), int(0.24 * EMU)
# (label lines, value, kind, anchor px, new icon?)
# kinds: P=operational port, T=operational terminal, AP=awarded port, AT=awarded terminal, NEW
LEFT = [
    (['Murbe Port', '(Maharashtra)'], '33.0', 'AP', (336, 458), True),
    (['JNPA Liquid Term.', '(Maharashtra)'], '4.5', 'T', (334, 476), False),
    (['Dharamtar Port', '(Maharashtra)'], '34.0', 'P', (338, 488), False),
    (['PNP Port', '(Maharashtra)'], '8.0', 'P', (338, 500), False),
    (['Jaigarh Port', '(Maharashtra)'], '55.0', 'P', (338, 545), False),
    (['South West Port', '(Goa)'], '12.0', 'P', (348, 625), False),
    (['Keni Port', '(Karnataka)'], '30.0', 'AP', (360, 650), True),
    (['NMPT Coal Term.', '(Karnataka)'], '8.1', 'T', (376, 665), False),
    (['NMPT Cont. Term.', '(Karnataka)'], '6.0', 'T', (383, 700), False),
]
RIGHT = [
    (['Kolkata Outer Container', 'Terminal (West Bengal)'], '13.0', 'AT', (712, 420), True),
    (['Kolkata Container', 'Terminal (West Bengal)'], '6.3', 'AT', (714, 430), False),
    (['Jatadhar Port', '(Odisha)'], '30.0', 'AP', (694, 470), True),
    (['Paradip Iron Ore', 'Terminal (Odisha)'], '10.0', 'T', (690, 482), False),
    (['Paradip Coal Exports', 'Terminal (Odisha)'], '30.0', 'T', (690, 505), False),
    (['Ramayapatnam Port', '(Andhra Pradesh) – NEW'], '34.0', 'NEW', (552, 652), True),
    (['Ennore Coal Terminal', '(Tamil Nadu)'], '11.0', 'T', (515, 716), False),
    (['Ennore Bulk Terminal', '(Tamil Nadu)'], '2.0', 'T', (512, 738), False),
    (['V.O.C. Tuticorin Bulk', 'Terminal (Tamil Nadu)'], '7.0', 'AT', (482, 824), True),
]

def style(kind):
    return {
        'P': dict(fill='accent2'),
        'T': dict(fill='accent4'),
        'AP': dict(fill='accent5'),
        'AT': dict(fill='bg1', txt_col='accent4', outline='accent4', dash=True),
        'NEW': dict(fill='#CD191A'),
    }[kind]

RED = 'CD191A'
def place(items, side):
    n = len(items)
    y0, y1 = (150, 712) if side == 'L' else (436, 828)
    step = (y1 - y0) / (n - 1)
    for i, (lines, val, kind, (ax, ay), new_icon) in enumerate(items):
        yy = y0 + i * step
        if side == 'L':
            bx = 178
            bx_e, by_e = px(bx, yy)
            lx, _ = px(56, yy)
            lbl = label(lx, by_e - int(0.04 * EMU), bx_e - lx - int(0.05 * EMU), BH + int(0.08 * EMU), lines, 'r', 750)
            sx, sy = px(bx + 63, yy + 18)
        else:
            bx = 745
            bx_e, by_e = px(bx, yy)
            lx, _ = px(bx + 70, yy)
            rx, _ = px(978, yy)
            kw = dict(bold_first=True, color=RED) if kind == 'NEW' else {}
            lbl = label(lx, by_e - int(0.08 * EMU), rx - lx, BH + int(0.16 * EMU), lines, 'l', 750, **kw)
            sx, sy = px(bx, yy + 18)
        ax_e, ay_e = px(ax, ay)
        if new_icon:
            add(icon(ax_e, ay_e))
        add(line(sx, sy, ax_e, ay_e, '#CD191A' if kind == 'NEW' else 'accent4'))
        bxs = add(box(bx_e, by_e, BW, BH, val, sz=1000, **style('AP' if kind == 'NEW' else kind)))
        add(lbl)
        if kind == 'NEW':  # highlight box around the new asset
            hx, hy = bx_e - int(0.05 * EMU), by_e - int(0.07 * EMU)
            hw = rx - hx + int(0.04 * EMU)
            bxs.addprevious(etree.fromstring(f'''<p:sp xmlns:p="{NSP}" xmlns:a="{NSA}"><p:nvSpPr><p:cNvPr id="{newid()}" name="Ramayapatnam Highlight"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>
<p:spPr><a:xfrm><a:off x="{hx}" y="{hy}"/><a:ext cx="{hw}" cy="{BH + int(0.14 * EMU)}"/></a:xfrm><a:prstGeom prst="roundRect"><a:avLst><a:gd name="adj" fmla="val 10000"/></a:avLst></a:prstGeom>
<a:solidFill><a:srgbClr val="CD191A"><a:alpha val="8000"/></a:srgbClr></a:solidFill><a:ln w="19050"><a:solidFill><a:srgbClr val="CD191A"/></a:solidFill></a:ln></p:spPr>
<p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr lang="en-US"/></a:p></p:txBody></p:sp>'''))

place(LEFT, 'L')
place(RIGHT, 'R')

# --- capacity boxes (reuse 1336 for operational)
cap = byid(1336)
cap.find('.//a:t', NS).text = 'Operational capacity: 186 MTPA'
off = cap.find('p:spPr/a:xfrm/a:off', NS); ext = cap.find('p:spPr/a:xfrm/a:ext', NS)
x0, y0 = px(58, 18)
off.set('x', str(x0)); off.set('y', str(y0)); ext.set('cx', str(int(2.45 * EMU))); ext.set('cy', str(int(0.26 * EMU)))
cap.find('.//a:rPr', NS).set('sz', '1000')
cap2 = copy.deepcopy(cap)
cap2.find('.//p:cNvPr', NS).set('id', str(newid()))
cap2.find('.//a:t', NS).text = 'Under development: ~180 MTPA*'
cap2.find('p:spPr/a:xfrm/a:off', NS).set('y', str(y0 + int(0.31 * EMU)))
cap2.find('p:spPr/a:solidFill/a:schemeClr', NS).set('val', 'accent4')
cap.addnext(cap2)

# --- Oman in the inset
fl = byid(1569); fb = byid(1570); td = byid(1567)
om_l = copy.deepcopy(fl); om_b = copy.deepcopy(fb); om_t = copy.deepcopy(td)
for e, dyy in ((om_l, 0.27), (om_b, 0.27), (om_t, 0.22)):
    e.find('.//p:cNvPr', NS).set('id', str(newid()))
    o = e.find('p:spPr/a:xfrm/a:off', NS)
    o.set('y', str(int(o.get('y')) + int(dyy * EMU)))
om_l.find('.//a:t', NS).text = 'Oman Port'
om_b.find('.//a:t', NS).text = '27.0'
om_b.find('p:spPr/a:solidFill/a:schemeClr', NS).set('val', 'accent5')
o = om_t.find('p:spPr/a:xfrm/a:off', NS); o.set('x', str(int(o.get('x')) + int(0.03 * EMU)))
for e in (om_t, om_l, om_b):
    fb.addnext(e)

# --- legend (two rows) + footnote, bottom-left
lx, ly = px(58, 790)
items = [('MT', 'P', 'Port'), ('MT', 'T', 'Terminal')]
items2 = [('MT', 'AP', 'Port'), ('MT', 'AT', 'Terminal')]
bw, bh = int(0.3 * EMU), int(0.18 * EMU)
add(label(lx, ly, int(0.85 * EMU), bh, ['Operational:'], 'l', 800, bold_first=True))
add(label(lx, ly + int(0.23 * EMU), int(1.0 * EMU), bh, ['Under development:'], 'l', 800, bold_first=True))
def legend_row(row, y):
    x = lx + int(1.05 * EMU)
    for txt, kind, name in row:
        add(box(x, y, bw, bh, txt, sz=800, **style(kind)))
        w = int((0.08 * len(name) * 0.62 + 0.15) * EMU)
        add(label(x + bw + int(0.05 * EMU), y, w, bh, [name], 'l', 800))
        x += bw + int(0.05 * EMU) + w + int(0.08 * EMU)
legend_row(items, ly)
legend_row(items2, ly + int(0.23 * EMU))
add(label(lx, ly + int(0.48 * EMU), int(4.6 * EMU), int(0.16 * EMU),
          ['*146.3 MTPA concessions signed/awarded per company (Nov-26) + Ramayapatnam Ph-I 34.0 MTPA. NMPT: New Mangalore Port. Map not to scale.'], 'l', 650))

t.write(path, xml_declaration=True, encoding='UTF-8', standalone=True)
print('ok')
