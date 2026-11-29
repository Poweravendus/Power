"""Restructure 29-Nov-2026 (MODEL_RESTRUCTURE_BRIEF sections A-B), edits the SAVED model in place (no rebuild: a rebuild with
pal_build_model.py would undo the 28-Nov final-check fixes, e.g. Quarterly check rows 44-52).
- Adds Drivers_Bear, Drivers_Base, Drivers_Bull, Drivers_Floor right after the engine sheet 'Drivers'.
  Columns: Driver | Unit | FY22A-FY26A | H1FY27A | FY27E-FY30E | 10-yr average FY17-FY26A (memo) | Basis / source.
  Scenario drivers = blue inputs on each tab (values copied from the engine's bear/base/bull/floor sub-rows).
  Common drivers = blue on Drivers_Base, green links on the other three tabs.
  History = green links to P&L / BS / CF / Ratios / Segments / Quarterly (blue input only where no sheet holds it).
  Derived rows (volume, realisation, EBITDA per unit, segment revenue/EBITDA, cost split, depreciation) are black
  calculations on the tab itself, so each tab reads correctly whatever the selector says.
- Engine 'Drivers' (not renamed): bear/base/bull/floor sub-rows become green links to the tabs, grouped and hidden
  (outline level 1); common inputs become green links to Drivers_Base; live CHOOSE rows untouched; note in A2.
Usage: python3 -I rs_build_tabs.py <model.xlsx> <tabmap_out.json>"""
import sys, openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

FN = sys.argv[1]
wb = openpyxl.load_workbook(FN)
dv = wb['Drivers']
assert 'Drivers_Base' not in wb.sheetnames, 'tabs already built'

BLUE, GREEN, BLACK = '0000FF', '008000', '000000'
F = lambda color=BLACK, b=False, i=False: Font(name='Arial', size=9, color=color, bold=b, italic=i)
HDR_FILL = PatternFill('solid', fgColor='D9D9D9')
HIST = ['G', 'H', 'I', 'J', 'K']               # model columns FY22A..FY26A
PREV = ['F', 'G', 'H', 'I', 'J']
TH = ['C', 'D', 'E', 'F', 'G']                 # tab history columns
FC = ['I', 'J', 'K', 'L']                      # tab forecast columns FY27E..FY30E
ENG = ['C', 'D', 'E', 'F']                     # engine columns FY27E..FY30E
SCEN = {'bear': 1, 'base': 2, 'bull': 3, 'floor': 4}

PCT, MT, RS, CR, X3, DAYS = '0.0%', '#,##0', '#,##0.0', '#,##0.0', '0.000', '0'


def isn(ref):
    return f'IF(ISNUMBER({ref}),{ref},"")'


# Row spec: key, label, unit, kind, fmt, extra
# kind: section | scen (eng live row) | common (eng row) | calc | memo
R = []
def sec(t): R.append(dict(kind='section', label=t))
def blank(): R.append(dict(kind='blank'))
def row(key, label, unit, kind, fmt, eng=None, hist=None, h1=None, avg=None, calc=None, note=None, hist_vals=None):
    R.append(dict(key=key, label=label, unit=unit, kind=kind, fmt=fmt, eng=eng, hist=hist, h1=h1, avg=avg, calc=calc, note=note,
                  hist_vals=hist_vals))


def H(t):  # history template on model column y (prev p)
    return lambda y, p: '=' + t.format(y=y, p=p)


def HN(ref):  # history link that may be blank
    return lambda y, p: '=' + isn(ref.format(y=y, p=p))


sec('A. Acrylic fibre: volume x (ACN pass-through + spread)')
row('fcap', 'Fibre capacity', 'MT', 'common', MT, eng=9, hist=HN('Segments!{y}32'))
row('futil', 'Fibre utilisation (sales / capacity)', '%', 'scen', PCT, eng=10, hist=HN('Segments!{y}35'), avg='=AVERAGE(Segments!B35:K35)')
row('fvol', 'Fibre sales volume', 'MT', 'calc', MT, hist=HN('Segments!{y}34'), avg='=AVERAGE(Segments!B34:K34)',
    calc='={c}{fcap}*{c}{futil}', note='Capacity x utilisation.')
