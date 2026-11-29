"""Restructure 29-Nov-2026 (brief sections C, D, E): new valuation basis and the Valuation_Matrix sheet.
- Multiple = plain average of the Prospectus peers' latest trailing multiples (Screener, 27-Nov-2026), no roll-forward,
  no discount, same in every scenario (was 45x FY27E = 51.6x / 1.15).
- Valuation year = FY28E = year to Dec-2028 (December year end; closest 12 months to FY29E for March-year companies).
- Net debt for EV targets = previous year end.
- Valuations sheet: primary method now FY28E at the peer-average P/E (links to Valuation_Matrix); pasted tables are
  re-pasted by rs_run_2026-11-29.py.
Usage: python3 rs_valuation_2026-11-29.py <model.xlsx>
"""
import openpyxl, sys
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

FN = sys.argv[1]
wb = openpyxl.load_workbook(FN)
BLUE, GREEN, BLACK, RED, WHITE = '0000FF', '008000', '000000', 'FF0000', 'FFFFFF'
GREY = PatternFill('solid', fgColor='D9D9D9'); YELLOW = PatternFill('solid', fgColor='FFFF00')
NAVY = PatternFill('solid', fgColor='1F3864'); LIGHT = PatternFill('solid', fgColor='DCE6F1')
def F(color=BLACK, b=False, i=False, sz=9): return Font(name='Arial', size=sz, bold=b, italic=i, color=color)

# ------------------------------------------------------------------ peers (Screener, 27-Nov-2026 close)
SCREENER_DATE = '27-Nov-2026'
PEERS = [  # name, basis, price, P/E, EV/EBITDA, P/BV, Prospectus P/E 28-Sep-2026, note
    ('Elecon Engineering', 'ELECON, consolidated', 440.95, 31.8, 16.5, 3.9, 31.63,
     'screener.in/company/ELECON/consolidated/: Stock P/E 31.8 (standalone page 33.9); EV/EBITDA 16.5 and Price/BV 3.9 from the Screener ratio chart, 27-Nov-2026.'),
    ('Shanthi Gears', 'SHANTIGEAR, standalone', 487.85, 60.8, '=(3743+5-69)/(85+12)', '=487.85/58.6', 63.39,
     'screener.in/company/SHANTIGEAR/ (no subsidiaries, so no consolidated page): Stock P/E 60.8 = Mcap Rs.3,743 cr / TTM profit before exceptionals Rs.61.5 cr. '
     'Screener gives no EV/EBITDA or P/BV chart for it: computed from Screener figures, EV = 3,743 + debt 5 - cash 69; TTM EBITDA incl. other income 85 + 12 (Screener definition, '
     'checked on Schaeffler and Timken); P/BV = 487.85 / book value 58.6. To be checked on Bloomberg.'),
    ('Schaeffler India', 'SCHAEFFLER, consolidated', 3658.90, 43.6, 25.9, 9.3, 53.74,
     'screener.in/company/SCHAEFFLER/consolidated/: Stock P/E 43.6 (standalone 42.2; ratio chart 43.5); EV/EBITDA 25.9, Price/BV 9.3 (ratio chart). December year end.'),
    ('Timken India', 'TIMKEN, consolidated', 3084.50, 51.2, 31.4, 7.4, 57.66,
     'screener.in/company/TIMKEN/consolidated/: Stock P/E 51.2 (standalone 53.2); EV/EBITDA 31.4, Price/BV 7.4 (ratio chart).'),
]
STANDALONE_PE = [33.9, 60.8, 42.2, 53.2]

# ------------------------------------------------------------------ Valuation_Matrix
if 'Valuation_Matrix' in wb.sheetnames:
    del wb['Valuation_Matrix']
m = wb.create_sheet('Valuation_Matrix')
m.sheet_view.showGridLines = False
for col, w in {'A': 6, 'B': 44, 'C': 22, 'D': 10, 'E': 10, 'F': 10, 'G': 10, 'H': 10, 'I': 10, 'J': 10, 'K': 3, 'L': 100}.items():
    m.column_dimensions[col].width = w
