"""One-time: import slides 11, 12, 14, 15 of the 2QFY27 Outlook Review (+ Full_Slide layouts) into work/."""
import re, shutil, sys
O = '/tmp/claude-0/s/853880844290/scratchpad/olr/ppt'
W = '/tmp/claude-0/s/853880844290/scratchpad/deck/work/ppt'
CT = W.replace('/ppt', '') + '/[Content_Types].xml'
ct = open(CT).read()
# layouts: olr 4 -> 4, olr 5 -> 5 ; their media image1/image2 -> image2/image3
media_map = {'image1.png': 'image2.png', 'image2.png': 'image3.png', 'image5.emf': 'image4.emf'}
for src, dst in media_map.items():
    shutil.copy(f'{O}/media/{src}', f'{W}/media/{dst}')
for n in (4, 5):
    shutil.copy(f'{O}/slideLayouts/slideLayout{n}.xml', f'{W}/slideLayouts/slideLayout{n}.xml')
    r = open(f'{O}/slideLayouts/_rels/slideLayout{n}.xml.rels').read()
    for a, b in media_map.items(): r = r.replace(f'../media/{a}"', f'../media/{b}"')
    open(f'{W}/slideLayouts/_rels/slideLayout{n}.xml.rels', 'w').write(r)
    ct = ct.replace('</Types>', f'<Override PartName="/ppt/slideLayouts/slideLayout{n}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/></Types>')
mr = f'{W}/slideMasters/_rels/slideMaster1.xml.rels'; m = open(mr).read()
m = m.replace('</Relationships>', '<Relationship Id="rId50" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout4.xml"/><Relationship Id="rId51" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout5.xml"/></Relationships>')
open(mr, 'w').write(m)
mx = f'{W}/slideMasters/slideMaster1.xml'; m = open(mx).read()
m = m.replace('</p:sldLayoutIdLst>', '<p:sldLayoutId id="2147483930" r:id="rId50"/><p:sldLayoutId id="2147483931" r:id="rId51"/></p:sldLayoutIdLst>')
open(mx, 'w').write(m)
if 'Extension="emf"' not in ct:
    ct = ct.replace('<Default Extension="xml"', '<Default Extension="emf" ContentType="image/x-emf"/><Default Extension="xml"')
# slides: olr 11,12,14,15 -> 11,12,13,14
pr = f'{W}/_rels/presentation.xml.rels'; prx = open(pr).read()
px = f'{W}/presentation.xml'; pxx = open(px).read()
for k, (src, dst) in enumerate(((11, 11), (12, 12), (14, 13), (15, 14))):
    shutil.copy(f'{O}/slides/slide{src}.xml', f'{W}/slides/slide{dst}.xml')
    r = open(f'{O}/slides/_rels/slide{src}.xml.rels').read()
    for a, b in media_map.items(): r = r.replace(f'../media/{a}"', f'../media/{b}"')
    r = re.sub(r'<Relationship [^>]*notesSlide[^>]*/>', '', r)
    open(f'{W}/slides/_rels/slide{dst}.xml.rels', 'w').write(r)
    ct = ct.replace('</Types>', f'<Override PartName="/ppt/slides/slide{dst}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/></Types>')
    rid = f'rId{60 + k}'
    prx = prx.replace('</Relationships>', f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{dst}.xml"/></Relationships>')
    pxx = pxx.replace('</p:sldIdLst>', f'<p:sldId id="{4790 + k}" r:id="{rid}"/></p:sldIdLst>')
open(pr, 'w').write(prx); open(px, 'w').write(pxx); open(CT, 'w').write(ct)
print('imported')
