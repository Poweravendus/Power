"""One-time: import cover (slide 1) and first page (slide 2) of the Ports Sector Update into work/, at the front."""
import re, shutil
O = '/tmp/claude-0/s/853880844290/scratchpad/psu/ppt'
W = '/tmp/claude-0/s/853880844290/scratchpad/deck/work/ppt'
CT = W.replace('/ppt', '') + '/[Content_Types].xml'; ct = open(CT).read()
media = {'image2.png': 'image5.png', 'image3.png': 'image6.png'}
for a, b in media.items(): shutil.copy(f'{O}/media/{a}', f'{W}/media/{b}')
def remap(r):
    for a, b in media.items(): r = r.replace(f'../media/{a}"', f'../media/{b}"')
    return r
for src, dst in ((7, 6), (8, 7)):
    shutil.copy(f'{O}/slideLayouts/slideLayout{src}.xml', f'{W}/slideLayouts/slideLayout{dst}.xml')
    open(f'{W}/slideLayouts/_rels/slideLayout{dst}.xml.rels', 'w').write(remap(open(f'{O}/slideLayouts/_rels/slideLayout{src}.xml.rels').read()))
    ct = ct.replace('</Types>', f'<Override PartName="/ppt/slideLayouts/slideLayout{dst}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/></Types>')
mr = f'{W}/slideMasters/_rels/slideMaster1.xml.rels'  # NOTE: read before write
open(mr, 'w').write(open(mr).read().replace('</Relationships>', '<Relationship Id="rId52" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout6.xml"/><Relationship Id="rId53" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout7.xml"/></Relationships>'))
mx = f'{W}/slideMasters/slideMaster1.xml'
open(mx, 'w').write(open(mx).read().replace('</p:sldLayoutIdLst>', '<p:sldLayoutId id="2147483932" r:id="rId52"/><p:sldLayoutId id="2147483933" r:id="rId53"/></p:sldLayoutIdLst>'))
pr = f'{W}/_rels/presentation.xml.rels'; prx = open(pr).read()
px = f'{W}/presentation.xml'; pxx = open(px).read()
new = ''
for k, (src, dst) in enumerate(((1, 15), (2, 16))):
    shutil.copy(f'{O}/slides/slide{src}.xml', f'{W}/slides/slide{dst}.xml')
    r = re.sub(r'<Relationship [^>]*notesSlide[^>]*/>', '', open(f'{O}/slides/_rels/slide{src}.xml.rels').read())
    r = r.replace('slideLayout7.xml', 'slideLayout6.xml') if src == 1 else r.replace('slideLayout8.xml', 'slideLayout7.xml')
    open(f'{W}/slides/_rels/slide{dst}.xml.rels', 'w').write(remap(r))
    ct = ct.replace('</Types>', f'<Override PartName="/ppt/slides/slide{dst}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/></Types>')
    rid = f'rId{70 + k}'
    prx = prx.replace('</Relationships>', f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{dst}.xml"/></Relationships>')
    new += f'<p:sldId id="{4800 + k}" r:id="{rid}"/>'
pxx = pxx.replace('<p:sldIdLst>', '<p:sldIdLst>' + new)
open(pr, 'w').write(prx); open(px, 'w').write(pxx); open(CT, 'w').write(ct)
print('imported psu')
