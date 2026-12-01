"""India BESS database + model builder.
usage: python3 -I tools/build_bess.py data/projects_base.json out.xlsx
  projects_base.json : one record per winning storage-linked award (see tools/extract_base.py)
Sheets: Standalone BESS -> RE + Storage -> Splits -> Operational -> Model -> Inputs -> CEA_Status -> Notes."""
import json, sys, os, collections, datetime
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.comments import Comment

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = json.load(open(sys.argv[1])); OUT = sys.argv[2]
F = Font(name='Arial', size=9); FB = Font(name='Arial', size=9, bold=True)
FBLUE = Font(name='Arial', size=9, color='0000FF'); FBLUEB = Font(name='Arial', size=9, color='0000FF', bold=True)
FH = Font(name='Arial', size=9, bold=True, color='FFFFFF'); FT = Font(name='Arial', size=11, bold=True)
FI = Font(name='Arial', size=8, italic=True, color='595959'); FG = Font(name='Arial', size=9, color='008000')
HDR = PatternFill('solid', fgColor='336699'); SUB = PatternFill('solid', fgColor='DCE6F2')
NUM = '#,##0_);(#,##0);"–"_)'; DEC = '0.00_);(0.00);"–"_)'; DEC1 = '0.0_);(0.0);"–"_)'; PCT = '0%_);(0%);"–"_)'
MON = 'mmm-yy'

def std(ws, widths=None):
    ws.sheet_view.showGridLines = False
    ws.sheet_format.defaultRowHeight = 12; ws.sheet_format.customHeight = True
    ws.column_dimensions['A'].width = 2
    for c in range(2, 60): ws.column_dimensions[L(c)].width = 8
    for col, w in (widths or {}).items(): ws.column_dimensions[col].width = w
def put(ws, r, c, v, font=F, fmt=None, fill=None, align=None):
    cell = ws.cell(row=r, column=c, value=v); cell.font = font
    if fmt: cell.number_format = fmt
    if fill: cell.fill = fill
    if align: cell.alignment = Alignment(horizontal=align, vertical='center', wrap_text=True)
    return cell
def header(ws, r, c0, labels, fill=HDR):
    for j, h in enumerate(labels): put(ws, r, c0 + j, h, FH, fill=fill, align='center')
    ws.row_dimensions[r].height = 30
def title(ws, r, txt): put(ws, r, 2, txt, FT)
def section(ws, r, txt): put(ws, r, 2, txt, FB, fill=SUB)
def fy(ref): return f'YEAR({ref})+IF(MONTH({ref})>3,1,0)'

# ---------------------------------------------------------------- Inputs (every assumption in one place)
IN = {'hrs': 'Inputs!$D$5', 'guvnl': 'Inputs!$D$6', 'days': 'Inputs!$D$11', 'avail': 'Inputs!$D$12', 'cyc': 'Inputs!$D$13',
      'chg': 'Inputs!$D$14', 'loss': 'Inputs!$D$15', 'asof': 'Inputs!$D$18', 'm_sa': 'Inputs!$D$19', 'm_re': 'Inputs!$D$20', 'm_late': 'Inputs!$D$21', 'lag': 'Inputs!$D$22'}
ASOF = datetime.datetime(2026, 12, 1)

# ---------------------------------------------------------------- records + storage fill (decisions of Nov-26, see storage_fill.py)
exec(open(os.path.join(HERE, 'storage_fill.py')).read())
won = [dict(x) for x in BASE if FILL.get((x['scheme'], x['bidder']), ('',))[0] != 'drop']
for x in won:
    x['award_note'] = None
    if x['scheme'] in AWARD_FIX: x['award'], x['award_note'] = AWARD_FIX[x['scheme']]
    x['award'] = datetime.datetime.strptime(x['award'], '%Y-%m-%d')
    if x['scheme'] in SEG_FIX: x['seg'] = SEG_FIX[x['scheme']]
    if (x['scheme'], x['bidder']) in TARIFF_FIX: x['tariff'] = TARIFF_FIX[(x['scheme'], x['bidder'])]
    x['fill'] = FILL.get((x['scheme'], x['bidder']))
    if x['fill']:
        kind = x['fill'][0]; x['est'] = None; mw = float(x['cmw'])
        if kind == 'disc': x['smw'], x['smwh'] = x['fill'][1], x['fill'][2]
        elif kind == 'zero': x['smw'], x['smwh'] = 0, 0
        elif kind == 'ratio': x['smw'], x['smwh'] = None, mw * RATIO_VAL[x['fill'][1]]
