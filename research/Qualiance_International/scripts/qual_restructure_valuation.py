"""29-Nov-2026 model restructure, steps C-E (after qual_restructure.py and the proof).

- New sheet Valuation_Matrix (investor's JSW Energy layout): P/E, EV/EBITDA and P/BV blocks, FY24-FY30E,
  live off the selected scenario; FY29E at the peer-average multiple highlighted in yellow.
- Peer table (Screener, consolidated, prices at the close of 27-Nov-2026, fetched 29-Nov-2026):
  RHP 'Basis for issue price' peers Gokaldas Exports and S P Apparels (used in the average);
  KPR Mill and Pearl Global as memo peers (investor's per-piece table). No discount.
- Valuations sheet: primary method moved to FY29E at the peer-average P/E (no SME discount);
  EV/EBITDA cross-check on FY29E EBITDA less FY28E net debt; reverse checks on FY29E.
- Scenario tabs: FY29E target and upside rows below the snapshot.
Pasted values (scenario tables, floor, sensitivities, snapshots) are written by qual_restructure_paste.py.

Usage: python3 qual_restructure_valuation.py <model.xlsx>
"""
import sys, json
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

BLUE, GREEN, BLACK, RED, WHITE = 'FF0000FF', 'FF008000', 'FF000000', 'FFC00000', 'FFFFFFFF'
NAVY = PatternFill('solid', fgColor='FF1F3864')
YEL = PatternFill('solid', fgColor='FFFFFF00')
LIGHT = PatternFill('solid', fgColor='FFDDEBF7')
A = lambda **k: Font(name='Arial', size=k.pop('size', 10), **k)

# Screener, fetched 29-Nov-2026 (Sunday): prices are the NSE close of Fri 27-Nov-2026 (Screener price chart).
# Consolidated pages (https://www.screener.in/company/<code>/consolidated/); standalone P/E from https://www.screener.in/company/<code>/.
# EV/EBITDA: EV = market cap + borrowings (Sep-2026 balance sheet) - cash equivalents (Sep-2026 'Other Assets' schedule);
# EBITDA = Screener 'Operating Profit' (sales - expenses, before other income), sum of the quarters Dec-25, Mar-26, Jun-26, Sep-26.
PEERS = [
 # name, code, price, mcap, P/E cons, P/E standalone, borrowings, cash, TTM EBITDA, BVPS cons, RHP P/E, in average
 ('Gokaldas Exports', 'GOKEX', 794, 5816, 42.7, 26.1, 1101, 33, 411, 313, 60.84, True),
 ('S P Apparels', 'SPAL', 922, 2317, 21.6, 25.2, 450, 69, 223, 402, 23.21, True),
 ('KPR Mill', 'KPRMILL', 1217, 41609, 40.0, 48.8, 340, 1569, 1516, 182, None, False),
 ('Pearl Global Industries', 'PGIL', 1441, 13327, 36.3, 219, 1218, 605, 576, 180, None, False),
]
SCREENER_QUALIANCE = 126.00   # Screener close 27-Nov-2026 (memo next to the CMP; CMP stays at Rs.137.10)


