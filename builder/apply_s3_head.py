"""Section 3 (thermal): add S2_ sheets from public CEA / MNRE / PPAC / company data, in the house format."""
import sys, csv, collections, datetime, os
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/patch')
from xlsxpatch import Book, q
from openpyxl.formula.translate import Translator
from openpyxl.utils import get_column_letter as gl

D = '/tmp/claude-0/s/825975579187/scratchpad/s3data'
BASE, OUT = sys.argv[1], sys.argv[2]
b = Book(BASE)
N0 = '#,##0_);(#,##0)'; N1 = '#,##0.0_);(#,##0.0)'
S = dict(title=b.style(color='FF0000'), hdr=b.style(bold=True, halign='right'), blk=b.style(bold=True, bottom=True), blkline=b.style(bottom=True),
         txt=b.style(), bold=b.style(bold=True), note=b.style(color='FF0000'), in0=b.style(fmt=N0), in1=b.style(fmt=N1), in2=b.style(fmt='#,##0.00'),
         fp=b.style(fmt='0.0%'), fb0=b.style(bold=True, fmt=N0), est1=b.style(fmt=N1, fill='FFF2CC'), yel=b.style(fmt='0.0%', fill='FFF2CC'),
         yel1=b.style(fmt=N1, fill='FFF2CC'), fb1=b.style(bold=True, fmt=N1), fbx=b.style(bold=True, fmt='0.00"x"'), fx=b.style(fmt='0.00"x"'))
LOG = []

def col_of(j): return 'B' if j == 0 else gl(4 + j)

def table(sheet, r0, title, header, rows, styles, notes=()):
    ncol = max(len(header), max((len(x) for x in rows), default=1))
    for j, h in enumerate(header):
        if j and h is not None: b.set_cell(sheet, f'{col_of(j)}{r0}', string=h, style=S['hdr'])
    b.set_cell(sheet, f'B{r0+1}', string=title, style=S['blk'])
    for c in range(3, 4 + ncol): b.set_cell(sheet, f'{gl(c)}{r0+1}', style=S['blkline'])
    for i, row in enumerate(rows):
        r = r0 + 2 + i
        for j, v in enumerate(row):
            if v is None or v == '': continue
            ref = f'{col_of(j)}{r}'; st = styles[i][j] if isinstance(styles[i], (list, tuple)) else styles[i]
            if isinstance(v, str) and v.startswith('='):
                b.set_cell(sheet, ref, formula=Translator(v, origin=f'{gl(1+j)}{r}').translate_formula(ref), style=st)
            elif isinstance(v, str): b.set_cell(sheet, ref, string=v, style=S['txt'] if j == 0 else st)
            else: b.set_cell(sheet, ref, value=v, style=st)
    r = r0 + 2 + len(rows)
    for k, t in enumerate(notes): b.set_cell(sheet, f'B{r+k}', string=t, style=S['note'])
    return r + len(notes) + 1

def sheet(name, label_w=40, freeze='E5', widths=None):
    w = {'B': label_w}; w.update(widths or {})
    return b.add_sheet(name, widths=w, freeze=freeze)

def head(sh, t1, t2):
    b.set_cell(sh, 'B1', string=t1, style=S['title']); b.set_cell(sh, 'B2', string=t2, style=S['note'])

rd = lambda p: list(csv.DictReader(open(os.path.join(D, p))))
num = lambda x: float(x) if x not in (None, '') else None