# developer top-10 by storage MWh across both sheets (estimates at 4 h, GUVNL at 2 h)
agg = collections.defaultdict(float)
for x in sorted(won, key=lambda x: x['src_row']):
    m = x['smwh'] if x['smwh'] else ((x['smw'] or 0) * (4 if x['est'] == 'h_est' else 2) if x['est'] else 0)
    agg[x['group'] or 'Others'] += m
TOP = [g for g, v in sorted(agg.items(), key=lambda t: -t[1]) if g not in ('Others', None)][:10]
for x in won: x['dev'] = x['group'] if x['group'] in TOP else 'Others'
PLAYERS = TOP + ['Others']
SEG_ORDER = ['Standalone BESS', 'Solar + ESS', 'Hybrid + ESS', 'FDRE', 'Peak power', 'RTC']
won.sort(key=lambda x: (SEG_ORDER.index(x['seg']), -x['award'].timestamp(), x['scheme'], -(x['cmw'] or 0)))

wb = Workbook(); wb.remove(wb.active)
# ================================================================ 1. Projects – two sheets
SH = {'SB': 'Standalone BESS', 'RS': 'RE + Storage'}
COLS = {'SB': ['Tender', 'State', 'Developer', 'Storage MWh', 'Duration (h)', 'Storage MW', 'Tariff (Rs lakh/MW/month)', 'Storage cost (Rs/kWh)',
               'Incl. charging (Rs/kWh)', 'Award month', 'Award FY', 'SCOD (derived)', 'SCOD FY', 'Expected COD FY'],
        'RS': ['Segment', 'Tender', 'State', 'Developer', 'Contracted MW', 'Storage MWh', 'Duration (h)', 'Storage MW', 'Tariff (Rs/kWh)',
               'Award month', 'Award FY', 'SCOD (derived)', 'SCOD FY', 'Expected COD FY']}
TITLES = {'SB': 'Standalone BESS awards – one row per winning bidder (Renewable_All_Bids_Master)',
          'RS': 'RE + storage awards (solar/hybrid + ESS, FDRE, peak, RTC) – one row per winning bidder (Renewable_All_Bids_Master)'}