def build(path):
    wb = openpyxl.load_workbook(path)
    assert 'Valuation_Matrix' not in wb.sheetnames
    ws = wb.create_sheet('Valuation_Matrix', index=wb.sheetnames.index('Valuations') + 1)
    ws.sheet_properties.tabColor = 'FF1F3864'
    ws.sheet_view.showGridLines = False
    for col, w in zip('ABCDEFGHIJKLMNOP', [7, 46, 15, 10, 10, 10, 10, 10, 10, 10, 2, 11, 11, 11, 11, 70]):
        ws.column_dimensions[col].width = w
    YRS = ['FY24', 'FY25', 'FY26', 'FY27E', 'FY28E', 'FY29E', 'FY30E']
    YC = list('DEFGHIJ')                   # matrix columns
    PL = list('CDEFGHI')                   # P&L columns FY24..FY30E
    PLP = list('BCDEFGH')                  # previous year

    ws['A1'] = '="Scenario shown: "&Drivers!D3&"  (selector Drivers!C3 = "&Drivers!C3&"; inputs on Drivers_Bear / Drivers_Base / Drivers_Bull)"'
    ws['A1'].font = A(size=11, bold=True, color=RED)
    ws['A2'] = 'Qualiance International (NSE SME: QUALIANCE). Rs.; FY = year to 31 March; valuation year FY29E. All formulas are live off the selected scenario.'
    ws['A2'].font = A(size=8, color='FF595959')
    ws['B3'] = 'CMP (Rs.)'; ws['C3'] = '=Valuations!C2'; ws['C3'].font = A(bold=True, color=GREEN); ws['C3'].number_format = '#,##0.00'
    ws['D3'] = '<<NSE close 8-Nov-2026: please replace with Bloomberg (Valuations!C2)'; ws['D3'].font = A(size=9, color=RED)
    ws['H3'] = 'Memo: Screener close 27-Nov-2026'; ws['H3'].font = A(size=9, italic=True)
    ws['J3'] = '=Valuations!E2'; ws['J3'].font = A(color=GREEN); ws['J3'].number_format = '#,##0.00'
    ws['B4'] = 'No. of shares (crore)'; ws['C4'] = '=Valuations!C4'; ws['C4'].font = A(color=GREEN); ws['C4'].number_format = '0.0000'
    ws['B5'] = 'Market cap (Rs. crore)'; ws['C5'] = '=C3*C4'; ws['C5'].font = A(bold=True); ws['C5'].number_format = '#,##0.0'
    for r in (3, 4, 5):
        ws[f'B{r}'].font = A(bold=True); ws[f'B{r}'].fill = LIGHT; ws[f'C{r}'].fill = LIGHT

    def bar(r, text, years=True):
        for col in 'ABCDEFGHIJ':
            ws[f'{col}{r}'].fill = NAVY; ws[f'{col}{r}'].font = A(bold=True, color=WHITE)
        ws[f'B{r}'] = text
        if years:
            for col, y in zip(YC, YRS):
                ws[f'{col}{r}'] = y; ws[f'{col}{r}'].alignment = Alignment(horizontal='right')

    bar(7, 'Qualiance International - Valuation Matrix')
    P0, PRICE, MULT, MULT1 = '#,##0.0;(#,##0.0)', '#,##0;(#,##0)', '0.0"x";(0.0"x")', '0.0'

    def row(r, label, unit, formulas, fmt, bold=False, mult_cell=None, font_color=BLACK):
        ws[f'B{r}'] = label; ws[f'B{r}'].font = A(bold=bold)
        ws[f'C{r}'] = unit; ws[f'C{r}'].font = A(size=9)
        for col, f in zip(YC, formulas):
            c = ws[f'{col}{r}']; c.value = f; c.number_format = fmt; c.font = A(bold=bold, color=font_color)
            c.alignment = Alignment(horizontal='right')
        if mult_cell:
            ws[f'A{r}'] = f'={mult_cell}'; ws[f'A{r}'].font = A(size=9, color=GREEN); ws[f'A{r}'].number_format = MULT1

    def section(r, text):
        ws[f'B{r}'] = text; ws[f'B{r}'].font = A(bold=True, underline='single')

    # multiples (peer section below): P/E row 63, EV/EBITDA row 64, P/BV row 65; columns D (low), E (mid), F (high)
    section(8, 'P/E methodology')
    row(9, 'EPS (year-end shares)', 'Rs./share', [f"='P&L'!{c}33" for c in PL], P0, bold=True, font_color=GREEN)
    row(10, '="At CMP of Rs."&TEXT($C$3,"0.00")&" / share"', 'implied P/E', [f'=IF({c}9>0,$C$3/{c}9,"n.m.")' for c in YC], MULT)
    for i, (r, mc) in enumerate(zip((11, 12, 13), ('D63', 'E63', 'F63'))):
        row(r, f'="-Target price @"&TEXT(A{r},"0")&"x P/E"', 'Rs./share', [f'=$A{r}*{c}$9' for c in YC], PRICE, mult_cell=mc)
    section(15, 'EV/EBITDA methodology')
    row(16, 'EBITDA (excl. other income)', 'Rs. crore', [f"='P&L'!{c}15" for c in PL], P0, bold=True, font_color=GREEN)
    row(17, '="At CMP of Rs."&TEXT($C$3,"0.00")&" / share"', 'implied EV/EBITDA', [f'=IF({c}16>0,($C$5+{c}22)/{c}16,"n.m.")' for c in YC], MULT)
    for r, mc in zip((18, 19, 20), ('D64', 'E64', 'F64')):
        row(r, f'="-Target price @"&TEXT(A{r},"0")&"x EV/EBITDA"', 'Rs./share', [f'=($A{r}*{c}$16-{c}$21)/{c}$23' for c in YC], PRICE, mult_cell=mc)
    row(21, 'memo: net debt at the previous year end', 'Rs. crore', [f"='P&L'!{c}115" for c in PLP], P0, font_color=GREEN)
    row(22, 'memo: net debt at the year end (for EV at CMP)', 'Rs. crore', [f"='P&L'!{c}115" for c in PL], P0, font_color=GREEN)
    row(23, 'memo: shares at the year end', 'crore', [f"='P&L'!{c}32" for c in PL], '0.000', font_color=GREEN)
    for r in (21, 22, 23):
        ws[f'B{r}'].font = A(size=9, italic=True)
        for c in YC: ws[f'{c}{r}'].font = A(size=9, color=GREEN)
    section(25, 'P/BV methodology')
    row(26, 'BVPS (incl. revaluation reserve)', 'Rs./share', [f"='P&L'!{c}40/'P&L'!{c}32" for c in PL], P0, bold=True, font_color=GREEN)
    row(27, '="At CMP of Rs."&TEXT($C$3,"0.00")&" / share"', 'implied P/BV', [f'=$C$3/{c}26' for c in YC], MULT)
    for r, mc in zip((28, 29, 30), ('D65', 'E65', 'F65')):
        row(r, f'="-Target price @"&TEXT(A{r},"0.0")&"x P/BV"', 'Rs./share', [f'=$A{r}*{c}$26' for c in YC], PRICE, mult_cell=mc)
    for cell in ('I12', 'I19', 'I29'):
        ws[cell].fill = YEL; ws[cell].font = A(bold=True)
    ws['B31'] = ('EPS and BVPS on year-end shares: FY24-FY26 on 99 lakh pre-IPO shares, FY27E onward on 1.345 crore. '
                 'Implied EV/EBITDA: EV = market cap at the CMP + net debt at that year end. EV/EBITDA target = (multiple x EBITDA - net debt at the previous year end) / year-end shares. '
                 'Yellow = FY29E at the peer-average multiple (the valuation basis). "n.m." = loss or negative EBITDA.')
    ws['B31'].font = A(size=8, color='FF595959'); ws['B31'].alignment = Alignment(wrap_text=True, vertical='top')
    ws.merge_cells('B31:J31'); ws.row_dimensions[31].height = 34

    # ---------------- scenario table (values pasted by qual_restructure_paste.py) ----------------
    bar(33, 'Scenarios on FY29E (EPS, BVPS, EBITDA, net debt pasted from model runs; targets are formulas)', years=False)
    hdr = ['Scenario', 'FY29E EPS (Rs.)', '="Target @"&TEXT($E$63,"0")&"x P/E"', 'Upside vs CMP', 'FY29E BVPS (Rs.)',
           '="P/BV value @"&TEXT($E$65,"0.0")&"x"', 'FY29E EBITDA (Rs. cr)', 'FY28E net debt (Rs. cr)', '="EV/EBITDA value @"&TEXT($E$64,"0")&"x"']
    for col, h in zip('BCDEFGHIJ', hdr):
        c = ws[f'{col}34']; c.value = h; c.font = A(size=9, bold=True); c.alignment = Alignment(wrap_text=True, horizontal='right' if col != 'B' else 'left')
    ws.row_dimensions[34].height = 26
    names = ['Floor (memo: base with committed-only fill)', 'Bear', 'Base', 'Bull (management plan)']
    for i, n in enumerate(names):
        r = 35 + i
        ws[f'B{r}'] = n; ws[f'B{r}'].font = A(bold=(i == 2))
        for col, fmt in zip('CFHI', ('0.00', '0.0', '0.00', '0.00')):
            ws[f'{col}{r}'].font = A(color=BLUE); ws[f'{col}{r}'].number_format = fmt
        ws[f'D{r}'] = f'=IF(C{r}>0,C{r}*$E$63,"n.m. (loss)")'; ws[f'D{r}'].number_format = PRICE; ws[f'D{r}'].font = A(bold=True)
        ws[f'E{r}'] = f'=IF(ISNUMBER(D{r}),D{r}/$C$3-1,"n.m.")'; ws[f'E{r}'].number_format = '0%;-0%'
        ws[f'G{r}'] = f'=F{r}*$E$65'; ws[f'G{r}'].number_format = PRICE
        ws[f'J{r}'] = f'=($E$64*H{r}-I{r})/$C$4'; ws[f'J{r}'].number_format = PRICE
        for col in 'DEGJ': ws[f'{col}{r}'].alignment = Alignment(horizontal='right')
    ws['D37'].fill = YEL
    L = [
     (40, "Chance of management's plan already in the price = (CMP - base) / (bull - base)", '=($C$3-D37)/(D38-D37)', '0%;-0%'),
     (41, 'Upside on the base', '=E37', '0%;-0%'),
     (42, 'Rating on the base (BUY above +15%, HOLD -5% to +15%, SELL below -5%)', '=IF(E37>0.15,"BUY",IF(E37>=-0.05,"HOLD","SELL"))', None),
     (43, 'Nearest rating line', '=IF(ABS(E37-0.15)<ABS(E37+0.05),"BUY line (+15%)","SELL line (-5%)")', None),
     (44, 'Distance to the nearest rating line (percentage points of upside)', '=MIN(ABS(E37-0.15),ABS(E37+0.05))*100', '0.0'),
     (45, 'CMP above which the base would fall from BUY to HOLD (Rs.) = base target / 1.15', '=D37/1.15', PRICE),
     (46, 'CMP above which the base would be SELL (Rs.) = base target / 0.95', '=D37/0.95', PRICE),
     (47, 'Memo at the Screener close (J3): upside on the base', '=D37/$J$3-1', '0%;-0%'),
     (48, "Memo at the Screener close (J3): chance of management's plan in the price", '=($J$3-D37)/(D38-D37)', '0%;-0%'),
    ]
    for r, lab, f, fmt in L:
        ws[f'B{r}'] = lab; ws[f'B{r}'].font = A(bold=(r in (40, 42)))
        ws[f'D{r}'] = f; ws[f'D{r}'].font = A(bold=(r in (40, 42))); ws[f'D{r}'].alignment = Alignment(horizontal='right')
        if fmt: ws[f'D{r}'].number_format = fmt
    ws['F35'].number_format = '0.0'

    # ---------------- peers ----------------
    bar(50, 'Peers and multiples: Screener, consolidated, prices at the NSE close of 27-Nov-2026 (fetched 29-Nov-2026). No discount.', years=False)
    ph = ['Peer', 'Screener code', 'Price (Rs.)', 'Mcap (Rs. cr)', 'Trailing P/E (x)', 'EV/EBITDA (x)', 'P/BV (x)', 'P/E standalone (memo)',
          'RHP P/E at 21-Aug-2026', '', 'Borrowings Sep-26 (Rs. cr)', 'Cash Sep-26 (Rs. cr)', 'EBITDA, 4 qtrs to Sep-26 (Rs. cr)', 'Book value / share (Rs.)', 'Role and source']
    for col, h in zip('BCDEFGHIJKLMNOP', ph):
        c = ws[f'{col}51']; c.value = h or None; c.font = A(size=9, bold=True); c.alignment = Alignment(wrap_text=True, horizontal='left' if col in 'BCP' else 'right')
    ws.row_dimensions[51].height = 38
    for i, (n, code, px, mc, pe, pes, bor, cash, eb, bv, rhp, used) in enumerate(PEERS):
        r = 52 + i
        ws[f'B{r}'] = n + ('' if used else ' (memo)'); ws[f'B{r}'].font = A(bold=used)
        ws[f'C{r}'] = code; ws[f'C{r}'].font = A(size=9)
        for col, val, fmt in (('D', px, '#,##0'), ('E', mc, '#,##0'), ('F', pe, '0.0'), ('I', pes, '0.0'), ('J', rhp, '0.00'),
                              ('L', bor, '#,##0'), ('M', cash, '#,##0'), ('N', eb, '#,##0'), ('O', bv, '#,##0')):
            c = ws[f'{col}{r}']; c.value = val if val is not None else 'n.a.'; c.font = A(color=BLUE); c.number_format = fmt
            c.alignment = Alignment(horizontal='right')
        ws[f'G{r}'] = f'=(E{r}+L{r}-M{r})/N{r}'; ws[f'G{r}'].number_format = '0.0'
        ws[f'H{r}'] = f'=D{r}/O{r}'; ws[f'H{r}'].number_format = '0.00'
        src = (f'https://www.screener.in/company/{code}/consolidated/ (standalone: /company/{code}/), fetched 29-Nov-2026. '
               + ('RHP "Basis for issue price" peer (Prospectus p.77-78): in the average.' if used else
                  "Memo only: not named in the RHP; used in the investor's per-piece table." + (' Standalone P/E is not meaningful (most profit sits in overseas subsidiaries).' if code == 'PGIL' else '')))
        ws[f'P{r}'] = src; ws[f'P{r}'].font = A(size=8, color='FF595959'); ws[f'P{r}'].alignment = Alignment(wrap_text=True, vertical='top')
        ws.row_dimensions[r].height = 24
    stats = [(56, 'Average, RHP peers (USED)', 'AVERAGE', '52:F53'), (57, 'Median, RHP peers (memo)', 'MEDIAN', '52:F53'),
             (58, 'Average, all four (memo)', 'AVERAGE', '52:F55'), (59, 'Median, all four (memo)', 'MEDIAN', '52:F55')]
    for r, lab, fn, rng in stats:
        ws[f'B{r}'] = lab; ws[f'B{r}'].font = A(bold=(r == 56))
        a, b = rng.split(':')
        for col in 'FGHI':
            ws[f'{col}{r}'] = f'={fn}({col}{a}:{col}{b[1:]})'; ws[f'{col}{r}'].number_format = '0.00'
            ws[f'{col}{r}'].font = A(bold=(r == 56))
    for col in 'FGH':
        ws[f'{col}56'].fill = YEL
    ws['P56'] = 'Plain average of the two RHP peers, no discount (investor, 29-Nov-2026). Column I = standalone memo.'
    ws['P56'].font = A(size=8, color='FF595959')

    ws['B62'] = 'Multiples used in the matrix (same in bear, base and bull)'; ws['B62'].font = A(bold=True)
    for col, h in zip('DEF', ['Low (-25%)', 'Mid = peer average', 'High (+25%)']):
        ws[f'{col}62'] = h; ws[f'{col}62'].font = A(size=9, bold=True); ws[f'{col}62'].alignment = Alignment(horizontal='right', wrap_text=True)
    ws.row_dimensions[62].height = 26
    for r, lab, src, nd in ((63, 'P/E (x): average rounded to a whole number', 'F56', 0), (64, 'EV/EBITDA (x): average rounded to a whole number', 'G56', 0),
                            (65, 'P/BV (x): average rounded to one decimal (whole number would move it ~17%)', 'H56', 1)):
        ws[f'B{r}'] = lab
        ws[f'E{r}'] = f'=ROUND({src},{nd})'; ws[f'D{r}'] = f'=ROUND(E{r}*0.75,{nd})'; ws[f'F{r}'] = f'=ROUND(E{r}*1.25,{nd})'
        for col in 'DEF':
            ws[f'{col}{r}'].number_format = '0.0' if nd else '0'; ws[f'{col}{r}'].font = A(bold=(col == 'E'))
        ws[f'E{r}'].fill = YEL
    notes = [
     'Basis: consolidated trailing figures, the same basis as the RHP. Check: the RHP P/E of 23.21x for S P Apparels at Rs.930.45 (21-Aug-2026 close) implies EPS Rs.40.09 = consolidated FY26 EPS (Rs.40.16), not standalone (Rs.34.94); Gokaldas 60.84x at Rs.797.60 implies Rs.13.11, near consolidated FY26 EPS Rs.13.67 (standalone Rs.27.84).',
     'On the standalone basis the RHP-peer average would be 25.7x (26x): base FY29E target about 19% lower. The Gokaldas P/E is inflated by tariff-hit earnings (consolidated EPS Rs.22.18 FY25, Rs.13.67 FY26, Rs.18.58 trailing on Screener; P/E 60.8x in the RHP, 42.7x now).',
     'EV/EBITDA is computed from Screener figures (Screener does not show it by default): EV = market cap + borrowings - cash equivalents (Sep-2026 balance sheet; investments not deducted); EBITDA = operating profit before other income, last four quarters. To be checked on Bloomberg.',
     "KPR Mill and Pearl Global are listed as memo peers (investor's per-piece table) and are not in the average: they are not named in the offer document. Including them would lift the P/E average to 35.2x (median 38.2x).",
    ]
    for i, t in enumerate(notes):
        r = 67 + i
        ws[f'B{r}'] = t; ws[f'B{r}'].font = A(size=8, color='FF595959'); ws[f'B{r}'].alignment = Alignment(wrap_text=True, vertical='top')
        ws.merge_cells(f'B{r}:J{r}'); ws.row_dimensions[r].height = 34
    ws.freeze_panes = 'D8'

    # ---------------- Valuations sheet ----------------
    v = wb['Valuations']
    v['D2'] = 'Memo: Screener close 27-Nov-2026 (CMP kept at Rs.137.10 until replaced with Bloomberg)'; v['D2'].font = A(size=8, italic=True)
    v['E2'] = SCREENER_QUALIANCE; v['E2'].font = A(color=BLUE); v['E2'].number_format = '#,##0.00'
    v['B19'] = 'VALUATION (29-Nov-2026: FY29E, peer-average P/E, no discount) - live scenario:'
    v['B20'] = 'Peer P/E: plain average of the RHP peers (Gokaldas Exports 42.7x, S P Apparels 21.6x; Screener, consolidated, 27-Nov-2026)'
    v['C20'] = '=Valuation_Matrix!F56'; v['C20'].font = A(color=GREEN)
    v['J20'] = ('Valuation_Matrix rows 50-70. RHP "Basis for issue price" (Prospectus p.77-78) at 21-Aug-2026 prices: Gokaldas Exports 60.84x, S P Apparels 23.21x. '
                'KPR Mill 40.0x and Pearl Global 36.3x listed as memo peers, not averaged. Median of the two RHP peers = average.')
    v['B21'] = 'Discount: none (the 50% SME / concentration discount was removed 29-Nov-2026)'
    v['C21'] = 0
    v['J21'] = "Investor, 29-Nov-2026: use the plain peer average; he will finalise the multiple himself. Old basis: 50% discount to S P Apparels' 23.2x = 12x on FY28E EPS."
    v['B22'] = 'Peer-average P/E (no discount)'
    v['B23'] = 'Target P/E on FY29E EPS (x) = peer average rounded'
    v['C23'] = '=Valuation_Matrix!E63'; v['C23'].font = A(color=GREEN, bold=True)
    v['J23'] = ('Same multiple in bear, base and bull. Valuation year FY29E (March year end). Cross-reference: the IPO was priced at 10.6x pre-issue FY26 EPS and 14.4x post-issue; '
                'cash conversion has been poor (FY23-26 FCF Rs.2.9 cr vs PAT Rs.21.2 cr).')
    v['B25'] = 'FY29E EPS (Rs.)'; v['C25'] = "='P&L'!H33"
    v['B26'] = 'Target price (Rs.) = target P/E x FY29E EPS'
    v['B31'] = 'FY29E EBITDA (Rs. cr)'; v['C31'] = "='P&L'!H15"
    v['B32'] = 'EV / EBITDA multiple (x): RHP-peer average, rounded'; v['C32'] = '=Valuation_Matrix!E64'; v['C32'].font = A(color=GREEN)
    v['J32'] = ('Gokaldas 16.7x, S P Apparels 12.1x (computed from Screener figures, 27-Nov-2026; check on Bloomberg). No discount. '
                'Net debt at the previous year end (FY28E).')
    v['B34'] = 'Net debt at FY28E year end, the previous year end (Rs. cr; negative = net cash)'; v['C34'] = "='P&L'!G115"
    v['B41'] = 'FY29E PAT the CMP implies at the target P/E (Rs. cr)'
    v['B42'] = 'Model FY29E PAT, live scenario (Rs. cr)'; v['C42'] = "='P&L'!H27"
    v['B44'] = 'FY29E EPS the CMP implies (Rs.)'
    v['B45'] = 'P/E at CMP on FY27E / FY29E EPS (x)'
    v['B48'] = 'Book value per share FY29E, excl. revaluation reserve (Rs.), live scenario'; v['C48'] = "='P&L'!H42/C4"
    v['B49'] = 'Scenario results on FY29E (values pasted from model runs; re-run after changing drivers). Re-based 29-Nov-2026: FY29E at the peer-average P/E, no discount.'
    for col, h in zip('CDEFGHIJ', ['FY29E revenue', 'FY29E EBITDA', 'FY29E PAT', 'FY29E EPS', 'Target (P/E)', 'Upside', 'Rating', 'EV/EBITDA value']):
        v[f'{col}50'] = h
    v['B55'] = ('Valuation date: CMP is the NSE close of 8-Nov-2026 (Rs.137.10), to be replaced with Bloomberg (Screener close 27-Nov-2026: Rs.126.00, cell E2). '
                'Target = peer-average P/E x FY29E EPS (March year end), not discounted back.')
    v['B57'] = ('Floor, re-based 24-Nov-2026: committed-only fill (existing 80/82%, new unit 12/25/40%) with the new unit at private-label prices (Rs.1,100). '
                'Re-run and re-valued 29-Nov-2026 on FY29E at the peer-average P/E. The 11-Nov floor at Swiss prices was Rs.104 (-24%) on the old basis.')
    v['B63'] = 'Floor target (Rs.) = peer-average P/E x floor FY29E EPS'
    v['B79'] = ('29-Nov-2026: one multiple, the RHP-peer average P/E (no discount), on FY29E EPS in bear, base and bull; full matrix on Valuation_Matrix. '
                'Before: 12x FY28E EPS (50% SME discount). 24-Nov-2026: new unit priced and costed as private-label performance wear (Unit_Economics sheet).')
    v['B89'] = 'Sensitivity of the base target (FY29E EPS x peer-average P/E; one change at a time; 29-Nov-2026 run)'
    v['B95'] = 'Base at the old 12x (50% discount to S P Apparels) on FY29E EPS'
    v['B96'] = 'Base at 26x (RHP-peer average on the standalone basis) on FY29E EPS'
    v['D96'] = '=C96/C2-1'; v['D96'].number_format = v['D95'].number_format; v['D96'].font = v['D95'].font.copy()
    v['C96'].font = v['C95'].font.copy(); v['C96'].number_format = v['C95'].number_format
    v['B96'].font = v['B95'].font.copy()

    # ---------------- scenario tabs: FY29E target rows ----------------
    rm = json.load(open(__import__('os').path.join(__import__('os').path.dirname(__file__), 'qual_restructure_rowmap.json')))
    eps_r, tr = rm['snaprow']['eps'], rm['tgt_row']
    for t in ('Drivers_Bear', 'Drivers_Base', 'Drivers_Bull'):
        w = wb[t]
        w[f'I{tr}'] = f'=IF(I{eps_r}>0,I{eps_r}*Valuation_Matrix!$E$63,"n.m. (loss)")'; w[f'I{tr}'].number_format = '#,##0'
        w[f'I{tr}'].font = A(bold=True); w[f'I{tr}'].fill = YEL; w[f'I{tr}'].alignment = Alignment(horizontal='right')
        w[f'I{tr+1}'] = f'=IF(ISNUMBER(I{tr}),I{tr}/Valuation_Matrix!$C$3-1,"n.m.")'; w[f'I{tr+1}'].number_format = '0%;-0%'
        w[f'I{tr+1}'].alignment = Alignment(horizontal='right')
        w[f'K{tr}'] = '=" FY29E EPS x peer-average P/E of "&TEXT(Valuation_Matrix!$E$63,"0")&"x (RHP peers, Screener 27-Nov-2026, no discount; Valuation_Matrix row 63)."'
        w[f'K{tr+1}'] = '="vs CMP Rs."&TEXT(Valuation_Matrix!$C$3,"0.00")&" (NSE close 8-Nov-2026; replace with Bloomberg)."'
        for rr in (tr, tr + 1):
            w[f'K{rr}'].font = A(size=8, color='FF595959'); w.cell(rr, 2).value = 'Rs.' if rr == tr else '%'
    wb.save(path)


if __name__ == '__main__':
    build(sys.argv[1])
    print('done')