row('acn', 'ACN price (feedstock, imported, USD-linked)', 'Rs./kg', 'scen', RS, eng=16, hist=HN('Segments!{y}40'),
    avg='=AVERAGE(Segments!B40:K40)')
row('afac', 'kg ACN per kg fibre', 'kg/kg', 'common', X3, eng=21,
    note='[E] 0.889, calibrated on CARE ACN prices FY21-FY22 (Rs.97.47, 171.57/kg; CARE Aug-2022 p.2). History: not observable (it is the calibration).')
row('acnkg', 'ACN cost per kg of fibre', 'Rs./kg', 'calc', RS, hist=HN('Segments!{y}39'), avg='=AVERAGE(Segments!B39:K39)',
    calc='={c}{acn}*{c}{afac}', note='History: ACN consumed / fibre produced (Segments row 39).')
row('fspr', 'Fibre spread over ACN (realisation - ACN per kg)', 'Rs./kg', 'scen', RS, eng=23, hist=HN('Segments!{y}41'),
    avg='=Segments!K81')
row('freal', 'Fibre realisation (ACN cost + spread)', 'Rs./kg', 'calc', RS, hist=HN('Segments!{y}37'), avg='=AVERAGE(Segments!B37:K37)',
    calc='={c}{acnkg}+{c}{fspr}', note='History: fibre segment revenue / MT sold; ties to CARE (Segments row 37).')
row('fconv', 'Fibre conversion cost (VAM, DMF, power, staff, freight, other)', 'Rs./kg', 'common', RS, eng=29, hist=HN('Segments!{y}44'),
    avg='=AVERAGE(Segments!B44:K44)')
row('febkg', 'Fibre EBITDA per kg', 'Rs./kg', 'calc', RS, hist=HN('Segments!{y}43'), avg='=AVERAGE(Segments!B43:K43)',
    calc='={c}{fspr}-{c}{fconv}', note='Spread - conversion cost. 10-yr average = years with segment EBITDA (FY17, FY21-FY26).')
row('frev', 'Fibre revenue', 'Rs. crore', 'calc', CR, hist=HN('Segments!{y}3'), h1='=Quarterly!O21', avg='=AVERAGE(Segments!B3:K3)',
    calc='={c}{fvol}*{c}{freal}/1E4')
row('feb', 'Fibre EBITDA', 'Rs. crore', 'calc', CR, hist=HN('Segments!{y}21'), avg='=AVERAGE(Segments!B21:K21)',
    calc='={c}{fvol}*{c}{febkg}/1E4', note='History: segment result + segment depreciation - other income allocated on revenue (our derivation).')
row('febm', 'Fibre EBITDA margin', '%', 'calc', PCT, hist=H('IF(ISNUMBER(Segments!{y}21),Segments!{y}21/Segments!{y}3,"")'),
    avg='=AVERAGE(Segments!B21/Segments!B3,Segments!F21/Segments!F3,Segments!G21/Segments!G3,Segments!H21/Segments!H3,'
        'Segments!I21/Segments!I3,Segments!J21/Segments!J3,Segments!K21/Segments!K3)',
    calc='=IF({c}{frev}<>0,{c}{feb}/{c}{frev},"")')
row('fpbm', 'memo: fibre PBIT margin (reported segment result / revenue)', '%', 'memo', PCT, hist=HN('Segments!{y}15'), h1='=Quarterly!O29',
    avg='=Segments!K79', note='Reported basis (includes allocated other income). H1FY27 18.3% vs 8.9% 10-yr average: today is well above mid-cycle.')
row('add', 'memo: anti-dumping duty on acrylic fibre imports (1 = in force)', 'flag', 'common', '0', eng=34)
blank()
sec('B. CPP film: volume x (polymer pass-through + spread)')
row('ccap', 'CPP capacity', 'MT', 'common', MT, eng=37, hist=HN('Segments!{y}48'))
row('cutil', 'CPP utilisation (sales / capacity)', '%', 'scen', PCT, eng=38, hist=HN('Segments!{y}51'), avg='=AVERAGE(Segments!E51:K51)')
row('cvol', 'CPP sales volume', 'MT', 'calc', MT, hist=HN('Segments!{y}50'), avg='=AVERAGE(Segments!E50:K50)',
    calc='={c}{ccap}*{c}{cutil}', note='10-yr averages for CPP use the years disclosed (volumes from FY20).')
