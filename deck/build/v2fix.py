"""User deck (latest upload): price data, dates, sources (Company, Avendus Spark Research only), de-arrow text, valuation headline on our model's multiples."""
import sys, re
from pptx import Presentation
prs = Presentation(sys.argv[1])
CMP = '322'; DATE = '16 December 2026'
PERF = {'NIFTY': ['NIFTY', '1.5', '7.0', '-0.7'], 'JSW INFRA': ['JSW INFRA', '-4.1', '9.5', '17.8']}
def set_cell(cell, txt):
    p = cell.text_frame.paragraphs[0]; rs = p.runs
    rs[0].text = txt
    for r in rs[1:]: r._r.getparent().remove(r._r)
def set_shape_text(sh, txt):
    p = sh.text_frame.paragraphs[0]; rs = p.runs; rs[0].text = txt
    for r in rs[1:]: r._r.getparent().remove(r._r)
    for q in sh.text_frame.paragraphs[1:]: q._p.getparent().remove(q._p)
def walk(shapes):
    for sh in shapes:
        yield sh
        if sh.shape_type == 6: yield from walk(sh.shapes)
# ---- front page price data and dates
fp = prs.slides[1]
for sh in fp.shapes:
    if sh.name == 'Table 6':
        row = sh.table.rows[1]; set_cell(row.cells[1], CMP)
    if sh.name == 'StockPerformanceTable':
        for r in list(sh.table.rows)[2:]:
            lab = r.cells[0].text.strip()
            if lab in PERF:
                for c, v in zip(r.cells, PERF[lab]): set_cell(c, v)
    if sh.name == 'Report Date': set_shape_text(sh, DATE)
for sh in walk(prs.slides[0].shapes):
    if sh.has_text_frame and re.fullmatch(r'\d{1,2} December 2026', sh.text_frame.text.strip()): set_shape_text(sh, DATE)
# ---- sources: Company, Avendus Spark Research only (keep Bloomberg where the data is Bloomberg's)
for i, s in enumerate(prs.slides):
    for sh in walk(s.shapes):
        if sh.has_text_frame and sh.text_frame.text.strip().startswith('Source'):
            t = sh.text_frame.text
            new = 'Source: Bloomberg, Company, Avendus Spark Research' if 'Bloomberg' in t and 'EV/EBITDA (x)' in ''.join(x.text_frame.text for x in s.shapes if x.has_text_frame) else 'Source: Company, Avendus Spark Research'
            set_shape_text(sh, new)
# ---- de-arrow and tidy text
REPL = [('Phase II capex (34 → 68 MTPA)', 'Phase II capex (34 to 68 MTPA)'), ('Utilisation ramps 55% → 65%', 'Utilisation rises from 55% to 65%'),
        ('ROCE rises with volume: 2.4% → 3.8% post-tax', 'Post-tax ROCE rises from 2.4% to 3.8% with volume'),
        ('FY30E value per share at 18x EV/EBITDA, Rs: before → after', 'FY30E value per share at 18x EV/EBITDA, before and after the deal (Rs)')]
for s in prs.slides:
    for sh in walk(s.shapes):
        frames = []
        if sh.has_text_frame: frames = [sh.text_frame]
        elif getattr(sh, 'has_table', False) and sh.has_table: frames = [c.text_frame for r in sh.table.rows for c in r.cells]
        for tf in frames:
            for p in tf.paragraphs:
                for r in p.runs:
                    for a, b in REPL:
                        if a in r.text: r.text = r.text.replace(a, b)
                    if '→' in r.text: r.text = r.text.replace(' → ', ' to ').replace('→', 'to')
# ---- valuation headline: our model's multiples
for s in prs.slides:
    for sh in s.shapes:
        if sh.is_placeholder and sh.has_text_frame and sh.text_frame.text.startswith('Valuation: 18x FY28E'):
            set_shape_text(sh, 'Valuation: 18x FY28E EV/EBITDA gives a TP of Rs 360 (12% upside); at CMP the stock trades at 16.3x FY28E and 14.8x FY29E EV/EBITDA on our estimates')
prs.save(sys.argv[1]); print('v2fix ok')
