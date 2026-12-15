"""Move map (ids 1000-3999) to the left edge and factsheet (4001/4002) to the right."""
import sys
from lxml import etree
D=sys.argv[1]; NS={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
EMU=914400; path=f'{D}/ppt/slides/slide1.xml'; t=etree.parse(path); tree=t.find('.//p:spTree',NS)
def xf(e):
    return e.find('p:spPr/a:xfrm',NS) if e.find('p:spPr',NS) is not None else e.find('p:grpSpPr/a:xfrm',NS) if e.find('p:grpSpPr',NS) is not None else e.find('p:xfrm',NS)
els=[(int(e.find('.//p:cNvPr',NS).get('id')),e) for e in tree if e.find('.//p:cNvPr',NS) is not None]
frame=[e for i,e in els if i==1572][0]; fo=xf(frame).find('a:off',NS); fe=xf(frame).find('a:ext',NS)
dx=int(0.18*EMU)-int(fo.get('x')); fright=int(0.18*EMU)+int(fe.get('cx'))
for i,e in els:
    if 1000<=i<4000:
        o=xf(e).find('a:off',NS); o.set('x',str(int(o.get('x'))+dx))
tx=fright+int(0.14*EMU); tw=int(12.82*EMU)-tx
for i,e in els:
    if i in (4001,4002):
        x=xf(e); x.find('a:off',NS).set('x',str(tx)); x.find('a:ext',NS).set('cx',str(tw))
        if i==4001:
            g=e.findall('.//a:gridCol',NS); old=sum(int(c.get('w')) for c in g)
            for c in g: c.set('w',str(int(int(c.get('w'))*tw/old)))
t.write(path,xml_declaration=True,encoding='UTF-8',standalone=True); print('swap ok',dx/EMU,tx/EMU,tw/EMU)