row('cpoly', 'Polymer (PP homo-polymer) cost per kg of film', 'Rs./kg', 'common', RS, eng=44, hist=HN('Segments!{y}53'),
    avg='=AVERAGE(Segments!F53:K53)')
row('cspr', 'CPP spread over polymer', 'Rs./kg', 'scen', RS, eng=45, hist=HN('Segments!{y}54'), avg='=AVERAGE(Segments!F54:K54)')
row('creal', 'CPP realisation (polymer + spread)', 'Rs./kg', 'calc', RS, hist=HN('Segments!{y}52'), avg='=AVERAGE(Segments!E52:K52)',
    calc='={c}{cpoly}+{c}{cspr}')
row('cconv', 'CPP conversion cost', 'Rs./kg', 'common', RS, eng=50, hist=H('IF(ISNUMBER(Segments!{y}56),Segments!{y}54-Segments!{y}56,"")'),
    avg='=AVERAGE(Segments!F54:K54)-AVERAGE(Segments!F56:K56)')
row('cebkg', 'CPP EBITDA per kg', 'Rs./kg', 'calc', RS, hist=HN('Segments!{y}56'), avg='=AVERAGE(Segments!F56:K56)',
    calc='={c}{cspr}-{c}{cconv}')
row('crev', 'CPP revenue', 'Rs. crore', 'calc', CR, hist=HN('Segments!{y}4'), h1='=Quarterly!O22', avg='=AVERAGE(Segments!D4:K4)',
    calc='={c}{cvol}*{c}{creal}/1E4')
row('ceb', 'CPP EBITDA', 'Rs. crore', 'calc', CR, hist=HN('Segments!{y}22'), avg='=AVERAGE(Segments!F22:K22)',
    calc='={c}{cvol}*{c}{cebkg}/1E4')
row('cebm', 'CPP EBITDA margin', '%', 'calc', PCT, hist=H('IF(ISNUMBER(Segments!{y}22),Segments!{y}22/Segments!{y}4,"")'),
    avg='=AVERAGE(Segments!F22/Segments!F4,Segments!G22/Segments!G4,Segments!H22/Segments!H4,Segments!I22/Segments!I4,'
        'Segments!J22/Segments!J4,Segments!K22/Segments!K4)',
    calc='=IF({c}{crev}<>0,{c}{ceb}/{c}{crev},"")')
row('cpbm', 'memo: CPP PBIT margin (reported)', '%', 'memo', PCT, hist=HN('Segments!{y}16'), h1='=Quarterly!O30', avg='=AVERAGE(Segments!C16:K16)')
blank()
sec('C. Ethanol (grain distillery): KLPD x days x utilisation x (grain + spread); OMC-set prices')
row('eklpd', 'Ethanol capacity', 'KLPD', 'scen', '0', eng=57, hist=lambda y, p: '=IF(ISNUMBER(Segments!{0}59),IF(Segments!{0}59>10000,Segments!{0}59/330,""),"")'.format(y),
    note=None)
row('edays', 'Operating days a year', 'days', 'common', '0', eng=62, hist=lambda y, p: '=IF(ISNUMBER(Segments!{0}60),IF(Segments!{0}60>10000,Segments!{0}60/150,""),"")'.format(y),
    note='[E] industry norm 330. History FY26: KL produced / 150 KLPD = days at full rate (279).')
row('eutil', 'Ethanol utilisation (on capacity x 330 days)', '%', 'scen', PCT, eng=63, hist=HN('Segments!{y}62'))
row('evol', 'Ethanol sales volume', 'KL (000 litres)', 'calc', MT, hist=HN('Segments!{y}61'), calc='={c}{eklpd}*{c}{edays}*{c}{eutil}',
    note='KLPD x days x utilisation. FY25 = 440 KL (plant started 25-Mar-2025). H1FY27 volume not disclosed (~17,000 KL implied by revenue).')
