import sys
from pptx import Presentation
prs = Presentation(sys.argv[1]); s = prs.slides[19]
for sh in s.shapes:
    if sh.has_table and sh.table.cell(0, 0).text.strip() == 'Report Date':
        t = sh.table
        rows = [[t.cell(r, c).text for c in range(4)] for r in range(1, len(t.rows))]
        rows = [['28-Oct-26', '317', '360', 'ADD']] + rows[:-1]
        for r, vals in enumerate(rows, start=1):
            for c, v in enumerate(vals):
                p = t.cell(r, c).text_frame.paragraphs[0]
                p.runs[0].text = v
                for extra in p.runs[1:]: extra._r.getparent().remove(extra._r)
prs.save(sys.argv[1]); print('recohist ok')
