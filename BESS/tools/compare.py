"""Cell-by-cell diff of two workbooks: values/formulas, number formats, font colour/bold, comments.
usage: python3 -I tools/compare.py a.xlsx b.xlsx [max_lines]"""
import sys
from openpyxl import load_workbook
a, b = load_workbook(sys.argv[1]), load_workbook(sys.argv[2])
lim = int(sys.argv[3]) if len(sys.argv) > 3 else 60
n = 0
print('sheets', a.sheetnames == b.sheetnames, a.sheetnames, b.sheetnames)
for s in a.sheetnames:
    if s not in b.sheetnames: continue
    wa, wb_ = a[s], b[s]
    R = max(wa.max_row, wb_.max_row); Cc = max(wa.max_column, wb_.max_column); k = 0
    for r in range(1, R + 1):
        for c in range(1, Cc + 1):
            x, y = wa.cell(r, c), wb_.cell(r, c)
            dv = x.value != y.value and not (isinstance(x.value, float) and isinstance(y.value, float) and abs(x.value - y.value) < 1e-9)
            df = (x.value is not None or y.value is not None) and (x.number_format != y.number_format or (x.font.color and x.font.color.rgb) != (y.font.color and y.font.color.rgb) or x.font.b != y.font.b)
            dc = (x.comment.text if x.comment else None) != (y.comment.text if y.comment else None)
            if dv or df or dc:
                k += 1; n += 1
                if n <= lim: print(f'{s}!{x.coordinate}: {repr(x.value)[:90]} | {repr(y.value)[:90]}' + (' [fmt/font]' if df and not dv else '') + (' [comment]' if dc else ''))
    print(f'-- {s}: {k} differing cells')
print('TOTAL differing cells', n)