row('ereal', 'Ethanol realisation per litre incl. DDGS', 'Rs./litre', 'scen', RS, eng=69, hist=HN('Segments!{y}63'))
row('egrain', 'Grain cost per litre', 'Rs./litre', 'scen', RS, eng=74, hist=HN('Segments!{y}64'))
row('econv', 'Ethanol conversion cost (power, chemicals, staff)', 'Rs./litre', 'common', RS, eng=79,
    hist=H('IF(ISNUMBER(Segments!{y}66),Segments!{y}63-Segments!{y}64-Segments!{y}66,"")'))
row('eebl', 'Ethanol EBITDA per litre', 'Rs./litre', 'calc', RS, hist=HN('Segments!{y}66'), calc='={c}{ereal}-{c}{egrain}-{c}{econv}')
row('erev', 'Ethanol revenue', 'Rs. crore', 'calc', CR, hist=HN('Segments!{y}5'), h1='=Quarterly!O23', calc='={c}{evol}*{c}{ereal}/1E4')
row('eeb', 'Ethanol EBITDA', 'Rs. crore', 'calc', CR, hist=HN('Segments!{y}23'), calc='={c}{evol}*{c}{eebl}/1E4')
row('eebm', 'Ethanol EBITDA margin', '%', 'calc', PCT, hist=H('IF(Segments!{y}5>10,Segments!{y}23/Segments!{y}5,"")'),
    calc='=IF({c}{erev}<>0,{c}{eeb}/{c}{erev},"")', note='Only one full year (FY26), so no 10-year average.')
row('epbm', 'memo: ethanol PBIT margin (reported)', '%', 'memo', PCT, hist=HN('Segments!{y}17'), h1='=Quarterly!O31')
row('alloc', 'memo: OMC allocation, ethanol supply year (Nov-Oct)', 'KL', 'common', MT, eng=84)
blank()
sec('D. Company totals and conversion-cost split')
row('rev', 'Revenue from operations (sum of segments)', 'Rs. crore', 'calc', CR, hist=H("'P&L'!{y}5"), h1='=Quarterly!O3',
    avg="=AVERAGE('P&L'!B5:K5)", calc='={c}{frev}+{c}{crev}+{c}{erev}')
row('eb', 'EBITDA (sum of segments)', 'Rs. crore', 'calc', CR, hist=H("'P&L'!{y}16"), h1='=Quarterly!O11', avg="=AVERAGE('P&L'!B16:K16)",
    calc='={c}{feb}+{c}{ceb}+{c}{eeb}')
row('ebm', 'EBITDA margin', '%', 'calc', PCT, hist=H("'P&L'!{y}17"), h1='=Quarterly!O12', avg='=Segments!K80', calc='={c}{eb}/{c}{rev}',
    note='10-yr average company EBITDA margin FY17-FY26 = the mid-cycle margin used for the mid-cycle memo value.')
row('omat', 'Other materials (VAM, DMF, chemicals, stock in trade) % of revenue', '%', 'common', PCT, eng=90,
    hist=H("('P&L'!{y}7+'P&L'!{y}8-Segments!{y}38-IF(ISNUMBER(Segments!{y}53),Segments!{y}53*Segments!{y}49/1E4,0)"
           "-IF(ISNUMBER(Segments!{y}64),Segments!{y}64*Segments!{y}60/1E4,0))/'P&L'!{y}5"),
    note=None)
