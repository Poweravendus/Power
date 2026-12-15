import copy, sys
from lxml import etree
W='/tmp/claude-0/s/853880844290/scratchpad/deck'
NS={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
EMU=914400
src=etree.parse(f'{W}/iu/ppt/slides/slide29.xml')
dst_path=f'{W}/work/ppt/slides/slide1.xml'
dst=etree.parse(dst_path)
excl={'278','3','6','12','13','14','280','282'}
dx=int(float(sys.argv[1])*EMU); dy=int(float(sys.argv[2])*EMU)
sp_src=src.find('.//p:cSld/p:spTree',NS); sp_dst=dst.find('.//p:cSld/p:spTree',NS)
n=0
for ch in list(sp_src):
    tag=etree.QName(ch).localname
    if tag in ('nvGrpSpPr','grpSpPr'): continue
    cnv=ch.find('.//p:cNvPr',NS)
    if cnv is not None and cnv.get('id') in excl: continue
    c=copy.deepcopy(ch)
    if c.xpath('.//@r:id|.//@r:embed|.//@r:link',namespaces=NS): print('WARN rel in',cnv.get('id'))
    props=c.find('p:spPr',NS) if tag in('sp','cxnSp') else c.find('p:grpSpPr',NS) if tag=='grpSp' else None
    off=props.find('a:xfrm/a:off',NS)
    off.set('x',str(int(off.get('x'))+dx)); off.set('y',str(int(off.get('y'))+dy))
    # rename ids to avoid clash: prefix 1000+
    for e in c.iter('{%s}cNvPr'%NS['p']): e.set('id',str(1000+int(e.get('id'))))
    for e in c.xpath('.//a:stCxn|.//a:endCxn',namespaces=NS): e.set('id',str(1000+int(e.get('id'))))
    sp_dst.append(c); n+=1
dst.write(dst_path,xml_declaration=True,encoding='UTF-8',standalone=True)
print('copied',n)