YRS = ['FY24A', 'FY25A', 'FY26E', 'FY27E', 'FY28E', 'FY29E', 'FY30E']
YEND = ['Dec-24', 'Dec-25', 'Dec-26', 'Dec-27', 'Dec-28', 'Dec-29', 'Dec-30']
MC = 'DEFGHIJ'          # matrix year columns
PC = 'CDEFGHI'          # P&L columns for the same years
PPREV = 'BCDEFGH'       # P&L column of the previous year end
VAL = 'H'               # FY28E column (valuation year)

def put(ref, v, color=BLACK, b=False, fmt=None, fill=None, i=False, align=None):
    c = m[ref]; c.value = v; c.font = F(color, b, i)
    if fmt: c.number_format = fmt
    if fill: c.fill = fill
    if align: c.alignment = Alignment(horizontal=align)
    return c

put('B1', 'Bonfiglioli Transmissions Ltd (NSE: BONFIG) - valuation matrix', b=True).font = F(b=True, sz=11)
put('B2', '="Scenario shown: "&Drivers!D3&"  (live; change the selector on Drivers!C3: 1 bear, 2 base, 3 bull, 4 floor memo)"', RED, b=True)
put('B3', 'CMP (Rs.), close 26-Nov-2026', b=True, fill=LIGHT); put('C3', '', fill=LIGHT)
put('D3', '=Valuations!C2', GREEN, fmt='#,##0.00', fill=LIGHT)
put('B4', f'memo: latest close on Screener, {SCREENER_DATE} (not applied; CMP kept)'); put('D4', 803.00, BLUE, fmt='#,##0.00')
put('E4', '=D4/D3-1', fmt='0.00%'); put('F4', 'vs CMP', i=True)
put('B5', 'No. of shares (crore)', b=True, fill=LIGHT); put('C5', '', fill=LIGHT); put('D5', '=Valuations!C3', GREEN, fmt='#,##0.00', fill=LIGHT)
put('B6', 'Market cap (Rs. crore)', b=True, fill=LIGHT); put('C6', '', fill=LIGHT); put('D6', '=D3*D5', fmt='#,##0', fill=LIGHT)
put('B7', 'Valuation year = FY28E = Jan-Dec 2028 (December year end). It is the closest 12 months to the FY29E (Apr-2028 to Mar-2029; 9 of 12 months overlap) '
          'used for March-year companies, so it is the yellow column.', i=True)
put('B8', 'Multiples = plain average of the four Prospectus peers\' latest trailing multiples (Screener, 27-Nov-2026), no discount and no roll-forward, the same in every scenario. '
          'Middle row = average rounded; low / high = about 25% below / above. EV targets use net debt at the previous year end.', i=True)

r = 10
for col in 'ABCDEFGHIJ':
    m[f'{col}{r}'].fill = NAVY
put('A10', 'Bonfiglioli Transmissions - Valuation Matrix (Rs.; standalone = consolidated, no subsidiaries)', WHITE, b=True, fill=NAVY)
for col, y, ye in zip(MC, YRS, YEND):
    put(f'{col}11', y, b=True, align='right'); put(f'{col}12', ye, i=True, align='right')
put('C11', 'Unit', b=True); put('C12', 'year to', i=True)


def block(top, title, base_label, base_unit, base_f, fmt_base, impl_label, impl_f, mult_row, mult_col, tgt_f, word):
    put(f'B{top}', title, b=True)
    put(f'B{top+1}', base_label, b=True); put(f'C{top+1}', base_unit)
    for mc, pc, pp in zip(MC, PC, PPREV):
        put(f'{mc}{top+1}', base_f.format(pc=pc, pp=pp, mc=mc), GREEN if base_f.startswith("='P&L'!") and '/' not in base_f else BLACK, fmt=fmt_base)
    put(f'B{top+2}', '="At CMP of Rs."&TEXT($D$3,"0.00")&" / share"'); put(f'C{top+2}', impl_label)
    for mc, pc, pp in zip(MC, PC, PPREV):
        put(f'{mc}{top+2}', impl_f.format(pc=pc, pp=pp, mc=mc, r=top + 1), fmt='0.0')
    for k, (lab, mr) in enumerate([('L', mult_row + 1), ('M', mult_row), ('H', mult_row + 2)]):
        rr = top + 3 + k
        put(f'A{rr}', f'={mult_col}{mr}', fmt='0' if word != 'P/BV' else '0.0')
        put(f'B{rr}', f'="-Target price @"&TEXT(A{rr},"0")&"x {word}"' if word != 'P/BV' else f'="-Target price @"&TEXT(A{rr},"0.0")&"x {word}"')
        put(f'C{rr}', 'Rs./share')
        for mc, pc, pp in zip(MC, PC, PPREV):
            c = put(f'{mc}{rr}', tgt_f.format(pc=pc, pp=pp, mc=mc, r=top + 1, rr=rr), fmt='#,##0')
            if lab == 'M' and mc == VAL:
                c.fill = YELLOW; c.font = F(b=True)


