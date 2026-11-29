"""Restructure 29-Nov-2026 (MODEL_RESTRUCTURE_BRIEF sections C-E), edits the saved model in place.
- New sheet Valuation_Matrix (investor's JSW Energy layout): CMP / shares / mcap; FY24A-FY30E; P/E, EV/EBITDA and P/BV blocks
  with three target rows each (L = ~25% below, M = plain peer average, H = ~25% above); FY29E cell at M in yellow; all live
  off the current scenario. Below: mid-cycle memo, peer table (Screener, with date), pasted scenario table, chance in the
  price, rating, CHECK row.
- Valuations: primary method moved to FY29E EPS x peer-average P/E (linked to Valuation_Matrix); EV/EBITDA cross-check on
  FY29E EBITDA less FY28E net debt; mid-cycle memo on FY29E; peer table linked to Valuation_Matrix; CHECK row live vs pasted.
Scenario tables are pasted afterwards by rs_run.py.
Usage: python3 -I rs_valuation.py <model.xlsx> <peers.json> <vm_out.json>"""
import sys, json, openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

FN, PJ = sys.argv[1:3]
wb = openpyxl.load_workbook(FN)
P = json.load(open(PJ))
assert 'Valuation_Matrix' not in wb.sheetnames
BLUE, GREEN, BLACK, WHITE = '0000FF', '008000', '000000', 'FFFFFF'
F = lambda color=BLACK, b=False, i=False, sz=9: Font(name='Arial', size=sz, color=color, bold=b, italic=i)
NAVY = PatternFill('solid', fgColor='1F3864'); GREY = PatternFill('solid', fgColor='D9D9D9')
YEL = PatternFill('solid', fgColor='FFFF00'); LBLUE = PatternFill('solid', fgColor='DCE6F1')
YRS = ['FY24A', 'FY25A', 'FY26A', 'FY27E', 'FY28E', 'FY29E', 'FY30E']
MC = list('CDEFGHI')          # matrix year columns
MOD = list('IJKLMNO')         # model columns FY24A..FY30E
PRV = list('HIJKLMN')         # previous year end
PRICE0, MULT1, PE1, PCT1 = '#,##0', '0.0', '0.0"x"', '0.0%'
DATE = '27-Nov-2026'

ws = wb.create_sheet('Valuation_Matrix', index=wb.sheetnames.index('Valuations') + 1)
ws.sheet_view.showGridLines = False


def put(a, v, font=None, fmt=None, fill=None, al=None):
    c = ws[a]; c.value = v; c.font = font or F()
    if fmt: c.number_format = fmt
    if fill: c.fill = fill
    if al: c.alignment = Alignment(horizontal=al)
    return c


put('A1', 'Pasupati Acrylon (BSE 500456 | NSE PASUPTAC) - Valuation matrix. Rs.; FY = April-March. Valued on FY29E at plain peer-average '
          'multiples (no discount); the investor finalises the multiple.', F(b=True, sz=10))
put('A2', '="Scenario shown: "&Drivers!D3&" (live; selector Drivers!C3 = "&Drivers!C3&": 1 bear, 2 base, 3 bull, 4 floor memo)"', F('C00000', b=True))
put('A4', 'CMP (Rs., close ' + DATE + ')', F(b=True), fill=LBLUE); put('B4', None, fill=LBLUE)
put('C4', '=Valuations!C3', F(GREEN, b=True), '#,##0.00', LBLUE)
put('E4', 'memo: latest Screener close Rs.68.0 (27-Nov-2026 close; page read 29-Nov-2026, a Sunday). CMP kept at Rs.67.95 (input on Valuations!C3).',
    F(i=True))
put('A5', 'No. of shares (crore)', F(b=True), fill=LBLUE); put('B5', None, fill=LBLUE)
put('C5', '=Valuations!C4', F(GREEN, b=True), '0.000', LBLUE)
put('A6', 'Market cap (Rs. crore)', F(b=True), fill=LBLUE); put('B6', None, fill=LBLUE)
put('C6', '=C4*C5', F(b=True), '#,##0', LBLUE)

