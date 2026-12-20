import sys; sys.path.insert(0,'/tmp/claude-0/s/825975579187/scratchpad/patch')
from xlsxpatch import Book
b=Book('/tmp/claude-0/s/825975579187/scratchpad/src2/ci/m.xlsx')
blue=b.style(color='0000FF', fmt='#,##0_);(#,##0)')
b.set_cell('Captive','AD46', value=14400, style=blue)
for c in ('AJ','AK'):
    b.set_cell('Captive',f'{c}46', value=12000, style=blue); b.set_cell('Captive',f'{c}47', value=2000, style=blue)
b.set_cell('Captive','AJ2', string='FY33E', style=b.style(bold=True)); b.set_cell('Captive','AK2', string='FY34E', style=b.style(bold=True))
L=b.add_sheet('Change_Log', widths={'A':2,'B':6,'C':14,'D':8,'E':12,'F':12,'G':90,'H':16,'I':12}, gridlines=False)
h=b.style(bold=True, color='FFFFFF', fill='336699'); t=b.style()
for j,x in enumerate(['#','Sheet','Cell','Old','New','Why / evidence','Approved','Date']): b.set_cell(L, f'{"BCDEFGHI"[j]}3', string=x, style=h)
row=['1','Captive','AD46','12,000','14,400','FY27 C&I solar incl. C&I rooftop: C&I ground-mount 10,000 (unchanged) + C&I rooftop 4,400 (rooftop +12.8 GW Apr-Nov 2026 per MNRE, full year 19.2 GW at the same pace, C&I share 23% as in FY26). Feeds Demand-Supply Model UC sheet G224 (C&I ground-mount = AD46 - G228)','User, 20-Dec-26','20-Dec-2026']
for j,x in enumerate(row): b.set_cell(L, f'{"BCDEFGHI"[j]}4', string=x, style=t)
row2=['2','Captive','AJ46:AK47','(blank)','12,000 / 2,000','FY33-FY34 C&I solar and wind held at FY32 level (the sheet ended at FY32, so the Demand-Supply Model read zero for FY33-34). Assumption by Claude (user away), 20-Dec-26','Claude','20-Dec-2026']
for j,x in enumerate(row2): b.set_cell(L, f'{"BCDEFGHI"[j]}5', string=x, style=t)
b.set_cell(L,'B1', string="Change log – edits to C&I Database_1 (copy)", style=b.style(bold=True))
b.save('/home/user/Power/CI_Database_1_v2.xlsx'); print('ok')
