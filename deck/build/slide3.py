"""Slide 3: cargo-shift map (left half); right half placeholder."""
import sys, copy
from lxml import etree
src = open(sys.path[0] + '/slide2.py').read().split('# ---------------- 2x2 frames')[0]
exec(src.replace("slide2.xml", "slide3.xml"))
nid[0] = 6000

# ---- panels
L = (0.17, 1.36, 6.25, 5.83); R = (6.58, 1.36, 6.25, 5.83)
shape('Map panel', *L, fc='#FFFFFF', ln='accent1')
shape('Map header', L[0], L[1], L[2], 0.39,
      para([('Captive cargo comes home: Vijayanagar’s coal shifts to JSW’s own port', 1050, True, '#FFFFFF')]),
      fc='accent1', ins=(420000, 18000))
def badge(x, y, n, d=0.27):
    shape(f'Badge {n}', x, y, d, d, para([(str(n), 1100, True, '#000000')], 'ctr'), fc='#FFC000', ln='bg1', geom='ellipse', ins=(0, 0))
badge(L[0] + 0.08, L[1] + 0.06, 1)

# ---- map states copied from initiation deck slide 29, scaled about R0
IDS = [22, 21, 28, 45, 61, 35, 37, 44, 56, 57]
R0x, R0y, S, OX, OY = 2.14, 4.59, 2.3, 0.45, 1.86
def M(x, y):  # slide29 inches -> slide3 inches
    return OX + (x - R0x) * S, OY + (y - R0y) * S
st = etree.parse(sys.path[0] + '/../iu/ppt/slides/slide29.xml').find('.//p:spTree', NS)
for e in st:
    c = e.find('.//p:cNvPr', NS)
    if c is None or int(c.get('id')) not in IDS:
        continue
    e = copy.deepcopy(e)
    for cc in e.iter(f'{{{NSP}}}cNvPr'):
        cc.set('id', str(newid()))
        for x in cc.findall('a:extLst', NS): cc.remove(x)
    xf = e.find('./p:spPr/a:xfrm', NS)
    if xf is None: xf = e.find('./p:grpSpPr/a:xfrm', NS)
    o, ex = xf.find('a:off', NS), xf.find('a:ext', NS)
    nx, ny = M(int(o.get('x')) / EMU, int(o.get('y')) / EMU)
    o.set('x', str(E(nx))); o.set('y', str(E(ny)))
    ex.set('cx', str(int(int(ex.get('cx')) * S))); ex.set('cy', str(int(int(ex.get('cy')) * S)))
    for k, sp in enumerate(e.iter(f'{{{NSP}}}sp')):  # uniform grey; present-day AP pink
        col = 'F6C9C9' if (int(c.get('id')) == 61 and k == 1) else 'D9D9D9'
        pr = sp.find('p:spPr', NS)
        for tag in ('solidFill', 'noFill', 'grpFill', 'gradFill'):
            for f in pr.findall(f'a:{tag}', NS): pr.remove(f)
        geo = pr.find('a:custGeom', NS)
        if geo is None: geo = pr.find('a:prstGeom', NS)
        geo.addnext(etree.fromstring(f'<a:solidFill {HDR}><a:srgbClr val="{col}"/></a:solidFill>'))
    tree.append(e)

# ---- geo points (approx lat/long fit to the initiation map)
def LL(lon, lat):
    return M(1.3 + (lon - 68.1) * 0.1706, 1.39 + (37.1 - lat) * 0.188)
VJ = LL(76.66, 15.18); VJ = (VJ[0] - 0.22, VJ[1] - 0.03); KP = LL(80.13, 14.25); RP = LL(80.05, 15.05)
print('VJ', VJ, 'RP', RP, 'KP', KP)