# header bar
put('A8', 'Pasupati Acrylon - Valuation Matrix', F(WHITE, b=True), fill=NAVY); put('B8', None, F(WHITE, b=True), fill=NAVY)
for c, y in zip(MC, YRS): put(f'{c}8', y, F(WHITE, b=True), fill=NAVY, al='right')
put('J8', None, fill=NAVY); put('K8', 'Multiple (x)', F(WHITE, b=True), fill=NAVY, al='center'); put('L8', 'Multiple basis', F(WHITE, b=True), fill=NAVY)

PEER_TOP = 33  # peer table rows (see below)
AVG, MED, USED = 38, 39, 40


def block(r0, title, base_lab, base_unit, base_f, base_fmt, imp_lab, imp_f, mult_cells, tgt_f, mfmt, lab_fmt, kind):
    put(f'A{r0}', title, F(b=True))
    put(f'A{r0 + 1}', base_lab, F(b=True)); put(f'B{r0 + 1}', base_unit)
    for c, m in zip(MC, MOD): put(f'{c}{r0 + 1}', base_f(m), F(GREEN), base_fmt)
    put(f'A{r0 + 2}', '="At CMP of Rs."&TEXT($C$4,"0.00")&" / share"'); put(f'B{r0 + 2}', imp_lab)
    for c, m in zip(MC, MOD): put(f'{c}{r0 + 2}', imp_f(c, m), F(), MULT1)
    for k, (mf, note) in enumerate(mult_cells):
        rr = r0 + 3 + k
        put(f'K{rr}', mf, F(GREEN if k == 1 else BLACK, b=(k == 1)), lab_fmt, al='center')
        put(f'L{rr}', note, F(i=True))
        put(f'A{rr}', f'="-Target price @"&TEXT(K{rr},"{lab_fmt}")&"x {kind}"'); put(f'B{rr}', 'Rs./share')
        for c, m, p in zip(MC, MOD, PRV):
            cell = put(f'{c}{rr}', tgt_f(c, m, p, rr), F(), PRICE0)
            if k == 1 and c == 'H': cell.fill = YEL; cell.font = F(b=True)


block(9, 'P/E methodology', 'EPS (Rs./share)', 'Rs./share', lambda m: f"='P&L'!{m}31", '#,##0.0', 'implied P/E',
      lambda c, m: f'=IF({c}10>0,$C$4/{c}10,"n.m.")',
      [('=ROUND(K13*0.75,0)', 'L: ~25% below M, whole number'), (f'=F{USED}', 'M: plain average trailing P/E of the peers below, rounded'),
       ('=ROUND(K13*1.25,0)', 'H: ~25% above M, whole number')],
      lambda c, m, p, rr: f'={c}$10*$K{rr}', None, '0', 'P/E')
block(16, 'EV/EBITDA methodology', 'EBITDA (Rs. crore)', 'Rs. crore', lambda m: f"='P&L'!{m}16", '#,##0', 'implied EV/EBITDA',
      lambda c, m: f'=($C$6+BS!{m}20)/{c}17',
      [('=ROUND(K20*0.75*2,0)/2', 'L: ~25% below M, nearest 0.5x'), (f'=G{USED}', 'M: plain peer-average EV/EBITDA (derived from Screener data), nearest 0.5x'),
       ('=ROUND(K20*1.25*2,0)/2', 'H: ~25% above M, nearest 0.5x')],
      lambda c, m, p, rr: f'=($K{rr}*{c}$17-BS!{p}20)/$C$5', None, '0.0', 'EV/EBITDA')
block(23, 'P/BV methodology', 'BVPS (Rs./share)', 'Rs./share', lambda m: f'=Ratios!{m}14', '#,##0', 'implied P/BV',
      lambda c, m: f'=$C$4/{c}24',
      [('=ROUND(K27*0.75,1)', 'L: ~25% below M, nearest 0.1x'), (f'=H{USED}', 'M: plain peer-average P/BV, nearest 0.1x'),
       ('=ROUND(K27*1.25,1)', 'H: ~25% above M, nearest 0.1x')],
      lambda c, m, p, rr: f'={c}$24*$K{rr}', None, '0.0', 'P/BV')