PEER_TOP = 36            # peer table header row
AVG, MED, USED, LOW, HIGH = PEER_TOP + 5, PEER_TOP + 6, PEER_TOP + 7, PEER_TOP + 8, PEER_TOP + 9
block(13, 'P/E methodology', 'EPS (Rs./share)', 'Rs./share', "='P&L'!{pc}28", '0.00', 'implied P/E', '=$D$3/{mc}{r}', USED, 'F', '=$A{rr}*{mc}${r}', 'P/E')
block(20, 'EV/EBITDA methodology', 'EBITDA (Rs. crore)', 'Rs. crore', "='P&L'!{pc}14", '#,##0', 'implied EV/EBITDA',
      "=($D$6-'P&L'!{pc}79)/{mc}{r}", USED, 'G', "=($A{rr}*{mc}${r}+'P&L'!{pp}79)/$D$5", 'EV/EBITDA')
block(27, 'P/BV methodology', 'BVPS (Rs./share)', 'Rs./share', "='P&L'!{pc}46/'P&L'!{pc}27", '0.0', 'implied P/BV', '=$D$3/{mc}{r}', USED, 'H', '=$A{rr}*{mc}${r}', 'P/BV')
put('L21', 'EBITDA excludes other income (P&L row 14).', i=True)
put('L22', 'EV at CMP = market cap + net debt at that year end (net debt = borrowings + leases - cash and bank; negative here = net cash).', i=True)
put('L23', 'Target per share = (multiple x EBITDA - net debt at the previous year end) / shares. FY28E uses Dec-2027 net cash.', i=True)
put('L28', 'BVPS = total equity / 18.80 crore shares (P&L rows 46, 27).', i=True)
put('L14', 'EPS from continuing operations on today\'s 18.80 crore shares (P&L row 28). FY24A-FY25A actual; FY26E = 9 months actual + Q4 estimate.', i=True)

# peers
for col in 'ABCDEFGHIJ':
    m[f'{col}{PEER_TOP-1}'].fill = NAVY
put(f'A{PEER_TOP-1}', "Peer multiples: the Prospectus 'Basis for Offer Price' peers (p.110-112, p.119); latest trailing values from Screener, 27-Nov-2026 close", WHITE, b=True, fill=NAVY)
for col, h in zip('BCDEFGHI', ['Peer', 'Screener code, basis', 'Price (Rs.)', 'Date', 'P/E (x)', 'EV/EBITDA (x)', 'P/BV (x)', 'Pros P/E 28-Sep']):
    put(f'{col}{PEER_TOP}', h, b=True, fill=GREY).alignment = Alignment(horizontal='right' if col > 'C' else None, wrap_text=True, vertical='bottom')
m.row_dimensions[PEER_TOP].height = 24
put(f'L{PEER_TOP}', 'Source / note', b=True, fill=GREY)
for k, (nm, basis, px, pe, ev, pbv, ppe, note) in enumerate(PEERS):
    rr = PEER_TOP + 1 + k
    put(f'B{rr}', nm); put(f'C{rr}', basis); put(f'D{rr}', px, BLUE, fmt='#,##0.00'); put(f'E{rr}', SCREENER_DATE, BLUE, align='right')
    put(f'F{rr}', pe, BLUE, fmt='0.0'); put(f'G{rr}', ev, BLUE if not isinstance(ev, str) else BLACK, fmt='0.0'); put(f'H{rr}', pbv, BLUE if not isinstance(pbv, str) else BLACK, fmt='0.0')
    put(f'I{rr}', ppe, BLUE, fmt='0.00'); put(f'L{rr}', note)
