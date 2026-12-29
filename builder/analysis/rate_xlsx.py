"""One-sheet backup for the interest-rate sensitivity slide: table (inputs blue, formulas black), chart picture, annual-report extracts."""
import json, openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.drawing.image import Image as XI
S = '/tmp/claude-0/s/825975579187/scratchpad/'
I = json.load(open(S + 'ratexl/inputs.json')); SN = S + 'ratexl/snips/'
NDE = {'Adani Green': 8.88, 'ACME Solar': 7.20, 'JSW Energy': 6.64, 'NTPC Green': 11.57, 'Tata Power': 4.29, 'SJVN': 8.83,
       'Torrent Power': 2.06, 'NTPC': 4.69, 'Power Grid': 3.66, 'NHPC': 9.26}
NDE_SRC = {'Adani Green': 'Consolidated r216', 'ACME Solar': 'Consolidated r246', 'JSW Energy': 'Consol r269', 'NTPC Green': 'Consol r229',
           'Tata Power': 'Consolidated r433', 'SJVN': 'New Consol r219', 'Torrent Power': 'Consolidated r225', 'NTPC': 'Consol r252',
           'Power Grid': 'Consolidated r233', 'NHPC': 'Consol r238'}
snips = {'Adani Green': ['crop_00_Adani_Green_p299.png'], 'ACME Solar': ['crop_01_ACME_Solar_p348.png'], 'JSW Energy': ['crop_02_JSW_Energy_p318.png'],
         'NTPC Green': ['crop_03_NTPC_Green_p304.png', 'crop_04_NTPC_Green_p305.png'], 'Tata Power': ['crop_05_Tata_Power_p318.png'], 'SJVN': ['crop_06_SJVN_p238.png'],
         'Torrent Power': ['crop_07_Torrent_Power_p550.png', 'crop_08_Torrent_Power_p551.png'], 'NTPC': ['crop_09_NTPC_p245.png', 'crop_10_NTPC_p245.png'],
         'Power Grid': ['crop_11_Power_Grid_p338.png', 'crop_12_Power_Grid_p339.png'], 'NHPC': ['crop_13_NHPC_p574.png']}
quote = {'Adani Green': '+50bp: PBT falls Rs320cr (rupee loans) + Rs92cr (dollar loans)', 'ACME Solar': '+100bp: Rs1,789.69mn (variable-rate debt Rs178,969mn of Rs189,880mn)',
         'JSW Energy': '+50bp: PBT falls Rs286.62cr (floating debt Rs57,325cr)', 'NTPC Green': '+50bp: Rs139.49cr, of which Rs72.48cr would be capitalised',
         'Tata Power': '+50bp: PBT falls Rs208.05cr', 'SJVN': '+50bp: PBT falls Rs155.52cr (floating debt Rs31,103cr)', 'Torrent Power': '+50bp: PBT falls Rs42.73cr (floating debt Rs8,545cr)',
         'NTPC': '+50bp: Rs695.81cr, of which Rs93.38cr capitalised and recovered through tariff', 'Power Grid': 'Not disclosed: interest recovered through CERC tariff',
         'NHPC': 'No P&L impact: floating interest recovered through tariff'}
navy = '1F3864'; thin = Side(style='thin', color='BFBFBF'); F = lambda **k: Font(name='Arial', size=9, **k)
wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Rate_Sensitivity'; ws.sheet_view.showGridLines = False
ws.column_dimensions['A'].width = 2
for c, w in {'B': 16, 'C': 16, 'D': 14, 'E': 12, 'F': 11, 'G': 11, 'H': 12, 'I': 12, 'J': 11, 'K': 12, 'L': 16, 'M': 8, 'N': 52, 'O': 14}.items(): ws.column_dimensions[c].width = w
ws['B2'] = 'Interest-Rate Sensitivity of Power Utilities – FY26 (company-disclosed)'; ws['B2'].font = Font(name='Arial', size=12, bold=True, color=navy)
ws['B3'] = "How to read: each company's FY26 annual report states how much profit before tax would fall if interest rates were 0.5% higher. We take that figure, remove any part the company says is capitalised, double it for a 1% rise, take off 25% tax and divide by FY26 PAT."
ws['B4'] = 'Blue = number from the annual report or model; black = formula. Tax rate:'; ws['K4'] = 0.25; ws['K4'].number_format = '0%'; ws['K4'].font = F(color='0000FF')
for r in (3, 4): ws.cell(r, 2).font = F()
H = ['Company', 'Type', 'Fall in PBT if rates +0.5% (Rs cr)', 'Less: capitalised (Rs cr)', 'Net (Rs cr)', 'For +1% (Rs cr)', 'After tax (Rs cr)', 'FY26 PAT (Rs cr)',
     'Fall in FY26 PAT', 'Net debt / EBITDA FY26 (model)', 'Model cell', 'Rank', 'What the annual report says', 'Source']