def curve(p0, p1, bend, col, w=22225, dash=False, name='Route'):
    (x0, y0), (x1, y1) = p0, p1
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = x1 - x0, y1 - y0
    cx, cy = mx - dy * bend, my + dx * bend
    xs, ys = [x0, x1, cx], [y0, y1, cy]
    bx, by = min(xs), min(ys); bw, bh = max(max(xs) - bx, 0.01), max(max(ys) - by, 0.01)
    P = lambda x, y: f'<a:pt x="{E(x - bx)}" y="{E(y - by)}"/>'
    add(f'''<p:sp {HDR}><p:nvSpPr><p:cNvPr id="{newid()}" name="{name}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>
<p:spPr><a:xfrm><a:off x="{E(bx)}" y="{E(by)}"/><a:ext cx="{E(bw)}" cy="{E(bh)}"/></a:xfrm>
<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/><a:rect l="0" t="0" r="r" b="b"/><a:pathLst><a:path w="{E(bw)}" h="{E(bh)}" fill="none">
<a:moveTo>{P(x0, y0)}</a:moveTo><a:quadBezTo>{P(cx, cy)}{P(x1, y1)}</a:quadBezTo></a:path></a:pathLst></a:custGeom><a:noFill/>
<a:ln w="{w}">{fill('#' + col)}{'<a:prstDash val="dash"/>' if dash else ''}<a:tailEnd type="triangle" w="med" len="med"/></a:ln></p:spPr>
<p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr lang="en-US" sz="800"/></a:p></p:txBody></p:sp>''')

def line(p0, p1, col='#7F7F7F'):
    (x1, y1), (x2, y2) = p0, p1
    fh = ' flipH="1"' if x2 < x1 else ''; fv = ' flipV="1"' if y2 < y1 else ''
    add(f'''<p:cxnSp {HDR}><p:nvCxnSpPr><p:cNvPr id="{newid()}" name="Leader"/><p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr>
<p:spPr><a:xfrm{fh}{fv}><a:off x="{E(min(x1,x2))}" y="{E(min(y1,y2))}"/><a:ext cx="{E(abs(x2-x1))}" cy="{E(abs(y2-y1))}"/></a:xfrm><a:prstGeom prst="line"><a:avLst/></a:prstGeom>
<a:ln w="6350">{fill(col)}</a:ln></p:spPr></p:cxnSp>''')

# routes: today (grey dashed, south arc) and future (red solid, north arc); cargo shift along coast
curve((KP[0] - 0.06, KP[1] + 0.02), (VJ[0] + 0.07, VJ[1] + 0.05), -0.22, '7F7F7F', dash=True, name='Route today')
curve((RP[0] - 0.07, RP[1] - 0.02), (VJ[0] + 0.08, VJ[1] - 0.04), -0.2, RED, name='Route FY30E')
curve((KP[0] + 0.1, KP[1] - 0.01), (RP[0] + 0.11, RP[1] + 0.02), -1.1, RED, w=19050, name='Cargo shift')

# markers
def marker(p, col, geom, s=0.17, name='Marker'):
    shape(name, p[0] - s / 2, p[1] - s / 2, s, s, fc=col, ln='#FFFFFF', geom=geom, lw=12700)
marker(VJ, '#1F3864', 'rect', 0.19, 'Vijayanagar')
marker(KP, '#7F7F7F', 'ellipse', 0.17, 'Krishnapatnam')
marker(RP, '#' + RED, 'ellipse', 0.19, 'Ramayapatnam')

# labels
lab = lambda name, x, y, w, h, ps, **k: shape(name, x, y, w, h, ps, anchor='ctr', ins=(54864, 27432), **k)
VJL = (0.35, VJ[1] - 1.25, 1.9, 0.5)
lab('Vijayanagar label', *VJL, para([('JSW Steel – Vijayanagar Works', 850, True, '#1F3864')]) +
    para([('Ballari, Karnataka; group captive cargo', 800)]), fc='#FFFFFF', ln='#1F3864')
