"""Copy the CMP / Target Price / Rating boxes from the Outlook Review front page into the deck's front page."""
import sys, copy
from pptx import Presentation
from pptx.util import Inches
SRC = '/root/.claude/uploads/2c0b58ce-5fd3-51e5-88c1-06a103f7e73a/59f5e305-JSW_Infra_2QFY27_Outlook_Review.pptx'
VALS = {'CMP': 'Rs. 322', 'PRICE_TARGET': 'Rs. 360', 'RATING': 'ADD'}
src = Presentation(SRC).slides[0]; prs = Presentation(sys.argv[1]); fp = prs.slides[1]
tree = fp.shapes._spTree
for sh in list(fp.shapes):
    if sh.name.startswith('Reco box') or sh.name in VALS or sh.name == 'Rectangle 141': sh._element.getparent().remove(sh._element)
mx = max(int(e.get('id')) for e in tree.iter() if e.tag.endswith('}cNvPr'))
for sh in src.shapes:
    if sh.name == 'Rectangle 141' or sh.name in VALS:
        el = copy.deepcopy(sh._element)
        for c in el.iter():
            if c.tag.endswith('}cNvPr'): mx += 1; c.set('id', str(mx))
        tree.append(el)
for sh in fp.shapes:
    if sh.name in VALS:
        p = sh.text_frame.paragraphs[0]; p.runs[0].text = VALS[sh.name]
        for r in p.runs[1:]: r._r.getparent().remove(r._r)
    if sh.name == 'StockPerformanceTable': sh.top = Inches(1.9)
prs.save(sys.argv[1]); print('recobox ok')
