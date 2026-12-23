"""Pages 1-3 of the comps: a straight copy of Power Comps Master 'Comparison_1' (no recomputation)."""
import sys, openpyxl
from pptx import Presentation
PPT, MASTER, OUT = sys.argv[1:4]
C = openpyxl.load_workbook(MASTER, data_only=True)['Comparison_1']
P = Presentation(PPT)
COLS = 'DEFGHIJKLMNO'
MAP1 = {1: 5, 2: 6, 3: 7, 4: 8, 5: 9, 6: 10, 7: 11, 8: 12, 11: 15, 12: 16, 13: 17, 15: 20, 16: 21, 18: 23, 19: 24, 20: 25, 21: 26, 23: 28, 24: 29, 25: 30, 26: 31, 27: 32, 28: 33, 29: 34}
MAP2 = {1: 36, 2: 37, 4: 40, 5: 41, 6: 42, 7: 43, 10: 46, 11: 47, 12: 48, 13: 49, 14: 50, 17: 53, 18: 54}
MAP3 = {2: 59, 3: 60, 6: 63, 7: 64, 10: 67, 11: 68}
PCT1 = {7, 8, 15, 16, 18, 19, 20, 21, 23, 28}
def fp(v): return f'({abs(v) * 100:.0f}%)' if v < 0 else f'{v * 100:.0f}%'
def f0(v): return f'({abs(v):,.0f})' if v < 0 else f'{v:,.0f}'
def fmt(slide, tr, v):
    if v is None: return None
    if isinstance(v, str):
        s = v.strip()
        if slide == 2 and tr in (10, 11, 12, 13, 14): return '\uf0fc' if s == 'a' else ('\uf0fb' if s == 'r' else s)
        if s.startswith('#'): return 'NA'
        try: v = float(s)
        except ValueError: return s
    if slide == 1:
        if tr in PCT1: return fp(v)
        if tr in (24, 25, 29): return f'{v:.1f}'
        return f0(v)
    if slide == 2: return fp(v) if tr in (2, 5, 17) else f0(v)
    return 'NM' if v < 0 else f'{v:.1f}x'
def set_text(cell, txt):
    p = cell.text_frame.paragraphs[0]
    if p.runs:
        p.runs[0].text = txt
        for rr in p.runs[1:]: rr._r.getparent().remove(rr._r)
    else: p.add_run().text = txt
    for extra in cell.text_frame.paragraphs[1:]: extra._p.getparent().remove(extra._p)
n = 0
for si, mp in ((0, MAP1), (1, MAP2), (2, MAP3)):
    t = [sh for sh in P.slides[si].shapes if getattr(sh, 'has_table', False)][0].table
    for tr, cr in mp.items():
        for j, col in enumerate(COLS):
            txt = fmt(si + 1, tr, C[f'{col}{cr}'].value)
            if txt is not None and t.cell(tr, 2 + j).text != txt: set_text(t.cell(tr, 2 + j), txt); n += 1
P.save(OUT); print('pages 1-3 cells updated:', n)
