import json, openpyxl
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from openpyxl.utils import get_column_letter as L

A = json.load(open('/tmp/claude-0/s/853880844290/scratchpad/adani.json'))
J = json.load(open('/tmp/claude-0/s/853880844290/scratchpad/jsw.json'))
Y = ['FY25', 'FY26', 'FY27E', 'FY28E', 'FY29E']
OUT = '/home/user/Power/deck/model/JSW Infra vs Adani Ports_Valuation Summary.xlsx'

BLUE = '336699'
F = lambda **k: Font(**{'name': 'Arial', 'size': 10, **k})
hdr = F(bold=True, color=BLUE); lab = F(bold=True); txt = F(); inp = F(color='0000FF'); grn = F(color='008000')
LFILL = PatternFill('solid', fgColor='DCE6F1')
thinb = Side(style='thin', color=BLUE); grey = Side(style='thin', color='BFBFBF')
C = Alignment(horizontal='center', vertical='center', wrap_text=True); R = Alignment(horizontal='right', vertical='center'); Lft = Alignment(horizontal='left', vertical='center')

wb = openpyxl.Workbook()
ws = wb.active; ws.title = 'Valuation Summary'
ip = wb.create_sheet('Inputs')
for s in (ws, ip): s.sheet_view.showGridLines = False

# ---------------- Inputs (model values, full precision)
ip['B2'] = 'Inputs – model values (Rs. mn unless stated)'; ip['B2'].font = F(bold=True, size=11, color=BLUE)
heads = ['Item', 'Unit'] + Y + ['Source']
r0 = 4
for j, h in enumerate(heads):
    c = ip.cell(r0, 2 + j, h); c.font = hdr; c.alignment = C; c.border = Border(bottom=thinb)
rows = [('rev', 'Revenue', 'Rs. mn', 'NewFinSumm row 5', 'New FinSumm row 5'),
        ('ebitda', 'EBITDA', 'Rs. mn', 'NewFinSumm row 7', 'New FinSumm row 7'),
        ('apat', 'PAT, adjusted for exceptionals', 'Rs. mn', 'NewFinSumm row 15', 'New FinSumm row 15'),
        ('eps', 'EPS, adjusted', 'Rs./ share', 'NewFinSumm row 16', 'New FinSumm row 16'),
        ('roe', 'RoE', '%', 'NewFinSumm row 62', 'New FinSumm row 63'),
        ('roic', 'RoIC (pre-tax)', '%', 'NewFinSumm row 65', 'New FinSumm row 66')]
REF = {}
r = r0 + 1
for comp, D, model in (('Adani Ports', A, 'Adani Ports & SEZ model'), ('JSW Infra', J, 'JSW Infra model')):
    ip.cell(r, 2, comp).font = lab; ip.cell(r, 2).fill = LFILL
    for j in range(len(heads) - 1): ip.cell(r, 3 + j).fill = LFILL
    r += 1
    for key, name, unit, sj, sa in rows:
        ip.cell(r, 2, name).font = txt; ip.cell(r, 3, unit).font = txt
        for j, y in enumerate(Y):
            c = ip.cell(r, 4 + j, D[key][y]); c.font = inp
            c.number_format = '0.0%' if unit == '%' else ('#,##0.00' if key == 'eps' else '#,##0.0')
        ip.cell(r, 9, f"{model}, {sj if comp == 'JSW Infra' else sa}").font = F(italic=True, color='808080')
        REF[(comp, key)] = r
        r += 1
    # scalars
    sc = [('cmp', 'CMP', 'Rs./ share', 1835 if comp == 'Adani Ports' else 320, '#,##0'),
          ('sh', 'Shares outstanding', 'mn', D['shares']['FY26'] if comp == 'Adani Ports' else 2330, '#,##0.0'),
          ('nd', 'Net debt, FY26', 'Rs. mn', D['nd']['FY26'], '#,##0.0'),
          ('tpm', 'Target price basis', '', '18x EV/EBITDA', '@'),
          ('tp', 'Target price', 'Rs./ share', 2180 if comp == 'Adani Ports' else 360, '#,##0')]
    for key, name, unit, val, nf in sc:
        ip.cell(r, 2, name).font = txt; ip.cell(r, 3, unit).font = txt
        c = ip.cell(r, 4, val); c.font = inp; c.number_format = nf
        src = {'cmp': 'Report CMP, 16-Dec-2026', 'sh': ('New FinSumm row 76' if comp == 'Adani Ports' else 'NewFinSumm row 75, FY27E onwards (post-QIP)'),
               'nd': ('New FinSumm row 34' if comp == 'Adani Ports' else 'Valuation row 15'), 'tpm': 'Report', 'tp': 'Report (Avendus Spark)'}[key]
        ip.cell(r, 9, src).font = F(italic=True, color='808080')
        REF[(comp, key)] = r; r += 1
    r += 1
ip.column_dimensions['A'].width = 2; ip.column_dimensions['B'].width = 32; ip.column_dimensions['C'].width = 11
for j in range(4, 9): ip.column_dimensions[L(j)].width = 12
ip.column_dimensions['I'].width = 48

I = lambda comp, key, j=0: f"Inputs!{L(4 + j)}{REF[(comp, key)]}"
COMPS = ['Adani Ports', 'JSW Infra']

# ---------------- Valuation Summary (slide layout)
ws['B2'] = 'Valuation Summary'; ws['B2'].font = F(bold=True, size=14)
ws.column_dimensions['A'].width = 2; ws.column_dimensions['B'].width = 16
for j in range(3, 21): ws.column_dimensions[L(j)].width = 9.5