lo, hi = PEER_TOP + 1, PEER_TOP + 4
put(f'B{AVG}', 'Average (plain, no discount) - USED', b=True)
put(f'B{MED}', 'Median (memo)')
put(f'B{USED}', 'Multiple used: M = average rounded (same in bear, base, bull, floor)', b=True)
put(f'B{LOW}', 'L = about 25% below M, rounded'); put(f'B{HIGH}', 'H = about 25% above M, rounded')
for col in 'FGHI':
    put(f'{col}{AVG}', f'=AVERAGE({col}{lo}:{col}{hi})', b=True, fmt='0.00' if col != 'H' else '0.00')
    put(f'{col}{MED}', f'=MEDIAN({col}{lo}:{col}{hi})', fmt='0.00')
for col in 'FG':
    put(f'{col}{USED}', f'=ROUND({col}{AVG},0)', b=True, fmt='0', fill=YELLOW)
    put(f'{col}{LOW}', f'=ROUND({col}{USED}*0.75,0)', fmt='0'); put(f'{col}{HIGH}', f'=ROUND({col}{USED}*1.25,0)', fmt='0')
put(f'H{USED}', f'=ROUND(H{AVG},0)', b=True, fmt='0.0', fill=YELLOW)
put(f'H{LOW}', f'=ROUND(H{USED}*0.75,0)', fmt='0.0'); put(f'H{HIGH}', f'=ROUND(H{USED}*1.25,0)', fmt='0.0')
put(f'L{AVG}', 'Prospectus average at 28-Sep-2026 prices was 51.61x (column I). Since then Schaeffler, Timken and Shanthi have de-rated; Elecon is flat.')
put(f'L{USED}', 'Rounded to a whole number. The investor finalises the multiple: change it here (it feeds Valuations and every scenario).')
mr = HIGH + 1
put(f'B{mr}', 'memo: P/E on Screener standalone pages (Elecon 33.9, Shanthi 60.8, Schaeffler 42.2, Timken 53.2)')
put(f'F{mr}', f'=AVERAGE({",".join(str(x) for x in STANDALONE_PE)})', fmt='0.00')
put(f'L{mr}', 'The Prospectus used consolidated EPS (p.111 note 4), so the consolidated pages are used. Standalone average would be 47.5x (rounds to 48x).')
put(f'B{mr+1}', 'memo: BONFIG on Screener 27-Nov-2026: price Rs.803.00, Stock P/E 57.6x (TTM), Mcap Rs.15,096 cr')

# scenario table (pasted by rs_run)
ST = mr + 3
for col in 'ABCDEFGHIJ':
    m[f'{col}{ST}'].fill = NAVY
put(f'A{ST}', 'Scenario targets on FY28E (year to Dec-2028) at the peer-average multiples (snapshot, run dd-mmm-yyyy; pasted values)', WHITE, b=True, fill=NAVY)
for col, h in zip('BCDEFGHI', ['Scenario', 'Selector', 'FY28E EPS (Rs.)', '="Target @"&$F$' + str(USED) + '&"x P/E"', 'Upside vs CMP',
                                '="Target @"&$G$' + str(USED) + '&"x EV/EBITDA"', '="Target @"&$H$' + str(USED) + '&"x P/BV"', 'Rating']):
    put(f'{col}{ST+1}', h, b=True, fill=GREY).alignment = Alignment(horizontal='right' if col > 'B' else None, wrap_text=True, vertical='bottom')
m.row_dimensions[ST + 1].height = 24
for k, (nm, sel) in enumerate([('Floor (memo)', 4), ('Bear', 1), ('Base', 2), ('Bull', 3)]):
    put(f'B{ST+2+k}', nm, b=(nm == 'Base')); put(f'C{ST+2+k}', sel, align='right')
