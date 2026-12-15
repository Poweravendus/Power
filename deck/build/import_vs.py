"""One-time: import 'Valuation Summary' (slide 5 of the Ports Sector Update) as slide17, placed after the valuation slide (slide10.xml)."""
import re, shutil
O = '/tmp/claude-0/s/853880844290/scratchpad/psu/ppt'
W = '/tmp/claude-0/s/853880844290/scratchpad/deck/work/ppt'
CT = W.replace('/ppt', '') + '/[Content_Types].xml'
shutil.copy(f'{O}/slides/slide5.xml', f'{W}/slides/slide17.xml')
r = open(f'{O}/slides/_rels/slide5.xml.rels').read()
r = re.sub(r'<Relationship [^>]*notesSlide[^>]*/>', '', r)   # layout1 = '3_2x2 layout' in both decks
open(f'{W}/slides/_rels/slide17.xml.rels', 'w').write(r)
ct = open(CT).read()
ct = ct.replace('</Types>', '<Override PartName="/ppt/slides/slide17.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/></Types>')
open(CT, 'w').write(ct)
pr = f'{W}/_rels/presentation.xml.rels'; prx = open(pr).read()
prx = prx.replace('</Relationships>', '<Relationship Id="rId80" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide17.xml"/></Relationships>')
open(pr, 'w').write(prx)
px = f'{W}/presentation.xml'; pxx = open(px).read()
rid10 = re.search(r'Id="(rId\d+)"[^>]*Target="slides/slide10.xml"', prx).group(1)
pxx = re.sub(rf'(<p:sldId id="\d+" r:id="{rid10}"/>)', r'\1<p:sldId id="4810" r:id="rId80"/>', pxx)
open(px, 'w').write(pxx)
print('imported valuation summary')
