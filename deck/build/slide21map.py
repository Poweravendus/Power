"""Slide 7 (slide21.xml): hinterland map drawn from the initiation-deck state shapes, with Ramayapatnam and Krishnapatnam."""
import sys, copy
from lxml import etree
src = open(sys.path[0] + '/slide2.py').read().split('# ---------------- 2x2 frames')[0]
exec(src.replace("slide2.xml", "slide21.xml"))
nid[0] = 12000
IDS = [22, 21, 28, 45, 61, 35, 37, 44, 56, 57]
R0x, R0y, S, OX, OY = 2.14, 4.59, 1.5, 0.3, 1.72
def M(x, y):
    return OX + (x - R0x) * S, OY + (y - R0y) * S
PRIM, SEC, OTH = '1F3864', '8EB4E3', 'E7E6E6'
COL = {22: SEC}                     # Karnataka: border districts (secondary)
st = etree.parse(sys.path[0] + '/../iu/ppt/slides/slide29.xml').find('.//p:spTree', NS)
for e in st:
    c = e.find('.//p:cNvPr', NS)
    if c is None or int(c.get('id')) not in IDS:
        continue
    sid = int(c.get('id'))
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
    for k, sp in enumerate(e.iter(f'{{{NSP}}}sp')):
        col = PRIM if sid == 61 else COL.get(sid, OTH)     # group 61 = Telangana + Andhra Pradesh
        pr = sp.find('p:spPr', NS)
        for tag in ('solidFill', 'noFill', 'grpFill', 'gradFill'):
            for f in pr.findall(f'a:{tag}', NS): pr.remove(f)
        geo = pr.find('a:custGeom', NS)
        if geo is None: geo = pr.find('a:prstGeom', NS)
        geo.addnext(etree.fromstring(f'<a:solidFill {HDR}><a:srgbClr val="{col}"/></a:solidFill>'))
        ln = pr.find('a:ln', NS)
        if ln is not None: pr.remove(ln)
        pr.append(etree.fromstring(f'<a:ln {HDR} w="9525"><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill></a:ln>'))
    tree.append(e)

def LL(lon, lat):
    return M(1.3 + (lon - 68.1) * 0.1706, 1.39 + (37.1 - lat) * 0.188)
RP = LL(80.05, 15.05); KP = LL(80.13, 14.25)
def line(p0, p1, col):
    (x1, y1), (x2, y2) = p0, p1
    fh = ' flipH="1"' if x2 < x1 else ''; fv = ' flipV="1"' if y2 < y1 else ''
    add(f'''<p:cxnSp {HDR}><p:nvCxnSpPr><p:cNvPr id="{newid()}" name="Leader"/><p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr>
<p:spPr><a:xfrm{fh}{fv}><a:off x="{E(min(x1,x2))}" y="{E(min(y1,y2))}"/><a:ext cx="{E(abs(x2-x1))}" cy="{E(abs(y2-y1))}"/></a:xfrm><a:prstGeom prst="line"><a:avLst/></a:prstGeom>
<a:ln w="9525">{fill(col)}</a:ln></p:spPr></p:cxnSp>''')
def marker(p, col, s, name):
    shape(name, p[0] - s / 2, p[1] - s / 2, s, s, fc=col, ln='#FFFFFF', geom='ellipse', lw=12700)
marker(RP, '#' + RED, 0.17, 'Ramayapatnam marker')
marker(KP, '#FFC000', 0.15, 'Krishnapatnam marker')
# labels in the Bay of Bengal, right of Tamil Nadu
RL = (2.38, 3.52, 1.02, 0.4); KL = (2.38, 4.08, 1.02, 0.4)
shape('Ramayapatnam label', *RL, para([('Ramayapatnam', 850, True, '#' + RED)]) + para([('JSW; 34 MTPA Ph-I', 750)]), fc='#FFFFFF', ln='#' + RED, ins=(36576, 18288))
line((RL[0], RL[1] + 0.2), (RP[0] + 0.07, RP[1] + 0.05), '#' + RED)
shape('Krishnapatnam label', *KL, para([('Krishnapatnam', 850, True, '#7F6000')]) + para([('Adani, ~90 km south', 750)]), fc='#FFFFFF', ln='#BF9000', ins=(36576, 18288))
line((KL[0], KL[1] + 0.2), (KP[0] + 0.06, KP[1] + 0.05), '#BF9000')
# state names
nm = lambda tt, p, dx=0, dy=0, col='#FFFFFF': shape(f'State {tt}', p[0] + dx, p[1] + dy, 0.9, 0.2, para([(tt, 750, True, col)], 'ctr'), ins=(0, 0))
nm('Telangana', LL(79.0, 17.9), -0.45, -0.1)
nm('Andhra Pradesh', LL(78.6, 15.6), -0.45, -0.1)
nm('Karnataka', LL(75.9, 14.6), -0.6, -0.1, '#1F3864')
nm('Tamil Nadu', LL(78.4, 11.2), -0.45, -0.1, '#595959')
# legend
ly = OY + 3.38
for i, (col, tx_) in enumerate(((PRIM, 'Primary hinterland states'), (SEC, 'Secondary (border districts)'))):
    shape(f'Legend key {i}', 0.3 + i * 1.6, ly, 0.16, 0.13, fc='#' + col, ln=None)
    shape(f'Legend text {i}', 0.49 + i * 1.6, ly - 0.04, 1.4, 0.2, para([(tx_, 750, False, '#262626')]), anchor='ctr', ins=(0, 0))
t.write(path, xml_declaration=True, encoding='UTF-8', standalone=True)
print('slide21 map ok', RP, KP)