CMAP, LAST = {}, {}
r0 = 5
for key in ('SB', 'RS'):
    ws = wb.create_sheet(SH[key])
    std(ws, {'B': 58, 'C': 16, 'D': 16, 'H': 11, 'I': 11, 'J': 11, 'K': 9} if key == 'SB' else {'B': 15, 'C': 58, 'D': 16, 'E': 16, 'J': 9, 'K': 9})
    title(ws, 2, TITLES[key])
    put(ws, 3, 2 if key == 'RS' else 2, 'SCOD = award month + PPA/BESPA signing lag + standard construction period (Inputs); Expected COD FY = SCOD, or as-of + 6 months if SCOD has passed (used for future capacity in Model). Blue = estimate.', FI)
    cols = COLS[key]; C = {n: 2 + i for i, n in enumerate(cols)}; CMAP[key] = C
    header(ws, 4, 2, cols)
    rows = [x for x in won if (x['seg'] == 'Standalone BESS') == (key == 'SB')]
    for i, x in enumerate(rows):
        r = r0 + i
        if 'Segment' in C: put(ws, r, C['Segment'], x['seg'])
        put(ws, r, C['Tender'], x['scheme']); put(ws, r, C['State'], x['state']); put(ws, r, C['Developer'], x['dev'])
        if 'Contracted MW' in C: put(ws, r, C['Contracted MW'], float(x['cmw']), fmt=NUM)
        # storage: punch MWh (whole numbers) and duration; MW = MWh / hours
        sm = f"{L(C['Storage MW'])}{r}"; sh = f"{L(C['Storage MWh'])}{r}"; hh = f"{L(C['Duration (h)'])}{r}"
        kind = x['fill'][0] if x['fill'] else None
        if key == 'SB':
            hrs = 2 if x['est'] == 'h_guvnl' else round(x['smwh'] / float(x['cmw']), 2)   # GUVNL 250 MW: 2h (IndiGrid share commissioned 180/360)
            mwh, mwh_f, hrs_f = float(x['cmw']) * hrs, F, F
        elif kind == 'ratio':
            mwh, mwh_f, hrs, hrs_f = f"=ROUND({L(C['Contracted MW'])}{r}*{RATIO_CELL[x['fill'][1]]},0)", FBLUE, f"={IN['hrs']}", FBLUE
        elif kind == 'zero':
            mwh, mwh_f, hrs, hrs_f = 0, F, None, F
        elif kind == 'disc':
            mwh, mwh_f = round(x['fill'][2]), F
            hrs, hrs_f = (round(x['fill'][2] / x['fill'][1], 2), F) if x['fill'][1] else (f"={IN['hrs']}", FBLUE)
        elif x['est'] == 'h_est':                       # tender gives storage MW only: MWh = MW x assumed hours
            mwh, mwh_f, hrs, hrs_f = f"={round(x['smw'])}*{hh}", FBLUE, f"={IN['hrs']}", FBLUE
        else:
            mwh, mwh_f, hrs, hrs_f = round(x['smwh']), F, round(x['smwh'] / x['smw'], 2), F
        put(ws, r, C['Storage MWh'], mwh, mwh_f, NUM)
        put(ws, r, C['Duration (h)'], hrs, hrs_f, DEC1)
        put(ws, r, C['Storage MW'], f'=IF(N({hh})>0,{sh}/{hh},0)', fmt=NUM)
        tcol = 'Tariff (Rs lakh/MW/month)' if key == 'SB' else 'Tariff (Rs/kWh)'
        put(ws, r, C[tcol], x['tariff'], fmt=DEC)
        if key == 'SB':
            tf_, du_, sc_ = f"{L(C[tcol])}{r}", f"{L(C['Duration (h)'])}{r}", f"{L(C['Storage cost (Rs/kWh)'])}{r}"
            # BESS_PSP_Master BESS!O56:R70: (Rs/MW/month x 12) / (days x 24 x availability x hours/24 x cycles x 1000)
            put(ws, r, C['Storage cost (Rs/kWh)'], f'=IF(AND(ISNUMBER({tf_}),N({du_})>0),{tf_}*100000*12/({IN["days"]}*24*{IN["avail"]}*({du_}/24)*{IN["cyc"]}*1000),"")', fmt=DEC)
            put(ws, r, C['Incl. charging (Rs/kWh)'], f'=IF(ISNUMBER({sc_}),{sc_}+{IN["chg"]}*(1+{IN["loss"]}),"")', fmt=DEC)
        if x['fill']:
            ws.cell(row=r, column=C['Storage MWh']).comment = Comment(x['fill'][-1], 'Spark')
        am = put(ws, r, C['Award month'], x['award'], FBLUE if x['award_note'] else F, MON)
        if x['award_note']: am.comment = Comment(x['award_note'], 'Spark')
        a_, s_ = f"{L(C['Award month'])}{r}", f"{L(C['SCOD (derived)'])}{r}"
        put(ws, r, C['Award FY'], '=' + fy(a_), fmt='0')
        put(ws, r, C['SCOD (derived)'], f"=EDATE({a_},{IN['lag']}+{IN['m_sa'] if key == 'SB' else IN['m_re']})", fmt=MON)
        put(ws, r, C['SCOD FY'], '=' + fy(s_), fmt='0')
        ex = f"IF({s_}<{IN['asof']},EDATE({IN['asof']},{IN['m_late']}),{s_})"
        put(ws, r, C['Expected COD FY'], '=' + fy(ex), fmt='0')
    LAST[key] = r0 + len(rows) - 1
    ws.freeze_panes = 'C5' if key == 'RS' else 'B5'; ws.auto_filter.ref = f'B4:{L(1 + len(cols))}{LAST[key]}'
def RNG(key, n): return f"'{SH[key]}'!${L(CMAP[key][n])}${r0}:${L(CMAP[key][n])}${LAST[key]}"
def S2(col, *crit):
    """SUMIFS over both project sheets; crit = (column name, criterion) pairs."""
    return '+'.join('SUMIFS(' + ','.join([RNG(k, col)] + [f'{RNG(k, c)},{v}' for c, v in crit]) + ')' for k in ('SB', 'RS'))

exec(open(os.path.join(HERE, 'splits.py')).read())
exec(open(os.path.join(HERE, 'model.py')).read())
exec(open(os.path.join(HERE, 'cea_notes.py')).read())
wb._sheets = [wb[n] for n in (SH['SB'], SH['RS'], 'Splits', 'Operational', 'Model', 'Inputs', 'CEA_Status', 'Notes')]
wb.save(OUT)
print('saved', OUT, 'standalone', LAST['SB'] - r0 + 1, 'RE+storage', LAST['RS'] - r0 + 1, 'players', PLAYERS)