put('L18', 'EV = market cap at CMP + net debt at that year end (negative = net cash)', F(i=True))
put('L17', 'Target = (multiple x EBITDA - net debt at the previous year end) / shares', F(i=True))
thin = Side(style='thin', color='1F3864')
for c in ['A', 'B'] + MC + ['J', 'K', 'L']: ws[f'{c}28'].border = Border(bottom=thin)

put('A30', '="memo: mid-cycle value (FY29E at 10-yr avg EBITDA margin "&TEXT(Segments!K80,"0.0%")&", "&TEXT(K13,"0")&"x P/E)"', F(i=True))
put('B30', 'Rs./share', F(i=True))
put('L30', 'FY29E PAT at the FY17-FY26 average EBITDA margin on live FY29E revenue (same D&A, interest, other income, tax) x M / shares.', F(i=True))
put('H30', "=('P&L'!N5*Segments!K80-'P&L'!N18+'P&L'!N20-'P&L'!N21)*(1-Drivers!E112)/$C$5*$K$13", F(i=True, b=True), PRICE0)
put('A31', '="memo: at the live FY29E EBITDA margin ("&TEXT(\'P&L\'!N17,"0.0%")&") = P/E target"', F(i=True))
put('B31', 'Rs./share', F(i=True))
put('H31', '=H13', F(i=True), PRICE0)

# ---- peer table ----
put(f'A{PEER_TOP}', 'Peers: latest trailing multiples from Screener (https://www.screener.in/company/<code>/, standalone page; prices = '
                    '27-Nov-2026 close, pages read 29-Nov-2026). To be checked on Bloomberg.', F(b=True))
hdr = ['Peer', 'Segment', 'In average?', 'Price (Rs.)', 'Mcap (Rs. crore)', 'Trailing P/E (x)', 'EV/EBITDA (x)', 'P/BV (x)', 'Price date', '',
       'Screener code', 'Why in / out; notes']
for j, h in enumerate(hdr):
    c = ws.cell(PEER_TOP + 1, j + 1, h); c.font = F(b=True); c.fill = GREY
    c.alignment = Alignment(horizontal='center' if 2 <= j <= 8 else None, wrap_text=True)
ws.row_dimensions[PEER_TOP + 1].height = 24
IN = [('VARDHACRLC', 'Acrylic fibre', 'Closest pure peer (acrylic fibre, ~21,000 TPA); used in the model\'s multiple since v2. Net cash: '
                                      'EV nets Rs.%d cr investments (liquid funds).'),
      ('GULPOLY', 'Grain ethanol + chemicals', 'Grain-ethanol peer for the distillery (32% of FY26 revenue); used in the model\'s multiple since v2.'),
      ('COSMOFIRST', 'Films (BOPP/CPP/BOPET)', 'Film peer for CPP; the only film company the model used in its multiple (v2). EV/EBITDA does NOT '
                                               'net the Rs.%d cr standalone investments (mostly subsidiaries); %.1fx if netted.')]
OUT = [('INDIANACRY', 'Acrylic fibre + yarn', 'Out: loss-making, negative book value (n.m.). In the model only as an industry reference.'),
       ('JINDALPOLY', 'Films', 'Out: TTM operating loss; the 58.4x P/E rests on other income. Model always treated it as n.m.'),
       ('POLYPLEX', 'Films (PET)', 'Out: listed in the model\'s peer table for reference only, never in the multiple; standalone trough earnings (50.6x).'),
       ('UFLEX', 'Films + packaging', 'Out: listed for reference only, never in the multiple; a packaging conglomerate, not a film-only maker.'),
       ('GLOBUSSPR', 'Grain ethanol + consumer alcohol', 'Out: listed for reference only; consumer alcohol brands lift the multiple.'),
       ('PASUPTAC', 'Self (memo)', 'Pasupati Acrylon itself at Rs.68.0 on Screener (TTM P/E on Dec-25 to Sep-26 earnings).')]