FLOOR_R, BEAR_R, BASE_R, BULL_R = ST + 2, ST + 3, ST + 4, ST + 5
r = ST + 7
put(f'B{r}', "Chance of management's plan already in the price = (CMP - base) / (bull - base)", b=True)
put(f'E{r}', f'=($D$3-E{BASE_R})/(E{BULL_R}-E{BASE_R})', b=True, fmt='0%')
put(f'L{r}', 'Above 100% = the price already pays for more than management promises; below 0% = the price is under our base.')
put(f'B{r+1}', 'Rating on base (BUY above +15%, HOLD -5% to +15%, SELL below -5%)', b=True)
put(f'E{r+1}', f'=IF(F{BASE_R}>0.15,"BUY",IF(F{BASE_R}>=-0.05,"HOLD","SELL"))', b=True, align='right')
put(f'B{r+2}', 'Distance to the nearest rating line (points)')
put(f'E{r+2}', f'=MIN(ABS(F{BASE_R}-0.15),ABS(F{BASE_R}+0.05))*100', fmt='0.0')
put(f'B{r+3}', 'memo: base upside at the latest Screener close (Rs.803.00)')
put(f'E{r+3}', f'=E{BASE_R}/$D$4-1', fmt='0.0%')
put(f'B{r+4}', 'CHECK: live FY28E target at M x P/E minus pasted target for the live scenario (should be 0)', RED)
put(f'E{r+4}', f'={VAL}{13+4}-IF(Drivers!$C$3=4,E{FLOOR_R},INDEX(E{BEAR_R}:E{BULL_R},Drivers!$C$3))', RED, fmt='0.000')
CHK_R = r + 4
m.freeze_panes = 'D13'

# order: after Valuations (last)
# ------------------------------------------------------------------ Valuations sheet
v = wb['Valuations']
def setv(ref, val, color=None, fmt=None):
    c = v[ref]; c.value = val
    if color: c.font = F(color, b=c.font.b)
    if fmt: c.number_format = fmt
setv('A1', 'Valuation (Rs.). Fiscal year = calendar year. Valuation year = FY28E (year to Dec-2028): the closest 12 months to FY29E (Apr-2028 to Mar-2029; 9 of 12 months overlap) '
           'used for March-year companies in our other notes. Primary method = FY28E EPS x the plain peer-average P/E; full matrix on Valuation_Matrix. '
           '(Changed 29-Nov-2026 from 45x FY27E, which was the Prospectus peer average divided by a 1.15 roll-forward.)')
setv('D2', 'memo: latest Screener close Rs.803.00 on 27-Nov-2026 (Valuation_Matrix!D4); CMP kept at the 26-Nov close')
v['D2'].font = F(i=True)
setv('B16', 'Peer P/E: plain average of the latest trailing P/E of the Prospectus peers (Elecon, Shanthi, Schaeffler, Timken), Screener 27-Nov-2026')
setv('C16', f'=Valuation_Matrix!F{AVG}', GREEN, '0.00')
setv('J16', 'Valuation_Matrix peer table: Elecon 31.8x, Shanthi Gears 60.8x, Schaeffler India 43.6x, Timken India 51.2x (consolidated where Screener has it; Shanthi standalone). '
            'Prospectus average at 28-Sep-2026 was 51.61x (p.110-112). Median 47.4x (memo).')
setv('B17', 'Roll-forward / discount: none - plain peer average (the investor finalises the multiple on Valuation_Matrix)')
setv('C17', 'none', BLACK, 'General')
setv('B18', 'Target P/E on FY28E EPS (x) = peer average rounded - same in bear, base, bull and floor')
setv('C18', f'=Valuation_Matrix!F{USED}', GREEN, '0.0')
setv('J18', 'Plain peer average, rounded (Valuation_Matrix row ' + str(USED) + '). No premium or discount. For reference: the IPO was priced at 46.3x FY25 EPS; '
            'BTL ROCE 34% and net cash vs 6.8% of revenue paid to the parent as royalty and fees.')
