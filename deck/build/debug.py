import copy,random
from lxml import etree
W='/tmp/claude-0/s/853880844290/scratchpad/deck'
NS={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
t=etree.parse(f'{W}/dbg/ppt/slides/slide1.xml'); tree=t.find('.//p:spTree',NS)
random.seed(1)
cols=['FF0000','00AA00','0000FF','FF00FF','00CCCC','FF8800','8800FF','888800','008888','AA0044']
i=0
for sp in list(tree):
    if etree.QName(sp).localname not in('sp','grpSp'): continue
    c=sp.find('.//p:cNvPr',NS); nm=c.get('name'); sid=int(c.get('id'))
    if not (1018<=sid<=1063): continue
    col=cols[i%len(cols)]; i+=1
    for spPr in sp.iter('{%s}spPr'%NS['p']):
        for f in spPr.findall('a:solidFill',NS): spPr.remove(f)
        sf=etree.SubElement(spPr,'{%s}solidFill'%NS['a']); etree.SubElement(sf,'{%s}srgbClr'%NS['a']).set('val',col)
        # move solidFill right after prstGeom/custGeom
        geo=spPr.find('a:custGeom',NS)
        if geo is None: geo=spPr.find('a:prstGeom',NS)
        if geo is not None: spPr.remove(sf); geo.addnext(sf)
    xf=sp.find('.//a:xfrm',NS); x=xf.find('a:off',NS); e=xf.find('a:ext',NS)
    cx=int(x.get('x'))+int(e.get('cx'))//2; cy=int(x.get('y'))+int(e.get('cy'))//2
    tb=etree.fromstring(f'<p:sp xmlns:p="{NS["p"]}" xmlns:a="{NS["a"]}"><p:nvSpPr><p:cNvPr id="{5000+sid}" name="d"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="{cx-150000}" y="{cy-60000}"/><a:ext cx="300000" cy="120000"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr><p:txBody><a:bodyPr lIns="0" tIns="0" rIns="0" bIns="0"/><a:p><a:r><a:rPr lang="en-US" sz="700" b="1"><a:solidFill><a:srgbClr val="000000"/></a:solidFill></a:rPr><a:t>{sid}</a:t></a:r></a:p></p:txBody></p:sp>')
    tree.append(tb)
t.write(f'{W}/dbg/ppt/slides/slide1.xml',xml_declaration=True,encoding='UTF-8',standalone=True)
