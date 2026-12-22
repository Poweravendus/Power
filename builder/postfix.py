"""Post-process deck text: standardise month-year dates in slide text and tables to Nov'26 style (charts untouched)."""
import re, sys
from pptx import Presentation
RX = re.compile(r"(?<![\d\-–])\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)-(\d{2})\b(?!-)")
def fix_tf(tf):
    n = 0
    for p in tf.paragraphs:
        for r in p.runs:
            t2 = RX.sub(r"\1'\2", r.text)
            if t2 != r.text: r.text = t2; n += 1
    return n
def run(path):
    prs = Presentation(path); n = 0
    for s in prs.slides:
        for sh in s.shapes:
            if sh.has_text_frame: n += fix_tf(sh.text_frame)
            if sh.has_table:
                for row in sh.table.rows:
                    for c in row.cells: n += fix_tf(c.text_frame)
    prs.save(path); return n
if __name__ == '__main__': print('date runs fixed', run(sys.argv[1]))