def table(top, groups, lead):
    """groups: list of (title, [subheaders], kind). lead: list of (header, formula_fn, fmt) single columns before groups."""
    col = 3
    spans = []
    for h, fn, fmt in lead:
        ws.cell(top + 1, col, h).font = hdr; ws.cell(top + 1, col).alignment = C
        for k, comp in enumerate(COMPS):
            c = ws.cell(top + 2 + k, col, fn(comp)); c.font = txt; c.number_format = fmt; c.alignment = C
        col += 1
    if lead: spans.append((3, col - 1))
    for title, subs, fn, fmt in groups:
        start = col
        ws.cell(top, col, title).font = hdr; ws.cell(top, col).alignment = C
        for j, sh in enumerate(subs):
            ws.cell(top + 1, col, sh).font = hdr; ws.cell(top + 1, col).alignment = C
            for k, comp in enumerate(COMPS):
                v = fn(comp, j)
                c = ws.cell(top + 2 + k, col, v); c.font = txt; c.alignment = C
                c.number_format = fmt if not isinstance(fmt, list) else fmt[j]
            col += 1
        ws.merge_cells(start_row=top, start_column=start, end_row=top, end_column=col - 1)
        spans.append((start, col - 1))
    last = col - 1
    # first column
    for rr in range(top, top + 4):
        c = ws.cell(rr, 2); c.fill = LFILL
    for k, comp in enumerate(COMPS):
        ws.cell(top + 2 + k, 2, comp).font = lab; ws.cell(top + 2 + k, 2).alignment = Lft
    # borders: outer box, group separators, header bottom, grey row lines
    for rr in range(top, top + 4):
        for cc in range(2, last + 1):
            left = thinb if (cc == 2 or any(cc == s for s, e in spans)) else None
            right = thinb if (cc == last or any(cc == e for s, e in spans)) else None
            topb = thinb if rr == top else (thinb if (rr == top + 1 and any(s <= cc <= e for s, e in spans if e - s >= 1 and s >= 3 and not (lead and s == 3))) else None)
            bottom = thinb if rr in (top + 1, top + 3) else (grey if rr == top + 2 else None)
            ws.cell(rr, cc).border = Border(left=left, right=right, top=topb, bottom=bottom)
    ws.row_dimensions[top].height = 22; ws.row_dimensions[top + 1].height = 30
    ws.row_dimensions[top + 2].height = 22; ws.row_dimensions[top + 3].height = 22

# table 1
t1 = 4
table(t1,
      [('Consolidated Revenues (Rs. bn)', Y, lambda comp, j: f"={I(comp, 'rev', j)}/1000", '#,##0.0'),
       ('Consolidated EBITDA (Rs. bn)', Y, lambda comp, j: f"={I(comp, 'ebitda', j)}/1000", '#,##0.0'),
       ('Consolidated PAT (Rs. bn) - Adjusted for Exceptionals', Y, lambda comp, j: f"={I(comp, 'apat', j)}/1000", '#,##0.0')],
      [('CMP, Rs./ sh.', lambda comp: f"={I(comp, 'cmp')}", '#,##0'),
       ('Mcap (Rs. bn)', lambda comp: f"={I(comp, 'cmp')}*{I(comp, 'sh')}/1000", '#,##0.0'),
       ('EV (Rs. bn)', lambda comp: f"=D{t1 + 2 + COMPS.index(comp)}+{I(comp, 'nd')}/1000", '#,##0.0')])
EVc = lambda comp: f"$E${t1 + 2 + COMPS.index(comp)}"
CMPc = lambda comp: f"$C${t1 + 2 + COMPS.index(comp)}"
REVc = lambda comp, j: f"{L(6 + j)}{t1 + 2 + COMPS.index(comp)}"
EBc = lambda comp, j: f"{L(11 + j)}{t1 + 2 + COMPS.index(comp)}"
PATc = lambda comp, j: f"{L(16 + j)}{t1 + 2 + COMPS.index(comp)}"
# table 2
t2 = 10
table(t2,
      [('EPS (Rs./ share)', Y, lambda comp, j: f"={I(comp, 'eps', j)}", '#,##0.0'),
       ('Implied P/E (x)', Y, lambda comp, j: f"={CMPc(comp)}/{L(3 + j)}{t2 + 2 + COMPS.index(comp)}", '0.0'),
       ('EV/EBITDA (x)', Y, lambda comp, j: f"={EVc(comp)}/{EBc(comp, j)}", '0.0'),
       ('CAGR (FY26-FY29E)', ['PAT', 'EBITDA'], lambda comp, j: (f"=({PATc(comp, 4)}/{PATc(comp, 1)})^(1/3)-1" if j == 0 else f"=({EBc(comp, 4)}/{EBc(comp, 1)})^(1/3)-1"), '0.0%')],
      [])
# table 3
t3 = 16
table(t3,
      [('EBITDA Margin, %', Y, lambda comp, j: f"={EBc(comp, j)}/{REVc(comp, j)}", '0.0%'),
       ('RoE, %', Y, lambda comp, j: f"={I(comp, 'roe', j)}", '0.0%'),
       ('RoIC (Pre-Tax)*, %', Y, lambda comp, j: f"={I(comp, 'roic', j)}", '0.0%'),
       ('Our Target Price', ['@ FY28E', 'Rs./ share'], lambda comp, j: (f"={I(comp, 'tpm')}" if j == 0 else f"={I(comp, 'tp')}"), ['@', '#,##0'])],
      [])
ws.cell(t3 + 5, 2, 'Source: Company, Avendus Spark Research').font = F(italic=True, size=8)
ws.column_dimensions['R'].width = 13
wb.save(OUT)
print('saved', OUT)