row('semp', 'Split of conversion costs: employees', '%', 'common', PCT, eng=91, hist=H("'P&L'!{y}12/('P&L'!{y}12+'P&L'!{y}13+'P&L'!{y}15)"))
row('spf', 'Split of conversion costs: power and fuel', '%', 'common', PCT, eng=92, hist=H("'P&L'!{y}13/('P&L'!{y}12+'P&L'!{y}13+'P&L'!{y}15)"))
row('emp', 'Employee cost', 'Rs. crore', 'calc', CR, hist=H("'P&L'!{y}12"), h1='=Quarterly!O7', avg="=AVERAGE('P&L'!B12:K12)",
    calc='=(({c}{fvol}*{c}{fconv}+{c}{cvol}*{c}{cconv}+{c}{evol}*{c}{econv})/1E4-{c}{rev}*{c}{omat})*{c}{semp}',
    note='Conversion costs (volume x conversion cost per unit, less other materials) x employee share; same arithmetic as P&L row 12.')
row('pf', 'Power and fuel', 'Rs. crore', 'calc', CR, hist=H("'P&L'!{y}13"), avg="=AVERAGE('P&L'!B13:K13)",
    calc='=(({c}{fvol}*{c}{fconv}+{c}{cvol}*{c}{cconv}+{c}{evol}*{c}{econv})/1E4-{c}{rev}*{c}{omat})*{c}{spf}',
    note='FY23 spike = imported coal; FY26 includes the distillery boiler.')
blank()
sec('E. Below EBITDA: depreciation and capex, financing, other income (engine order), then tax and working capital')
row('depr', 'Depreciation % of opening net fixed assets', '%', 'common', PCT, eng=102, hist=H("'P&L'!{y}18/BS!{p}3"), h1='=Quarterly!O9*2/BS!K3',
    note=None)
row('capex', 'Capex', 'Rs. crore', 'scen', CR, eng=103, hist=H('-CF!{y}7'), avg='=-AVERAGE(CF!B7:K7)')
row('dep', 'Depreciation', 'Rs. crore', 'calc', CR, hist=H("'P&L'!{y}18"), h1='=Quarterly!O9', calc='={pc}{nfa}*{c}{depr}',
    note='Opening net fixed assets x rate.')
row('nfa', 'Net fixed assets, closing (PPE + CWIP)', 'Rs. crore', 'calc', CR, hist=H('BS!{y}3'), calc='={pc}{nfa}+{c}{capex}-{c}{dep}')
row('repay', 'Term-loan repayment (history: net borrowings repaid, + = repaid)', 'Rs. crore', 'common', CR, eng=108, hist=H('-CF!{y}10'))
row('intr', 'Interest rate on opening borrowings', '%', 'common', PCT, eng=109,
    hist=lambda y, p: ("=('P&L'!K21-{0})/BS!J13" if y == 'K' else None), note=None)
row('bchg', 'Bank and finance charges (LC, BG)', 'Rs. crore', 'common', CR, eng=110, hist_vals={'K': 2.19})
row('oiy', 'Other income: yield on opening liquid funds', '%', 'common', PCT, eng=111, hist=H("'P&L'!{y}20/BS!{p}8"), h1='=Quarterly!O4*2/BS!K8')
row('tax', 'Tax rate', '%', 'common', PCT, eng=112, hist=H("'P&L'!{y}26"), h1='=Quarterly!O17/Quarterly!O14', avg="=AVERAGE('P&L'!B26:K26)")
row('payout', 'Dividend payout', '%', 'common', PCT, eng=113, hist=H("'P&L'!{y}34"))
row('idays', 'Inventory days (on materials cost)', 'days', 'common', DAYS, eng=114, hist=H('Ratios!{y}3'),
    h1='=Quarterly!B34/((Quarterly!O5+Quarterly!O6)*2)*365', avg='=AVERAGE(Ratios!B3:K3)')
row('rdays', 'Receivable days (on revenue)', 'days', 'common', DAYS, eng=115, hist=H('Ratios!{y}4'), h1='=Quarterly!B35/(Quarterly!O3*2)*365',
    avg='=AVERAGE(Ratios!B4:K4)')
row('pdays', 'Payable days (on materials cost)', 'days', 'common', DAYS, eng=116, hist=H('Ratios!{y}5'),
    h1='=Quarterly!B41/((Quarterly!O5+Quarterly!O6)*2)*365', avg='=AVERAGE(Ratios!B5:K5)')
