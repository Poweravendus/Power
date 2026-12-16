"""Slide 7 (slide21.xml): district-level hinterland map (as in the APMB EoI, Oct-24), drawn as native shapes, with Ramayapatnam and Krishnapatnam."""
import sys, json, math
from lxml import etree
src = open(sys.path[0] + '/slide2.py').read().split('# ---------------- 2x2 frames')[0]
exec(src.replace("slide2.xml", "slide21.xml"))
nid[0] = 12000
D = json.load(open(sys.path[0] + '/peninsula_districts.json'))
PRIMARY = {'Nellore', 'Prakasam', 'Guntur', 'Kurnool', 'Nalgonda', 'Mahbubnagar', 'Rangareddi', 'Hyderabad'}
SECONDARY = {('Andhra Pradesh', n) for n in ('Chittoor', 'Cuddapah', 'Anantapur', 'Krishna', 'Adilabad', 'Nizamabad', 'Karimnagar', 'Medak', 'Warangal', 'Khammam')} | \
            {('Karnataka', n) for n in ('Bidar', 'Gulbarga', 'Raichur', 'Koppal', 'Bellary', 'Chitradurga', 'Tumkur', 'Kolar')} | \
            {('Maharashtra', n) for n in ('Nanded', 'Yavatmal', 'Chandrapur', 'Garhchiroli')}
C_P, C_S, C_O = '1F3864', '8EB4E3', 'E4EAF2'
LON0, LAT1 = 72.65, 26.87; K = math.cos(math.radians(17.5))
H_IN = 3.6; SC = H_IN / (26.87 - 8.08); X0, Y0_ = 0.47, 1.66
def P(lon, lat): return X0 + (lon - LON0) * K * SC, Y0_ + (LAT1 - lat) * SC

def poly(rings, fc, ln, lw, name):
    if not rings: return
    pts = [[P(x, y) for x, y in r] for r in rings]
    allx = [p[0] for r in pts for p in r]; ally = [p[1] for r in pts for p in r]
    bx, by = min(allx), min(ally); bw, bh = max(allx) - bx, max(ally) - by
    paths = ''
    for r in pts:
        seg = ''.join(f'<a:lnTo><a:pt x="{E(x - bx)}" y="{E(y - by)}"/></a:lnTo>' for x, y in r[1:])
        paths += f'<a:path w="{E(bw)}" h="{E(bh)}"><a:moveTo><a:pt x="{E(r[0][0] - bx)}" y="{E(r[0][1] - by)}"/></a:moveTo>{seg}<a:close/></a:path>'
    fillx = f'<a:solidFill><a:srgbClr val="{fc}"/></a:solidFill>' if fc else '<a:noFill/>'
    add(f'''<p:sp {HDR}><p:nvSpPr><p:cNvPr id="{newid()}" name="{name}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>
<p:spPr><a:xfrm><a:off x="{E(bx)}" y="{E(by)}"/><a:ext cx="{E(bw)}" cy="{E(bh)}"/></a:xfrm><a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/><a:rect l="0" t="0" r="r" b="b"/>
<a:pathLst>{paths}</a:pathLst></a:custGeom>{fillx}<a:ln w="{lw}"><a:solidFill><a:srgbClr val="{ln}"/></a:solidFill></a:ln></p:spPr>
<p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr lang="en-US" sz="600"/></a:p></p:txBody></p:sp>''')

n = {'P': 0, 'S': 0}
for dd in D['districts']:
    if dd['state'] == 'Andhra Pradesh' and dd['name'] in PRIMARY: fc = C_P; n['P'] += 1
    elif (dd['state'], dd['name']) in SECONDARY: fc = C_S; n['S'] += 1
    else: fc = C_O
    poly(dd['rings'], fc, 'FFFFFF', 3175, f"District {dd['name']}")
for ss in D['states']:
    poly(ss['rings'], None, '8C8C8C', 6350, f"State {ss['state']}")

def line(p0, p1, col):
    (x1, y1), (x2, y2) = p0, p1
    fh = ' flipH="1"' if x2 < x1 else ''; fv = ' flipV="1"' if y2 < y1 else ''
    add(f'''<p:cxnSp {HDR}><p:nvCxnSpPr><p:cNvPr id="{newid()}" name="Leader"/><p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr>
<p:spPr><a:xfrm{fh}{fv}><a:off x="{E(min(x1,x2))}" y="{E(min(y1,y2))}"/><a:ext cx="{E(abs(x2-x1))}" cy="{E(abs(y2-y1))}"/></a:xfrm><a:prstGeom prst="line"><a:avLst/></a:prstGeom>
<a:ln w="9525">{fill(col)}</a:ln></p:spPr></p:cxnSp>''')
RP, KP = P(80.1, 15.05), P(80.15, 14.25)
for p, col, s_, nm in ((RP, '#' + RED, 0.14, 'Ramayapatnam marker'), (KP, '#FFC000', 0.12, 'Krishnapatnam marker')):
    shape(nm, p[0] - s_ / 2, p[1] - s_ / 2, s_, s_, fc=col, ln='#FFFFFF', geom='ellipse', lw=9525)
RL = (2.3, 3.42, 1.08, 0.36); KL = (2.3, 4.12, 1.08, 0.36)
shape('Ramayapatnam label', *RL, para([('Ramayapatnam', 800, True, '#' + RED)]) + para([('JSW; 34 MTPA Ph-I', 700)]), fc='#FFFFFF', ln='#' + RED, ins=(36576, 9144))
line((RL[0], RL[1] + RL[3] / 2), (RP[0] + 0.06, RP[1]), '#' + RED)
shape('Krishnapatnam label', *KL, para([('Krishnapatnam', 800, True, '#7F6000')]) + para([('Adani; ~90 km south', 700)]), fc='#FFFFFF', ln='#BF9000', ins=(36576, 9144))
line((KL[0], KL[1] + KL[3] / 2), (KP[0] + 0.05, KP[1] + 0.02), '#BF9000')
ly = 4.72
for i, (col, tx_) in enumerate(((C_P, 'Primary hinterland'), (C_S, 'Secondary hinterland'))):
    shape(f'Legend key {i}', 2.2, ly + i * 0.22, 0.2, 0.13, fc='#' + col, ln=None)
    shape(f'Legend text {i}', 2.45, ly + i * 0.22 - 0.04, 0.95, 0.2, para([(tx_, 750, False, '#262626')]), anchor='ctr', ins=(0, 0))
t.write(path, xml_declaration=True, encoding='UTF-8', standalone=True)
print('slide21 map ok', n, RP, KP)