def peer_row(rr, code, seg, inflag, note):
    d = P[code]
    put(f'A{rr}', d['name']); put(f'B{rr}', seg); put(f'C{rr}', inflag, al='center')
    put(f'D{rr}', d['price'], F(BLUE), '#,##0.0'); put(f'E{rr}', d['mcap'], F(BLUE), '#,##0')
    put(f'F{rr}', d['pe'] if d['pe'] else 'n.m.', F(BLUE), '0.0', al='right')
    ev = d['ev_ebitda'] if code != 'COSMOFIRST' else d['ev_ebitda_gross']
    put(f'G{rr}', round(ev, 2) if ev else 'n.m.', F(BLUE), '0.0', al='right')
    put(f'H{rr}', round(d['pbv'], 2) if d['pbv'] else 'n.m.', F(BLUE), '0.00', al='right')
    put(f'I{rr}', DATE, al='center'); put(f'K{rr}', code)
    if code == 'VARDHACRLC': note = note % d['investments']
    if code == 'COSMOFIRST': note = note % (d['investments'], d['ev_ebitda'])
    put(f'L{rr}', note)


r = PEER_TOP + 2
for code, seg, note in IN:
    peer_row(r, code, seg, 'Yes', note); r += 1
assert r == AVG
put(f'A{AVG}', 'Plain average of the peers in the average (no discount)', F(b=True))
put(f'A{MED}', 'memo: median of the same peers', F(i=True))
put(f'A{USED}', 'Multiple used as M in the matrix (rounded as stated in column L of the matrix)', F(b=True))
for col, fm in [('F', '0.00'), ('G', '0.00'), ('H', '0.00')]:
    put(f'{col}{AVG}', f'=AVERAGE({col}{PEER_TOP + 2}:{col}{AVG - 1})', F(b=True), fm)
    put(f'{col}{MED}', f'=MEDIAN({col}{PEER_TOP + 2}:{col}{AVG - 1})', F(i=True), fm)
put(f'F{USED}', f'=ROUND(F{AVG},0)', F(b=True), '0.0', YEL); put(f'G{USED}', f'=ROUND(G{AVG}*2,0)/2', F(b=True), '0.0', YEL)
put(f'H{USED}', f'=ROUND(H{AVG},1)', F(b=True), '0.0', YEL)
put(f'L{AVG}', 'P/E: trailing (TTM Dec-2025 to Sep-2026). EV/EBITDA derived: (mcap + borrowings - cash - liquid investments, Sep-2026) / '
               'TTM operating profit (excl. other income, same basis as PAL EBITDA). P/BV = price / book value per share.', F(i=True))
put(f'A{USED + 2}', 'Not in the average (memo)', F(b=True))
r = USED + 3
for code, seg, note in OUT:
    peer_row(r, code, seg, 'No', note); r += 1
OUT_END = r - 1
put(f'A{r}', 'memo: average P/E of every positive-P/E name above except Jindal Poly (n.m.) and PAL itself', F(i=True))
put(f'F{r}', f'=AVERAGE(F{PEER_TOP + 2}:F{AVG - 1},F{USED + 5}:F{USED + 7})', F(i=True), '0.0')
put(f'L{r}', 'Shown only to make the choice visible: adding Polyplex, Uflex and Globus would lift the average, on businesses unlike PAL.', F(i=True))
MEMO_ALL = r

# ---- pasted scenario table ----
S0 = MEMO_ALL + 2
put(f'A{S0}', 'Scenario table (values pasted by the runner after switching Drivers!C3; snapshot run 29-Nov-2026). Same multiple in every scenario.', F(b=True))
for j, h in enumerate(['Floor (memo)', 'Bear', 'Base', 'Bull']):
    put(f'{"CDEF"[j]}{S0 + 1}', h, F(b=True), fill=GREY, al='center')
put(f'A{S0 + 1}', None, fill=GREY); put(f'B{S0 + 1}', None, fill=GREY)
labs = [('FY29E EPS', 'Rs./share', '0.00'), ('="Target at the peer-average P/E ("&TEXT(K13,"0")&"x FY29E EPS)"', 'Rs./share', PRICE0),
        ('Upside vs CMP', '%', PCT1),
        ('="memo: target at peer-average EV/EBITDA ("&TEXT(K20,"0.0")&"x FY29E EBITDA, FY28E net debt)"', 'Rs./share', PRICE0),
        ('="memo: target at peer-average P/BV ("&TEXT(K27,"0.0")&"x FY29E BVPS)"', 'Rs./share', PRICE0)]