row('ocap', 'Other current assets % of revenue', '%', 'common', PCT, eng=117, hist=H("BS!{y}7/'P&L'!{y}5"))
row('sh', 'Shares outstanding', 'crore', 'common', '0.000', eng=118, hist=H("'P&L'!{y}30"))

EXTRA_NOTE = {
    'omat': '[A] 7.2% FY26 (AR FY26 p.73: VAM 22.1, DMF 3.3, others 47.6, traded 0.2 cr). History = materials consumed - ACN - polymer - grain, % of revenue.',
    'depr': '[A] Rs.12.49 cr FY26 on Rs.250.25 cr opening = 5.0%; H1FY27 annualised (Res Q2FY27 p.2). FY25-FY26 jump = ethanol plant capitalised Mar-2025.',
    'intr': '[A] 10.25-10.50% (AR FY26 p.69). History FY26 = (finance cost - bank charges) / opening borrowings; earlier years had almost no debt.',
    'bchg': '[A] Rs.2.19 cr FY26 (AR FY26 p.75; blue history input, no sheet holds it).',
    'eklpd': None,
}

# assign rows
TOP = 8
r = TOP
for d in R:
    d['r'] = r; r += 1
ROW = {d['key']: d['r'] for d in R if d.get('key')}
LAST = r - 1

DESC = {
    'bear': ['Imports rise with no anti-dumping duty: fibre volume falls back to the FY24-FY25 range (80-85% utilisation) and the spread over ACN '
             'falls to trough levels (fibre EBITDA ~Rs.6-7/kg, as in FY20 and FY24).',
             'CPP returns to the FY23-FY25 losses, OMC ethanol allocations are cut (65% utilisation) and grain gets dearer. Capex is maintenance only.'],
    'base': ['Fibre runs at ~92% of 42,000 MT; the H1FY27 spread eases in H2FY27 and fibre EBITDA drifts back towards mid-cycle '
             '(Rs.17-20/kg FY28-30E vs Rs.17 FY26 and a 10-year average of ~Rs.15).',
             'CPP fills to 85-88%; ethanol runs on the 180 KLPD consented capacity at 82-84% (just below the ESY27 OMC allocation). '
             'No anti-dumping duty assumed; maintenance capex only.'],
    'bull': ['Stated capacities at target utilisation (fibre and CPP 95%) with today\'s H1FY27 spreads held (duty or tight supply). '
             'The company gives no numeric guidance, so this stands in for management\'s plan.',
             'Ethanol goes to 240 KLPD from FY29E, which CARE says is "envisaged" (no board approval, cost or date disclosed), with ~Rs.66 crore '
             'extra capex over FY28-29E.'],
    'floor': ['Visible-earnings memo, not a forecast: FY26 volumes at mid-cycle per-kg margins plus only the allocated ethanol '
              '(ESY27 50,745 KL, repeated in FY29-30E).',
              'Floor fibre EBITDA is Rs.16.4-17.4/kg in FY28-30E (above the ~Rs.15 10-year average), so this memo sits above the bear case.'],
}


