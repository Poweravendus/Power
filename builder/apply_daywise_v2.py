import sys
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/patch')
from xlsxpatch import Book
SRC = '/tmp/claude-0/s/825975579187/scratchpad/db/DayWise_Peak.xlsx'
OUT = '/home/user/Power/India_Day-Wise_Peak_Demand_v2.xlsx'
b = Book(SRC); sh = 'Solar-Non-solar'; D = "'Day-wise Peak Demand'!"
sty = {c: b.get_cell(sh, f'{c}97').get('s') for c in 'BCDEFGH'}
f = {'B': '=+B97+30', 'C': f'=MAX({D}BZR143:CAU143)', 'D': f'={D}$CAR$146', 'E': '=C98+D98',
     'F': f'=MAX({D}BZR144:CAU144)', 'G': f'={D}$BZV$147', 'H': '=F98+G98'}
for c, fx in f.items(): b.set_cell(sh, f'{c}98', formula=fx, style=sty[c])
lg = b.add_sheet('S1_Change_Log', widths={'A': 22, 'B': 12, 'C': 100})
hs = b.style(bold=True, color='FFFFFF', fill='336699'); ts = b.style()
for j, h in enumerate(['Sheet', 'Cells', 'Change']): b.set_cell(lg, f'{"ABC"[j]}1', string=h, style=hs)
rows = [('Solar-Non-solar', 'B98:H98', 'Added Nov-26 (same formulas as earlier months: MAX of daily max demand met over Nov-26 columns BZR:CAU; shortage taken on the day of the monthly max – CAR for solar, BZV for non-solar). Daily data now runs to 13-Dec-26; add Dec-26 at month-end.'),
        ('Solar-Non-solar', 'rows Nov-24, Jun-25', 'Not changed. Note: the shortage cells there point to a different day than the day of the monthly max (differences under 1GW).'),
        ('Day-wise Peak Demand', '1-14 Feb 2024', 'Not changed. Data missing in source.')]
for i, r in enumerate(rows):
    for j, v in enumerate(r): b.set_cell(lg, f'{"ABC"[j]}{2+i}', string=v, style=ts)
b.save(OUT); print('saved', OUT)
