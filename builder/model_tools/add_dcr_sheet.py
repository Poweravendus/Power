"""Add 'DCR Demand Supply' sheet (Dec-25 report page-33 format) to the user's Solar_Demand_Supply.xlsx.
DCR demand: rooftop + PM-KUSUM always domestic-cell; C&I and utility from FY28E (ALMM List-II assumed effective from FY28).
Supply: domestic TOPCon cell capacity (total cells less non-TOPCon), 70% utilisation on average capacity. Linked to Demand/Supply sheets."""
import sys, openpyxl
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/patch')
from xlsxpatch import Book
SRC, OUT = sys.argv[1], sys.argv[2]
V = openpyxl.load_workbook(sys.argv[3], data_only=True)   # recalculated copy for ordering players
b = Book(SRC)
S = lambda ref: b.get_cell('Demand', ref).get('s')
H, LAB, NUM, BLAB, BNUM, XIN, NIN = S('B2'), S('B3'), S('J3'), S('B7'), S('J7'), S('C16'), S('J10')
YH = S('C2')
PIN = b.style(color='0000FF', fmt='0%', size=9); PCT = b.style(fmt='0%', size=9); NOTE = b.style(italic=True, size=8)
N1 = b.style(fmt='#,##0.0_);(#,##0.0)', size=9); BN1 = b.style(bold=True, fmt='#,##0.0_);(#,##0.0)', size=9, fill='FFC000')
sh = 'DCR Demand Supply'
b.add_sheet(sh, widths={'A': 2, 'B': 42, 'C': 9, 'D': 9, 'E': 9, 'F': 9, 'G': 9, 'H': 9, 'I': 9, 'J': 11})
Y = ['FY25', 'FY26', 'FY27E', 'FY28E', 'FY29E', 'FY30E']; C = 'CDEFGH'; DC = 'HIJKLM'   # sheet col -> Demand/Supply col
def row(r, label, st=LAB): b.set_cell(sh, f'B{r}', string=label, style=st)
row(2, 'DCR Demand Supply, GW', H)
for c, y in zip(C, Y): b.set_cell(sh, f'{c}2', string=y, style=YH)
row(3, 'Share of additions needing domestic cells (ALMM List-II assumed from FY28E)', BLAB)
shares = {4: ('  Rooftop & PM Kusum', [1] * 6), 5: ('  C&I', [0, 0, 0, 1, 1, 1]), 6: ('  Utility scale', [0, 0, 0, 1, 1, 1])}
for r, (lab, vals) in shares.items():
    row(r, lab)
    for c, v in zip(C, vals): b.set_cell(sh, f'{c}{r}', value=v, style=PIN)