def build(nm):
    n = SCEN[nm]
    ws = wb.create_sheet(f'Drivers_{nm.capitalize()}', index=wb.sheetnames.index('Drivers') + n)
    ws['A1'] = f'Pasupati Acrylon - {nm.upper()} scenario drivers (FY = April-March; Rs. crore unless stated)'
    ws['A1'].font = Font(name='Arial', size=11, bold=True)
    for i, s in enumerate(DESC[nm]):
        ws[f'A{2 + i}'] = s; ws[f'A{2 + i}'].font = F()
    ws['A4'] = f"Change inputs here. The engine sheet 'Drivers' picks this tab when the selector = {n}."
    ws['A4'].font = F(b=True)
    ws['A5'] = ('Blue = input; green = link to another sheet (history, or common drivers kept on Drivers_Base so they are changed in one place); '
                'black = calculation on this tab.' if nm != 'base' else
                'Blue = input; green = link to another sheet; black = calculation on this tab. Drivers common to all scenarios are blue on this tab '
                'only; the other scenario tabs link to them.')
    ws['A5'].font = F(i=True)
    hdr = ['Driver', 'Unit', 'FY22A', 'FY23A', 'FY24A', 'FY25A', 'FY26A', 'H1FY27A', 'FY27E', 'FY28E', 'FY29E', 'FY30E',
           '10-yr avg FY17-26A (memo)', 'Basis / source']
    for j, h in enumerate(hdr):
        c = ws.cell(TOP - 1, j + 1, h); c.font = F(b=True); c.fill = HDR_FILL
        c.alignment = Alignment(horizontal='center' if 2 <= j <= 12 else None, wrap_text=(j == 12))
    ws.row_dimensions[TOP - 1].height = 36
    for d in R:
        rr = d['r']
        if d['kind'] == 'blank': continue
        if d['kind'] == 'section':
            ws[f'A{rr}'] = d['label']; ws[f'A{rr}'].font = F(b=True); continue
        ws[f'A{rr}'] = d['label']; ws[f'A{rr}'].font = F(b=d['kind'] == 'scen')
        ws[f'B{rr}'] = d['unit']; ws[f'B{rr}'].font = F()
        # history
        for tc, y, p in zip(TH, HIST, PREV):
            v = None
            if d.get('hist'):
                if d['key'] == 'intr':
                    v = f"=('P&L'!K21-G{ROW['bchg']})/BS!J13" if y == 'K' else None
                else:
                    v = d['hist'](y, p)
            if d.get('hist_vals') and y in d['hist_vals']:
                v = d['hist_vals'][y]
            if v is None: continue
            c = ws[f'{tc}{rr}']; c.value = v; c.number_format = d['fmt']
            c.font = F(BLUE if not (isinstance(v, str) and v.startswith('=')) else GREEN)
        if d.get('h1'):
            c = ws[f'H{rr}']; c.value = d['h1']; c.number_format = d['fmt']; c.font = F(GREEN)
        if d.get('avg'):
            c = ws[f'M{rr}']; c.value = d['avg']; c.number_format = d['fmt']; c.font = F(GREEN, i=True)
        # forecast
        for k, (tc, ec) in enumerate(zip(FC, ENG)):
            c = ws[f'{tc}{rr}']; c.number_format = d['fmt']
            if d['kind'] == 'scen':
                c.value = dv[f'{ec}{d["eng"] + n}'].value; c.font = F(BLUE)
            elif d['kind'] == 'common':
                v = dv[f'{ec}{d["eng"]}'].value
                if v is None: continue
                if nm == 'base':
                    c.value = v; c.font = F(BLUE)
                else:
                    c.value = f"='Drivers_Base'!{tc}{rr}"; c.font = F(GREEN)
            elif d['kind'] == 'calc':
                pc = 'G' if tc == 'I' else FC[k - 1]
                c.value = d['calc'].format(c=tc, pc=pc, **ROW); c.font = F()
        # note
        note = EXTRA_NOTE.get(d['key']) or d.get('note')
        if d.get('eng') and d['key'] not in EXTRA_NOTE:
            h = dv[f'H{d["eng"]}'].value
            note = h if not d.get('note') else f'{d["note"]} {h or ""}'.strip()
        if d['key'] == 'eklpd':
            note = (dv['H57'].value or '') + ' History FY26: capacity KL / 330 days = 150 KLPD.'
        if note:
            ws[f'N{rr}'] = note; ws[f'N{rr}'].font = F()
    # what this scenario produces
    s0 = LAST + 2
    ws[f'A{s0}'] = f'What this scenario produces (snapshot, run 29-Nov-2026: values pasted from a run with Drivers!C3 = {n})'
    ws[f'A{s0}'].font = F(b=True)
    for j, h in enumerate(hdr[:12]):
        c = ws.cell(s0 + 1, j + 1, h if j else ''); c.font = F(b=True); c.fill = HDR_FILL
        c.alignment = Alignment(horizontal='center' if j >= 2 else None)
    snap = [('Revenue', 'Rs. crore', CR), ('  growth', '%', PCT), ('EBITDA', 'Rs. crore', CR), ('  EBITDA margin', '%', PCT),
            ('PAT', 'Rs. crore', CR), ('EPS', 'Rs.', '0.00'), ('BVPS', 'Rs.', '0.0'), ('ROE (PAT / average equity)', '%', PCT),
            ('Cash from operations', 'Rs. crore', CR), ('Net debt (negative = net cash)', 'Rs. crore', CR)]
    for i, (lab, u, fm) in enumerate(snap):
        ws[f'A{s0 + 2 + i}'] = lab; ws[f'A{s0 + 2 + i}'].font = F(); ws[f'B{s0 + 2 + i}'] = u; ws[f'B{s0 + 2 + i}'].font = F()
    t = s0 + 2 + len(snap)
    ws[f'A{t}'] = 'FY29E target price at the peer-average P/E (snapshot)'; ws[f'B{t}'] = 'Rs./share'
    ws[f'A{t + 1}'] = 'Upside vs CMP Rs.67.95 (27-Nov-2026)'; ws[f'B{t + 1}'] = '%'
    ws[f'A{t + 2}'] = 'CHECK: EBITDA calculated on this tab vs snapshot (non-zero = inputs changed since the run; re-run the scenarios)'
    for a in (f'A{t}', f'B{t}', f'A{t + 1}', f'B{t + 1}', f'A{t + 2}'): ws[a].font = F()
    for tc in FC:
        c = ws[f'{tc}{t + 2}']; c.value = f'=IF(ISNUMBER({tc}{s0 + 4}),ROUND({tc}{ROW["eb"]}-{tc}{s0 + 4},1),"")'; c.number_format = '0.0'; c.font = F()
    ws.column_dimensions['A'].width = 58; ws.column_dimensions['B'].width = 11
    for col in 'CDEFGHIJKL': ws.column_dimensions[col].width = 9.5
    ws.column_dimensions['M'].width = 12; ws.column_dimensions['N'].width = 120
    ws.freeze_panes = f'C{TOP}'
    return ws, s0


