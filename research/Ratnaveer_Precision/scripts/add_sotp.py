"""Adds a 'SOTP' sheet (sum of the parts: SS and CCL valued separately on FY29E EV/EBITDA) to RATNAVEER_Model_v2.xlsx.
Run after build_model_v2.py: python3 -I add_sotp.py"""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
import sys
P = sys.argv[1] if len(sys.argv) > 1 else '/home/user/Power/research/Ratnaveer_Precision/RATNAVEER_Model_v3.xlsx'
wb = openpyxl.load_workbook(P)
if 'SOTP' in wb.sheetnames:
    del wb['SOTP']
s = wb.create_sheet('SOTP', wb.sheetnames.index('Valuation') + 1)
s.sheet_view.showGridLines = False
F = lambda b=False, c='000000', i=False, sz=9: Font(name='Arial', size=sz, bold=b, color=c, italic=i)
GREY = PatternFill('solid', fgColor='F2F2F2'); BAND = PatternFill('solid', fgColor='366092'); YEL = PatternFill('solid', fgColor='FFFF00')
for r in range(1, 45):
    for c in range(1, 12):
        s.cell(r, c).fill = GREY; s.cell(r, c).font = F()
s.column_dimensions['A'].width = 2.5; s.column_dimensions['B'].width = 52; s.column_dimensions['C'].width = 13
for c in 'DEFG':
    s.column_dimensions[c].width = 11
s.column_dimensions['H'].width = 80
N0 = '#,##0_);(#,##0);"-"_)'; PCT = '0.0%;(0.0%);"-"'
s['B1'] = 'Ratnaveer - sum of the parts (SS and CCL valued separately), FY29E, Rs. mn'; s['B1'].font = F(True, sz=11)
s['B2'] = 'Blue = input. EV/EBITDA on FY29E EBITDA; net debt at the previous year end (Mar-28E), as in the Valuation sheet.'; s['B2'].font = F(i=True, c='595959', sz=8)


def band(r, t):
    s.cell(r, 2, t).font = F(True, 'FFFFFF')
    for c in range(2, 8):
        s.cell(r, c).fill = BAND


def row(r, lab, val, fmt=N0, inp=False, bold=False, note=None):
    s.cell(r, 2, lab).font = F(bold)
    x = s.cell(r, 3, val); x.number_format = fmt or 'General'; x.font = F(bold, '0000FF' if inp else '000000')
    if note:
        s.cell(r, 8, note).font = F(i=True, c='595959', sz=8)


band(4, 'Stainless steel (SS)')
row(5, 'SS EBITDA, FY29E', '=Assumptions!I37')
row(6, 'EV/EBITDA multiple (x)', 16, '0.0', True, note='Plain average of the six SS peers on the Valuation sheet (16.2x, StockScans 22-Dec-2026).')
row(7, 'SS enterprise value', '=C5*C6', bold=True)
band(9, 'Copper clad laminates (CCL)')
row(10, 'CCL EBITDA, FY29E', '=Assumptions!I38')
row(11, 'EV/EBITDA multiple (x)', 15, '0.0', True,
    note='No listed Indian CCL maker. Listed global CCL makers: 11-27x EV/EBITDA, 16-33x trailing and 5-11x forward P/E (23-Dec-2026, CCL industry note); 12-23x P/E before the AI re-rating; Citi uses 10x forward P/E for Kingboard. 15x EV/EBITDA is inside that range: no premium for a plant not yet running.')
row(12, 'Execution discount (plant not yet running)', 0.25, PCT, True, note='Until line 1 runs and customers are named: delays already, guidance changed within days, first-time project.')
row(13, 'CCL enterprise value', '=C10*C11*(1-C12)', bold=True)
band(15, 'Equity value')
row(16, 'Total enterprise value', '=C7+C13', bold=True)
row(17, 'Less: net debt, Mar-28E', '=Financials!H67')
row(18, 'Equity value', '=C16-C17', bold=True)
row(19, 'Diluted shares (mn)', '=Valuation!C3', '0.00')
row(20, 'SOTP value per share (Rs.)', '=C18/C19', N0, bold=True)
s['C20'].fill = YEL
row(21, 'CMP (Rs.)', '=Valuation!C2', '0.00')
row(22, 'Upside / (downside)', '=C20/C21-1', PCT, bold=True)
row(23, 'Rating', '=IF(C22>0.15,"BUY",IF(C22>=-0.05,"HOLD","SELL"))', None, bold=True)
row(24, 'of which SS per share (Rs.)', '=(C7-C17)/C19', N0, note='SS alone, after all of the net debt.')
row(25, 'of which CCL per share (Rs.)', '=C13/C19', N0)
row(26, 'What the CMP pays for CCL, per share (Rs.)', '=C21-C24', N0, note='CMP less the SS value per share.')
row(27, 'CCL EV the CMP implies, as a multiple of FY29E CCL EBITDA (x)', '=(C21*C19+C17-C7)/C10', '0.0')
band(29, 'CCL multiple x execution discount: SOTP value per share (Rs.)')
s['B30'] = 'CCL EV/EBITDA (x) / discount'; s['B30'].font = F(True)
discs = [0, 0.25, 0.5]; mults = [10, 15, 20, 25]
for j, d in enumerate(discs):
    x = s.cell(30, 4 + j, d); x.number_format = '0%'; x.font = F(True, '0000FF')
for i, m in enumerate(mults):
    r = 31 + i
    x = s.cell(r, 3, m); x.number_format = '0"x"'; x.font = F(True, '0000FF')
    for j in range(len(discs)):
        col = openpyxl.utils.get_column_letter(4 + j)
        x = s[f'{col}{r}']; x.value = f'=($C$7+$C$10*$C{r}*(1-{col}$30)-$C$17)/$C$19'; x.number_format = N0
s['E32'].fill = YEL
s['B36'] = 'Base cell highlighted: 15x and 25% discount. SS at 16x throughout.'; s['B36'].font = F(i=True, c='595959', sz=8)
wb.save(P)
print('SOTP sheet added')