row(8, 'DCR Demand - AC', BLAB)
row(9, '  Rooftop & PM Kusum'); row(10, '  C&I'); row(11, '  Utility scale'); row(12, 'Total', BLAB)
row(14, 'Conversion factor (DC / AC)')
row(16, 'DCR Demand - DC', BLAB)
row(17, '  Rooftop & PM Kusum'); row(18, '  C&I'); row(19, '  Utility scale'); row(20, 'Total India - Demand - (a)', BLAB)
row(22, 'Supply - At the end of the year', BLAB)
row(23, '  TOPCon cells'); row(24, '  Non-TOPCon cells (PERC etc.)'); row(25, 'Total India - Supply - (b)', BLAB)
row(27, 'Actual TOPCon Supply*', BLAB)
row(28, '  Opening capacity'); row(29, '  Closing capacity'); row(30, 'Avg capacity available for production', BLAB)
row(31, 'Estimated utilisation*, %'); row(32, 'Actual TOPCon Supply - (c)', BLAB)
row(34, 'Net Deficit Supply (a - c)', BLAB)
nontop = [16.0, 20.0, 22.6, 22.6, 22.6, 22.6]
for i, (c, d) in enumerate(zip(C, DC)):
    b.set_cell(sh, f'{c}9', formula=f'(Demand!{d}11+Demand!{d}13)*{c}4', style=N1)
    b.set_cell(sh, f'{c}10', formula=f'Demand!{d}12*{c}5', style=N1)
    b.set_cell(sh, f'{c}11', formula=f'Demand!{d}10*{c}6', style=N1)
    b.set_cell(sh, f'{c}12', formula=f'SUM({c}9:{c}11)', style=BNUM)
    b.set_cell(sh, f'{c}14', formula=f'Demand!{d}16', style=XIN)
    for r0, r1 in ((17, 9), (18, 10), (19, 11)): b.set_cell(sh, f'{c}{r0}', formula=f'{c}{r1}*{c}$14', style=N1)
    b.set_cell(sh, f'{c}20', formula=f'SUM({c}17:{c}19)', style=BNUM)
    b.set_cell(sh, f'{c}23', formula=f'{c}25-{c}24', style=N1)
    b.set_cell(sh, f'{c}24', value=nontop[i], style=NIN)
    b.set_cell(sh, f'{c}25', formula=f'Supply!{d}43', style=BNUM)
    if i == 0: b.set_cell(sh, f'{c}29', formula=f'{c}23', style=N1)
    if i > 0:
        p = C[i - 1]
        b.set_cell(sh, f'{c}28', formula=f'{p}29', style=N1)
        b.set_cell(sh, f'{c}29', formula=f'{c}23', style=N1)
        b.set_cell(sh, f'{c}30', formula=f'AVERAGE({c}28:{c}29)', style=BNUM)
        b.set_cell(sh, f'{c}31', value=0.7, style=PIN)
        b.set_cell(sh, f'{c}32', formula=f'{c}30*{c}31', style=BNUM)
        b.set_cell(sh, f'{c}34', formula=f'{c}20-{c}32', style=BN1)
b.set_cell(sh, 'B35', string='*New TOPCon lines come on through the year and take time to stabilise, so effective supply = average of opening and closing capacity x 70% utilisation. '
           'Rooftop and PM-KUSUM already need domestic cells; C&I and utility projects assumed to need them from FY28E. Non-TOPCon (PERC) capacity per ALMM List-II, held flat.', style=NOTE)

# ---- top players (Supply sheet), FY24-FY30E, FY30E share
yrs = ['FY24', 'FY25', 'FY26', 'FY27E', 'FY28E', 'FY29E', 'FY30E']; SC = 'GHIJKLM'; TC = 'CDEFGHI'
SV = V['Supply']
def players(r0, r1, total_row, title, start, n):
    names = [(r, SV.cell(r, 2).value, SV.cell(r, 13).value or 0) for r in range(r0, r1 + 1) if SV.cell(r, 2).value and str(SV.cell(r, 2).value).strip().lower() != 'others']
    top = sorted(names, key=lambda x: -x[2])[:n]
    b.set_cell(sh, f'B{start}', string=title, style=H)
    for c, y in zip(TC, yrs): b.set_cell(sh, f'{c}{start}', string=y, style=YH)
    b.set_cell(sh, f'J{start}', string='FY30E (%)', style=YH)
    r = start + 1
    for sr, nm, _ in top:
        b.set_cell(sh, f'B{r}', formula=f'Supply!B{sr}', style=LAB)
        for c, s in zip(TC, SC): b.set_cell(sh, f'{c}{r}', formula=f'Supply!{s}{sr}', style=N1)
        b.set_cell(sh, f'J{r}', formula=f'I{r}/I${start + len(top) + 2}', style=PCT); r += 1
    b.set_cell(sh, f'B{r}', string='Others', style=LAB)
    for c in TC: b.set_cell(sh, f'{c}{r}', formula=f'{c}{r + 1}-SUM({c}{start + 1}:{c}{r - 1})', style=N1)
    b.set_cell(sh, f'J{r}', formula=f'I{r}/I${r + 1}', style=PCT)
    b.set_cell(sh, f'B{r + 1}', string='Total India', style=BLAB)
    for c, s in zip(TC, SC): b.set_cell(sh, f'{c}{r + 1}', formula=f'Supply!{s}{total_row}', style=BNUM)
    b.set_cell(sh, f'J{r + 1}', value=1, style=PCT)
    return r + 3
nxt = players(25, 42, 43, 'Cell Top Players, GW', 38, 10)
players(46, 55, 56, 'Ingot & Wafer Top Players, GW', nxt, 6)
b.save(OUT); print('saved', OUT)