setv('B19', 'FY28E EPS (Rs.) - valuation year, Dec-2028'); setv('C19', "='P&L'!G28")
setv('B20', 'FY29E EPS (Rs.) - memo, Dec-2029'); setv('C20', "='P&L'!H28")
setv('B21', 'Target price (Rs.) = target P/E x FY28E EPS')
setv('B28', 'FY28E EBITDA (Rs. crore)'); setv('C28', "='P&L'!G14")
setv('B29', 'EV / EBITDA multiple (x) = peer average rounded (Screener 27-Nov-2026)'); setv('C29', f'=Valuation_Matrix!G{USED}', GREEN, '0.0')
setv('J29', 'Peers: Elecon 16.5x, Shanthi 37.9x (computed from Screener figures), Schaeffler 25.9x, Timken 31.4x; average 27.9x. The IPO was priced at 29.7x FY25 EV/EBITDA (Pros p.51).')
setv('B31', 'Net cash at FY27E year end (Dec-2027; year before the valuation year)'); setv('C31', "='P&L'!F79")
setv('B38', 'FY28E PAT the CMP implies at the target P/E (Rs. crore)')
setv('B39', 'Model FY28E PAT, live scenario (Rs. crore)'); setv('C39', "='P&L'!G23")
setv('B41', 'FY28E EPS the CMP implies (Rs.)')
setv('B42', 'P/E at CMP on FY26E / FY27E / FY28E / FY29E EPS (x)')
setv('C42', "=C2/'P&L'!E28"); setv('D42', "=C2/'P&L'!F28"); setv('E42', '=C2/C19'); setv('F42', '=C2/C20')
v['F42'].number_format = v['E42'].number_format; v['F42'].font = F()
setv('B43', 'Implied FY25-FY28 PAT CAGR at the target P/E'); setv('C43', "=(C38/'P&L'!D23)^(1/3)-1")
setv('B45', 'Scenario results (values pasted from model runs by scripts/rs_run_2026-11-29.py; re-run after changing drivers). Valuation year FY28E (Dec-2028).')
for col, h in zip('CDEFGHIJK', ['FY28E revenue', 'FY28E EBITDA', 'FY28E PAT', 'FY28E EPS', '="Target ("&C18&"x)"', 'Upside', 'Rating', 'EV/EBITDA value', 'FY29E EPS']):
    setv(f'{col}46', h)
setv('C50', '=C21-IF(Drivers!C3=4,C58,INDEX(G47:G49,Drivers!C3))')
setv('B50', 'CHECK: live target minus pasted target for the live scenario (floor = selector 4)')
setv('B52', 'Floor (memo, pasted; selector 4 / Drivers_Floor): committed/visible only - 9M actual + Q4 flat, then 7% a year, ~17.5% EBITDA margin')
setv('B58', 'Floor target (Rs.) = target P/E x floor FY28E EPS')
setv('B69', 'Target at other multiples (live scenario FY28E EPS; and FY29E EPS for reference)')
setv('C70', 'Target on FY28E'); setv('E70', 'Target on FY29E')
setv('B71', f'=Valuation_Matrix!F{LOW}', GREEN); setv('B72', 40, BLUE); setv('B73', '=C18', GREEN)
setv('B74', 50, BLUE); setv('B75', 55, BLUE); setv('B76', f'=Valuation_Matrix!F{HIGH}', GREEN)
for rr in range(71, 77): v[f'B{rr}'].number_format = '0'

s = wb['Sources']
s['B14'] = s['B14'].value + ' Latest Screener close Rs.803.00 on 27-Nov-2026 (memo only; CMP kept at the 26-Nov close).'
s['B15'] = ("Prospectus Basis for Offer Price p.110-112 (P/E at 28-Sep-2026 prices, average 51.61x; consolidated EPS) and KPI tables p.116-121. "
            "Current multiples (P/E, EV/EBITDA, P/BV): Screener 27-Nov-2026, consolidated pages where they exist (Valuation_Matrix peer table). "
            "Shanthi Gears EV/EBITDA and P/BV computed from Screener figures. Anything else: to be checked on Bloomberg.")

wb.save(FN)
print('Valuation_Matrix built; peer rows', PEER_TOP + 1, '-', PEER_TOP + 4, 'avg row', AVG, 'used row', USED,
      'scenario rows floor/bear/base/bull', FLOOR_R, BEAR_R, BASE_R, BULL_R, 'check row', CHK_R)