for i, (l, u, fm) in enumerate(labs):
    put(f'A{S0 + 2 + i}', l, F(b=(i in (1, 2)))); put(f'B{S0 + 2 + i}', u)
    for c in 'CDEF': ws[f'{c}{S0 + 2 + i}'].number_format = fm
T, U = S0 + 3, S0 + 4
put(f'A{S0 + 8}', "Chance of management's plan (bull) already in the price = (CMP - base target) / (bull target - base target)", F(b=True))
put(f'C{S0 + 8}', f'=($C$4-E{T})/(F{T}-E{T})', F(b=True), PCT1)
put(f'G{S0 + 8}', 'Negative = the price sits below our base target (none of the bull case is paid for); above 100% = more than the bull case.', F(i=True))
put(f'A{S0 + 9}', 'Rating on the base target (BUY > +15%, HOLD -5% to +15%, SELL < -5%)', F(b=True))
put(f'C{S0 + 9}', f'=IF(E{U}>0.15,"BUY",IF(E{U}>=-0.05,"HOLD","SELL"))', F(b=True), al='center')
put(f'A{S0 + 10}', 'Distance to the nearest rating line (points)')
put(f'C{S0 + 10}', f'=MIN(ABS(E{U}-0.15),ABS(E{U}+0.05))*100', F(), '0.0')
put(f'A{S0 + 11}', 'CHECK: live FY29E target at M (H13) vs pasted target for the live scenario (should be 0)')
put(f'C{S0 + 11}', f'=ROUND(H13-CHOOSE(Drivers!C3,D{T},E{T},F{T},C{T}),2)', F(), '0.00')

ws.column_dimensions['A'].width = 62; ws.column_dimensions['B'].width = 17
for c in MC: ws.column_dimensions[c].width = 10
ws.column_dimensions['J'].width = 2; ws.column_dimensions['K'].width = 13; ws.column_dimensions['L'].width = 70
ws.freeze_panes = 'C9'

# ---- Valuations sheet ----
va = wb['Valuations']
va['A1'] = ('What the price is paying for (P/E on FY29E EPS at the plain peer-average P/E, no discount; same multiple in every scenario). '
            'Full matrix (P/E, EV/EBITDA, P/BV, FY24A-FY30E): Valuation_Matrix.')
va['E3'] = 'memo: latest Screener close Rs.68.0 (27-Nov-2026 close, read 29-Nov-2026); CMP kept.'; va['E3'].font = F(i=True)
va['A6'] = 'P/E multiple (x) - plain peer average, same for bear, base, bull'
va['C6'] = '=Valuation_Matrix!K13'; va['C6'].font = F(GREEN); va['C6'].fill = PatternFill(fill_type=None)
va['E6'] = ('Plain average trailing P/E of Vardhman Acrylics (fibre), Gulshan Polyols (grain ethanol) and Cosmo First (films) - the three peers the '
            'model used before - from Screener, 27-Nov-2026 close, rounded to a whole number; no discount. Peer table and median: Valuation_Matrix.')