line((VJ[0], VJL[1] + VJL[3]), (VJ[0], VJ[1] - 0.1), '#1F3864')
RPL = (RP[0] + 0.45, RP[1] - 0.8, 1.85, 0.5)
lab('Ramayapatnam label', *RPL, para([('Ramayapatnam (JSW)', 850, True, '#' + RED)]) +
    para([('34 MTPA Ph-I; COD Mar-29E', 800)]), fc='#FFFFFF', ln='#' + RED)
shape('Ramayapatnam highlight', RPL[0] - 0.06, RPL[1] - 0.06, RPL[2] + 0.12, RPL[3] + 0.12, ln='#' + RED, lw=15875, dash=True, geom='roundRect', adj=8000)
line((RPL[0], RPL[1] + RPL[3]), (RP[0] + 0.08, RP[1] - 0.06), '#' + RED)
KPL = (KP[0] + 0.45, KP[1] + 0.3, 1.85, 0.32)
lab('Krishnapatnam label', *KPL, para([('Krishnapatnam (Adani)', 850, True, '#595959')]), fc='#FFFFFF', ln='#7F7F7F')
line((KPL[0], KPL[1] + KPL[3] * 0.5), (KP[0] + 0.08, KP[1] + 0.05))

# route captions
shape('Today caption', (VJ[0] + KP[0]) / 2 - 0.9, KP[1] + 0.28, 1.85, 0.42,
      para([('Today: ', 800, True, '#595959'), ('coking coal imports via Krishnapatnam (~10 MTPA est.)', 800, False, '#595959')]),
      fc='#FFFFFF', ln='#BFBFBF', ins=(45720, 18288))
shape('Future caption', VJ[0] + 0.3, RP[1] - 0.62, 1.55, 0.42,
      para([('From FY30E: ', 800, True, '#' + RED), ('shifts to JSW’s own port', 800, False, '#' + RED)]),
      fc='#FFFFFF', ln='#' + RED, ins=(45720, 18288))
shape('Shift caption', RP[0] + 0.32, (RP[1] + KP[1]) / 2 - 0.1, 1.3, 0.2,
      para([('Cargo shift (~90 km)', 800, True, '#' + RED)]), ins=(0, 0))

# legend
LX, LY = 4.25, 5.12
shape('Legend frame', LX, LY, 2.05, 1.0, fc='#FFFFFF', ln='#BFBFBF')
items = [('rect', '#1F3864', 'JSW Steel plant'), ('ellipse', '#' + RED, 'JSW port (new)'), ('ellipse', '#7F7F7F', 'Third-party port')]
for i, (g, col, txt) in enumerate(items):
    yy = LY + 0.1 + i * 0.2
    shape('Legend mk', LX + 0.1, yy + 0.03, 0.11, 0.11, fc=col, geom=g)
    shape('Legend tx', LX + 0.28, yy, 1.7, 0.17, para([(txt, 750)]), ins=(0, 0))
for i, (col, d, txt) in enumerate([('7F7F7F', True, 'Current route'), (RED, False, 'From FY30E')]):
    yy = LY + 0.7 + i * 0.13
    add(f'''<p:cxnSp {HDR}><p:nvCxnSpPr><p:cNvPr id="{newid()}" name="Legend line"/><p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr>
<p:spPr><a:xfrm><a:off x="{E(LX + 0.08)}" y="{E(yy + 0.07)}"/><a:ext cx="{E(0.16)}" cy="0"/></a:xfrm><a:prstGeom prst="line"><a:avLst/></a:prstGeom>
<a:ln w="15875">{fill('#' + col)}{'<a:prstDash val="dash"/>' if d else ''}</a:ln></p:spPr></p:cxnSp>''')
    shape('Legend tx', LX + 0.28, yy - 0.02, 1.7, 0.17, para([(txt, 750)]), ins=(0, 0))


# ---- callout under legend
shape('Group callout', 4.25, 6.25, 2.0, 0.89,
      para([('~50%', 1600, True, 'accent1')], 'ctr') +
      para([('of volumes from group cargo in our estimates (FY30E: ~9.4 MT of 18.7 MT); rising in Phase II as Vijayanagar adds ~5 MTPA in 2–2.5 yrs', 750, False, '#000000')], 'ctr'),
      fc='#FFFFFF', ln='accent1', geom='roundRect', adj=10000, ins=(36000, 18000))