hr = 6
for j, h in enumerate(H):
    c = ws.cell(hr, 2 + j, h); c.font = F(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor=navy)
    c.alignment = Alignment(wrap_text=True, vertical='center', horizontal='center' if j > 1 else 'left')
ws.row_dimensions[hr].height = 36
rows = I['companies']; n = len(rows); r0 = hr + 1
for k, co in enumerate(rows):
    r = r0 + k; nm = co['name']
    vals = [nm, co['type'], None, co['capitalised'], f'=D{r}-E{r}', f'=F{r}*2', f'=G{r}*(1-$K$4)', co['pat26_bn'] * 100, f'=IFERROR(H{r}/I{r},0)',
            NDE[nm], NDE_SRC[nm], f'=RANK(J{r},$J${r0}:$J${r0+n-1})', quote[nm], None]
    for j, v in enumerate(vals): ws.cell(r, 2 + j, v)
    ws.cell(r, 4).value = '=1789.69/10/2' if nm == 'ACME Solar' else co['pbt_50bp']
    s = ws.cell(r, 15, f"AR FY26 p.{co['page']}"); s.hyperlink = f"{co['url']}#page={co['page']}"; s.font = F(color='0563C1', underline='single')
    for j in range(2, 16):
        c = ws.cell(r, j); c.border = Border(bottom=thin)
        if j != 15: c.font = F(color='0000FF') if j in (4, 5, 9, 11) else F(bold=(j == 10))
        c.alignment = Alignment(vertical='center', wrap_text=(j == 14))
    for j, fmt in ((4, '#,##0.0'), (5, '#,##0.0'), (6, '#,##0.0'), (7, '#,##0.0'), (8, '#,##0.0'), (9, '#,##0'), (10, '0.0%'), (11, '0.0"x"'), (13, '0')):
        ws.cell(r, j).number_format = fmt
    ws.row_dimensions[r].height = 24
ws.cell(r0 + n, 2, 'ACME discloses a 1% change in Rs mn: Rs1,789.69mn / 10 / 2 = Rs89.5cr for 0.5%. NTPC and NTPC Green: part of the extra interest is capitalised (added to plant cost), so it does not hit profit. Power Grid and NHPC: interest is recovered through CERC tariff, so 0.').font = F(italic=True)
ws.freeze_panes = f'C{r0}'
cr = r0 + n + 2
ws.cell(cr, 2, 'Chart (as on the report slide)').font = Font(name='Arial', size=10, bold=True, color=navy)
im = XI(S + 'rev13/chart11.png'); sc = 820 / im.width; im.width = 820; im.height = int(im.height * sc); ws.add_image(im, f'B{cr+1}')
r = cr + 1 + int(im.height / 20) + 3
ws.cell(r, 2, 'Annual-report extracts (FY26, consolidated)').font = Font(name='Arial', size=10, bold=True, color=navy); r += 2
for co in rows:
    nm = co['name']; ws.cell(r, 2, f"{nm} – {quote[nm]}").font = F(bold=True); r += 1
    for f in snips[nm]:
        im = XI(SN + f)
        if im.width > 620: s_ = 620 / im.width; im.width = 620; im.height = int(im.height * s_)
        ws.add_image(im, f'B{r}'); r += int(im.height / 20) + 2
    r += 1
wb.save('/home/user/Power/final/Power_Interest_Rate_Sensitivity.xlsx'); print('saved')