snap_rows = {}
for nm in ['bear', 'base', 'bull', 'floor']:
    ws, s0 = build(nm)
    snap_rows[nm] = s0

# ---- engine sheet rewiring ----
TAB = {1: 'Drivers_Bear', 2: 'Drivers_Base', 3: 'Drivers_Bull', 4: 'Drivers_Floor'}
for d in R:
    if d.get('kind') == 'scen':
        live = d['eng']
        assert str(dv[f'C{live}'].value).startswith('=CHOOSE'), live
        for n, tab in TAB.items():
            sub = live + n
            assert str(dv[f'A{sub}'].value).strip() == ['bear', 'base', 'bull', 'floor'][n - 1], (sub, dv[f'A{sub}'].value)
            for tc, ec in zip(FC, ENG):
                c = dv[f'{ec}{sub}']; c.value = f"='{tab}'!{tc}{d['r']}"; c.font = F(GREEN)
            dv.row_dimensions[sub].outlineLevel = 1; dv.row_dimensions[sub].hidden = True
    elif d.get('kind') == 'common':
        for tc, ec in zip(FC, ENG):
            c = dv[f'{ec}{d["eng"]}']
            if c.value is None: continue
            assert not (isinstance(c.value, str) and c.value.startswith('=')), (d['eng'], c.value)
            c.value = f"='Drivers_Base'!{tc}{d['r']}"; c.font = F(GREEN)
dv.sheet_properties.outlinePr.summaryBelow = False
dv['A1'] = ("Drivers (engine sheet): live values for the scenario picked in C3; tags in column H: [A] actual, [M] management, [E] our estimate. "
            "Rs. crore unless stated.")
dv['A2'] = ("Inputs live on Drivers_Bear / Drivers_Base / Drivers_Bull (and Drivers_Floor for the floor memo). This sheet only calculates. "
            "Scenario selector: Drivers!C3.")
dv['A2'].font = F(color='C00000', b=True)
wb.save(FN)
print('tabs built; rows', TOP, '-', LAST, 'snapshot header rows', snap_rows)
import json
json.dump(dict(ROW=ROW, SNAP=snap_rows, LAST=LAST), open(sys.argv[2], 'w'), indent=1)