# ---- right half: five numbered advantage rows (NEIT investment-thesis style)
ROWS = [
    ('Proven coal hinterland: the demand already exists next door', '~57 MT', 'coal a year through Krishnapatnam, same hinterland',
     [('Demand exists:', 'the hinterland Ramayapatnam targets already ships ~57 MT of coal a year by sea through Krishnapatnam'),
      ('Third-party targets:', 'thermal coal for power plants, cement, granite and agri products')]),
    ('A private port, not a major-port terminal', '138.5 MTPA', 'master plan, expanded in phases',
     [('Own design and scope:', 'JSW designs berths for its cargo mix; no fixed cargo scope as at major-port terminals'),
      ('Adjacencies kept:', 'marine services, storage and blending; clean slate with no legacy workforce or pensions')]),
    ('Built for coal from day one', '1–1.5 months', 'of volume in covered coal storage',
     [('Covered storage and mechanisation:', 'covered coal sheds, stackers, reclaimers and cranes are in the Phase I scope'),
      ('Ready connectivity:', '7.4 km rail link to Tettu station (under construction) and national-highway access; environmental clearances in place')]),
    ('BPCL refinery next to the port: marine income with no JSW capex', '9 MTPA', 'BPCL refinery planned next to the port (COD target Jul-32)',
     [('Own berth:', 'a liquid berth at the port is earmarked for BPCL’s captive use'),
      ('Marine charges to JSW:', 'pilotage and towage on every refinery vessel, at ~Rs 80–100/t')]),
    ('Earlier and cheaper money', '10–20 bps', 'lower debt cost with the state as a shareholder',
     [('Interim operations:', 'the concession allows cargo handling before COD; the state, earning 10.08% of revenue, gains from an early start'),
      ('Cheaper funding:', 'a state shareholder supports lender appetite and pricing on ~Rs 59 bn of debt')]),
]
RX, RW, RY, RH, GAP = 6.58, 6.25, 1.36, 1.105, 0.075
for i, (title, big, small, bl) in enumerate(ROWS):
    y = RY + i * (RH + GAP)
    shape(f'Adv frame {i+2}', RX, y, RW, RH, fc='#FFFFFF', ln='accent1')
    shape(f'Adv header {i+2}', RX, y, RW, 0.3, para([(title, 1050, True, '#FFFFFF')]), fc='accent1', ins=(420000, 0))
    badge(RX + 0.08, y + 0.02, i + 2, 0.26)
    shape(f'Adv stat {i+2}', RX + 0.08, y + 0.37, 1.5, 0.66,
          para([(big, 1300, True, 'accent1')], 'ctr') + para([(small, 700, False, '#000000')], 'ctr'),
          fc='#FFFFFF', ln='accent1', geom='roundRect', adj=10000, ins=(27432, 9144))
    shape(f'Adv text {i+2}', RX + 1.66, y + 0.37, RW - 1.74, 0.66,
          ''.join(para([(a + ' ', 850, True), (b, 850)], bullet=True, sb=0 if k == 0 else 200) for k, (a, b) in enumerate(bl)),
          fc='tint', anchor='ctr', ins=(45720, 18288))

# ---- headline + source
for sp in tree.iter(f'{{{NSP}}}sp'):
    for tn in sp.iter(f'{{{NSA}}}t'):
        if tn.text == 'xxx':
            tn.text = 'Ramayapatnam’s edge: captive cargo, a proven coal hinterland and private-port freedoms'
        elif tn.text and tn.text.startswith('Source:'):
            tn.text = 'Source: JSW Steel, APMB, media reports, Avendus Spark Research. Note: ~10 MTPA and FY30E volumes are Avendus Spark estimates; map not to scale, routes indicative'
t.write(path, xml_declaration=True, encoding='UTF-8', standalone=True)
print('slide3 ok')