va['A7'] = 'FY29E EPS, live scenario (Rs.)'; va['C7'] = "='P&L'!N31"
va['A14'] = 'Net debt FY28E (year before the valuation year; negative = net cash)'; va['C14'] = '=BS!M20'
va['A15'] = 'FY29E EBITDA (live)'; va['C15'] = "='P&L'!N16"
va['A16'] = 'EV today = market cap + FY28E net debt'
va['A17'] = 'EV / FY29E EBITDA at CMP (x)'
va['A18'] = 'EV/EBITDA multiple for cross-check (x) - plain peer average'
va['C18'] = '=Valuation_Matrix!K20'; va['C18'].font = F(GREEN)
va['E18'] = 'Plain average EV/EBITDA of the same three peers (derived from Screener data; to be checked on Bloomberg), nearest 0.5x.'
va['A19'] = 'EV/EBITDA cross-check target (Rs.) = (multiple x FY29E EBITDA - FY28E net debt) / shares'
va['A21'] = 'Reverse check: FY29E PAT the price implies at the same P/E (Rs. crore)'
va['A22'] = 'FY29E PAT, live scenario'; va['C22'] = "='P&L'!N27"
va['A26'] = 'Scenario table (values pasted by the runner after switching Drivers!C3; FY29E unless stated; run 29-Nov-2026)'
for rr, lab in zip(range(28, 40), ['FY29E revenue', 'FY29E EBITDA', 'FY29E EBITDA margin', 'FY29E PAT', 'FY29E EPS (Rs.)',
                                   'Target at the peer-average P/E (Rs.)', 'Upside vs CMP', 'FY28E revenue', 'FY28E PAT', 'FY30E revenue',
                                   'FY30E PAT', 'Max balance-sheet check (should be 0)']):
    va[f'A{rr}'] = lab
va['A42'] = 'CHECK: live target (C8) vs pasted target for the live scenario (should be 0)'
va['C42'] = '=ROUND(C8-CHOOSE(Drivers!C3,D33,E33,F33,C33),2)'; va['C42'].font = F(); va['C42'].number_format = '0.00'
va['A42'].font = F()
va['A43'] = 'Target price at other P/E multiples (FY29E EPS from the pasted table)'
for i, m in enumerate(range(6, 13)): va[f'B{45 + i}'] = m
va['A56'] = 'H1FY27 EBITDA margin'
va['A57'] = 'FY29E EBITDA margin, live scenario'; va['C57'] = "='P&L'!N17"
va['A58'] = 'FY29E PAT at 10-year average margin on live FY29E revenue (rough: same D&A, interest, OI, tax)'
va['C58'] = "=('P&L'!N5*C55-'P&L'!N18+'P&L'!N20-'P&L'!N21)*(1-Drivers!E112)"
va['A59'] = 'Mid-cycle value per share at the peer-average P/E (Rs.)'
va['A62'] = ('Peer multiples (Screener, 27-Nov-2026 close, read 29-Nov-2026; mcap and P/E linked to Valuation_Matrix; to be checked on Bloomberg). '
             'In the average: Vardhman Acrylics, Gulshan Polyols, Cosmo First.')
VROW = {'Vardhman Acrylics': PEER_TOP + 2, 'Gulshan Polyols': PEER_TOP + 3, 'Cosmo First': PEER_TOP + 4, 'Indian Acrylics': USED + 3,
        'Jindal Poly Films': USED + 4, 'Polyplex Corp': USED + 5, 'Uflex': USED + 6, 'Globus Spirits': USED + 7}
for rr in range(64, 72):
    nm = va[f'A{rr}'].value
    mr = VROW[nm]
    assert P[ws[f'K{mr}'].value]['name'].split()[0] == nm.split()[0], (nm, ws[f'K{mr}'].value)
    va[f'C{rr}'] = f'=Valuation_Matrix!E{mr}'; va[f'C{rr}'].font = F(GREEN)
    va[f'D{rr}'] = f'=Valuation_Matrix!F{mr}'; va[f'D{rr}'].font = F(GREEN)
    if nm in ('Vardhman Acrylics', 'Gulshan Polyols', 'Cosmo First'):
        va[f'F{rr}'] = ('IN the peer average. ' + (va[f'F{rr}'].value or '')).strip()
    elif nm == 'Jindal Poly Films':
        va[f'F{rr}'] = 'not in the average: TTM operating loss (P/E 58.4x rests on other income)'
    else:
        va[f'F{rr}'] = ('not in the average. ' + (va[f'F{rr}'].value or '')).strip()
wb.save(FN)
print('Valuation_Matrix built; peer avg rows', AVG, MED, USED, 'scenario table header', S0, 'T', T, 'U', U)
json.dump(dict(S0=S0, T=T, U=U, AVG=AVG, USED=USED), open(sys.argv[3], 'w'))
