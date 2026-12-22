"""Source register: one row per slide - section, headline, on-slide source line, detailed source note and data tab.
Reads the deck and the slide-data workbook written by build2.py. Output: /home/user/Power/Source_Register.xlsx"""
import sys, openpyxl
from pptx import Presentation
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
deck, data, out = sys.argv[1], sys.argv[2], sys.argv[3]
P = Presentation(deck); D = openpyxl.load_workbook(data, read_only=True)
notes = {}
for ws in D.worksheets:
    a = [r for r in ws.iter_rows(min_row=1, max_row=3, max_col=1, values_only=True)]
    head = (a[0][0] or '') if a else ''; src = (a[1][0] or '') if len(a) > 1 else ''; nt = (a[2][0] or '') if len(a) > 2 else ''
    notes[ws.title] = (head, src, nt)
wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Source_Register'
F = Font(name='Arial', size=9); FW = Font(name='Arial', size=9, bold=True, color='FFFFFF'); FS = Font(name='Arial', size=9, bold=True)
NAVY = PatternFill('solid', fgColor='336699'); SEC = PatternFill('solid', fgColor='ADC1D6'); T1 = PatternFill('solid', fgColor='E4ECF5'); T2 = PatternFill('solid', fgColor='C9D7E8')
ws['B1'] = 'Source register - India Power Sector Update (one row per slide)'; ws['B1'].font = Font(name='Arial', size=10, bold=True, color='C00000')
ws['B2'] = 'Data tab = sheet in Industry_Section_Slide_Data.xlsx holding the chart data. Detailed source = document / database sheet / method behind the numbers. Model = India_Power_Demand_Supply_Model.xlsx.'; ws['B2'].font = Font(name='Arial', size=8, italic=True)
hdr = ['Slide', 'Section', 'Headline', 'Source line on slide', 'Detailed source / method', 'Data tab']
for j, h in enumerate(hdr): c = ws.cell(4, j + 2, h); c.font = FW; c.fill = NAVY; c.alignment = Alignment(wrap_text=True, vertical='center')
r = 5; section = ''
byhead = {}
for tab, (head, src, nt) in notes.items():
    h = head.split(': ', 1)[1] if head.startswith('Page') and ': ' in head else head
    byhead[h.strip()] = tab
for i, s in enumerate(P.slides, 1):
    tx = [sh.text_frame.text.strip() for sh in s.shapes if sh.has_text_frame and sh.text_frame.text.strip()]
    tab = next((byhead[t] for t in tx if t in byhead), None)
    if tab is None:
        section = next((t for t in tx if not t.startswith('Page') and 'India Power' not in t and t not in ('Data', 'Comments')), section)
        ws.cell(r, 2, i); ws.cell(r, 3, section)
        for j in range(2, 8): ws.cell(r, j).fill = SEC; ws.cell(r, j).font = FS
        r += 1; continue
    head, src, nt = notes[tab]
    h = head.split(': ', 1)[1] if ': ' in head else head
    srcline = next((t for t in tx if t.startswith('Source')), src)
    vals = [i, section, h, srcline, (nt or '').replace('Note: ', ''), tab]
    for j, v in enumerate(vals):
        c = ws.cell(r, j + 2, v); c.font = F; c.alignment = Alignment(wrap_text=True, vertical='top'); c.fill = T1 if r % 2 else T2
    r += 1
for col, w in zip('ABCDEFG', [2, 6, 22, 60, 45, 80, 8]): ws.column_dimensions[col].width = w
ws.freeze_panes = 'D5'; ws.sheet_view.showGridLines = False
wb.save(out); print('register rows', r - 5)
