"""Fix user's Transmission Master (approved 22-Dec-26): names, totals, PGCIL blocks, plan link, Barmer-II linkage. XML-level edits."""
import sys, openpyxl
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/patch')
from xlsxpatch import Book
SRC, OUT = sys.argv[1], sys.argv[2]
wb = openpyxl.load_workbook(SRC)
m = Book(SRC)
st = lambda sh, ref: (m.get_cell(sh, ref).get('s') if m.get_cell(sh, ref) is not None else None)
log = []
# 1+3: developer names in Bids col F
MAP = {'Power Grid': 'PGCIL', 'Adani Transmission': 'Adani Energy Solutions', 'Sterlite Power': 'Resonia (Sterlite Power)', 'G R Infra': 'GR Infra',
       'Shivalaya Construction': 'Shivalaya Construction Limited', 'DRAIPL': 'Agarwal Infracon (DRAIL)', 'Reliance': 'Reliance Power'}
B = wb['Bids']; n = 0
for r in range(3, B.max_row + 1):
    v = B.cell(r, 6).value
    if isinstance(v, str) and v.strip() in MAP and v != MAP[v.strip()]:
        m.set_cell('Bids', f'F{r}', string=MAP[v.strip()], style=st('Bids', f'F{r}')); n += 1
        log.append(('Bids', f'F{r}', v, MAP[v.strip()], 'Developer name standardised (brand / alias)'))
# 2: totals
for r in list(range(4, 14)):
    m.set_cell('Summary', f'V{r}', formula=f'SUM(C{r}:U{r})', style=st('Summary', f'V{r}'))
log.append(('Summary', 'V4:V13', '=SUM(C:T) (excluded FY27)', '=SUM(C:U)', 'Total now includes FY27 YTD'))
for r in range(29, 39):
    m.set_cell('Summary', f'V{r}', formula=f'SUM(C{r}:U{r})', style=st('Summary', f'V{r}'))
log.append(('Summary', 'V29:V38', '=SUM(C:R) (excluded FY25-FY27)', '=SUM(C:U)', 'Project count total now includes FY25-FY27 YTD'))
# PGCIL value block (row 43-46): fix header, add FY27 YTD column P
m.set_cell('Summary', 'O43', string='FY26', style=st('Summary', 'O43'))
m.set_cell('Summary', 'P43', string='YTDFY27', style=st('Summary', 'O43'))
m.set_cell('Summary', 'P44', formula='(U4)/1000', style=st('Summary', 'O44'))
m.set_cell('Summary', 'P45', formula='(U13)/1000', style=st('Summary', 'O45'))
m.set_cell('Summary', 'P46', formula='P44/P45', style=st('Summary', 'O46'))
log.append(('Summary', 'O43, P43:P46', "header 'YTDFY26'; block ended FY26", "header 'FY26'; added YTDFY27 (=U4, U13)", 'PGCIL value/share block extended'))
# PGCIL count block (rows 48-51): extend N..P = FY25, FY26, YTDFY27
for col, src in (('N', 'S'), ('O', 'T'), ('P', 'U')):
    m.set_cell('Summary', f'{col}48', formula=f'{col}43', style=st('Summary', 'M48'))
    m.set_cell('Summary', f'{col}49', formula=f'{src}29', style=st('Summary', 'M49'))
    m.set_cell('Summary', f'{col}50', formula=f'{src}38', style=st('Summary', 'M50'))
    m.set_cell('Summary', f'{col}51', formula=f'{col}49/{col}50', style=st('Summary', 'M51'))
log.append(('Summary', 'N48:P51', 'count block ended FY24', 'extended to FY25, FY26, YTDFY27', 'PGCIL project-count block extended'))
# 4: plan split
P = 'FY27-36 Plan'
old = [wb[P][c].value for c in ('C13', 'C14', 'C15')]
m.set_cell(P, 'C13', formula='S5', style=st(P, 'C13'))
m.set_cell(P, 'C14', formula='S6', style=st(P, 'C14'))
m.set_cell(P, 'C15', formula='S7+S8+S9', style=st(P, 'C15'))
m.set_cell(P, 'B15', string='Yet to be awarded (incl. NCT approved and under planning)', style=st(P, 'B15'))
log.append((P, 'C13:C15, B15', f'typed {old[0]} / {old[1]} / {old[2]}', '=S5 / =S6 / =S7+S8+S9 (2,899 / 769 / 4,266; total 7,933)', 'Linked to the CEA TBCB status split in S5:S10 (same Rs7,933bn total)'))
# 5: Barmer-II linkage
m.set_cell('HVDC', 'J20', string='*Barmer-II: 6 GW*', style=st('HVDC', 'J20'))
log.append(('HVDC', 'J20', '*Barmer-II 6 GW HVDC LCC Corridor*', '*Barmer-II: 6 GW*', 'Lookup key now matches Bids row 185 (award Sep-26, PGCIL, Rs249.7bn)'))
MP = 'Master Pipeline'
for ref, val in (('J6', 'Awarded (TBCB) - PGCIL, Sep-26'), ('K6', 'Awarded to Power Grid (Bids sheet row 185, est. cost Rs249.7bn)'), ('N6', 'PGCIL')):
    old = wb[MP][ref].value
    m.set_cell(MP, ref, string=val, style=st(MP, ref)); log.append((MP, ref, str(old)[:60], val, 'Barmer-II status updated to awarded'))
# change log sheet
CL = 'Change_Log'
m.add_sheet(CL, widths={'A': 6, 'B': 22, 'C': 18, 'D': 40, 'E': 48, 'F': 50})
hdr = ['#', 'Sheet', 'Cell', 'Old', 'New', 'Why']
bold = m.style(bold=True, color='FFFFFF', fill='336699')
nrm = m.style(size=9, wrap=True)
for j, h in enumerate(hdr): m.set_cell(CL, f"{'ABCDEF'[j]}1", string=h, style=bold)
for i, row in enumerate(log, 2):
    m.set_cell(CL, f'A{i}', value=i - 1, style=nrm)
    for j, v in enumerate(row): m.set_cell(CL, f"{'BCDEF'[j]}{i}", string=str(v), style=nrm)
m.set_cell(CL, f'B{len(log)+3}', string='Edits approved by the user on 22-Dec-2026 (Claude). Values in Bids col G (estimated cost) unchanged.', style=nrm)
m.save(OUT); print('saved', OUT, 'name edits', n, 'log rows', len(log))
