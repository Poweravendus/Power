"""India BESS database + model builder.
usage: python3 -I tools/build_bess.py data/projects_base.json out.xlsx [--nofill]
  projects_base.json : one record per winning storage-linked award (extracted from Renewable_All_Bids_Master; see tools/extract_base.py)
  --nofill           : reproduce the pre-storage-fill version (for regression checks only)
Sheets: Projects -> Splits -> Operational -> Model -> CEA_Status -> Notes."""
import json, sys, os, collections, datetime
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.comments import Comment

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = json.load(open(sys.argv[1])); OUT = sys.argv[2]
FILLED = '--nofill' not in sys.argv
F = Font(name='Arial', size=9); FB = Font(name='Arial', size=9, bold=True)
FBLUE = Font(name='Arial', size=9, color='0000FF'); FBLUEB = Font(name='Arial', size=9, color='0000FF', bold=True)
FH = Font(name='Arial', size=9, bold=True, color='FFFFFF'); FT = Font(name='Arial', size=11, bold=True)
FI = Font(name='Arial', size=8, italic=True, color='595959'); FG = Font(name='Arial', size=9, color='008000')
HDR = PatternFill('solid', fgColor='336699'); SUB = PatternFill('solid', fgColor='DCE6F2'); GREY = PatternFill('solid', fgColor='7F7F7F')
NUM = '#,##0_);(#,##0);"–"_)'; DEC = '0.00_);(0.00);"–"_)'; DEC1 = '0.0_);(0.0);"–"_)'; PCT = '0%_);(0%);"–"_)'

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

# ---------------------------------------------------------------- records + storage fill (decisions of Nov-26, see storage_fill.py)
exec(open(os.path.join(HERE, 'storage_fill.py')).read())
won = [dict(x) for x in BASE]
for x in won: x['fill'] = None
if FILLED:
    won = [x for x in won if FILL.get((x['scheme'], x['bidder']), ('',))[0] != 'drop']
    for x in won:
        if x['scheme'] in FY_FIX: x['fy_loa'] = FY_FIX[x['scheme']]
        if x['scheme'] in SEG_FIX: x['seg'] = SEG_FIX[x['scheme']]
        if (x['scheme'], x['bidder']) in TARIFF_FIX: x['tariff'] = TARIFF_FIX[(x['scheme'], x['bidder'])]
        x['fill'] = FILL.get((x['scheme'], x['bidder']))
        if x['fill']:
            kind = x['fill'][0]; x['est'] = None; mw = float(x['cmw'])
            if kind == 'disc': x['smw'], x['smwh'] = x['fill'][1], x['fill'][2]
            elif kind == 'zero': x['smw'], x['smwh'] = 0, 0
            elif kind == 'ratio': x['smw'], x['smwh'] = None, mw * RATIO_VAL[x['fill'][1]]
# developer top-10 by storage MWh (estimates at 4 h, GUVNL at 2 h)
agg = collections.defaultdict(float)
for x in sorted(won, key=lambda x: x['src_row']):
    m = x['smwh'] if x['smwh'] else ((x['smw'] or 0) * (4 if x['est'] == 'h_est' else 2) if x['est'] else 0)
    agg[x['group'] or 'Others'] += m
TOP = [g for g, v in sorted(agg.items(), key=lambda t: -t[1]) if g not in ('Others', None)][:10]
for x in won: x['dev'] = x['group'] if x['group'] in TOP else 'Others'
PLAYERS = TOP + ['Others']
SEG_ORDER = ['Standalone BESS', 'Solar + ESS', 'Hybrid + ESS', 'FDRE', 'Peak power', 'RTC']
won.sort(key=lambda x: (SEG_ORDER.index(x['seg']), -(x['fy_loa'] or 0), x['scheme'], -(x['cmw'] or 0)))

wb = Workbook()
# ================================================================ 1. Projects
wp = wb.active; wp.title = 'Projects'
std(wp, {'B': 15, 'C': 58, 'D': 16, 'E': 16, 'K': 15, 'L': 11, 'M': 11})
title(wp, 2, 'India storage awards – one row per winning bidder (from Renewable_All_Bids_Master)')
PC = ['Segment', 'Tender', 'State', 'Developer', 'Contracted MW', 'Storage MW', 'Storage MWh', 'Duration (h)', 'Tariff', 'Tariff unit', 'Storage cost (Rs/kWh)', 'Incl. charging (Rs/kWh)', 'Award FY', 'SCOD FY']
header(wp, 4, 2, PC)
C = {n: 2 + i for i, n in enumerate(PC)}
r0 = 5
for i, x in enumerate(won):
    r = r0 + i
    put(wp, r, C['Segment'], x['seg']); put(wp, r, C['Tender'], x['scheme']); put(wp, r, C['State'], x['state']); put(wp, r, C['Developer'], x['dev'])
    put(wp, r, C['Storage MW'], x['smw'], fmt=NUM)
    sm = f"{L(C['Storage MW'])}{r}"; sh = f"{L(C['Storage MWh'])}{r}"
    if x['est']: put(wp, r, C['Storage MWh'], f"={sm}*Model!$D${7 if x['est'] == 'h_est' else 8}", FBLUE, NUM)
    else: put(wp, r, C['Storage MWh'], x['smwh'], fmt=NUM)
    put(wp, r, C['Duration (h)'], f'=IF(AND(N({sm})>0,N({sh})>0),{sh}/{sm},"")', fmt=DEC1)
    put(wp, r, C['Tariff'], x['tariff'], fmt=DEC)
    put(wp, r, C['Tariff unit'], 'Rs lakh/MW/month' if x['seg'] == 'Standalone BESS' else 'Rs/kWh')
    tf_, du_ = f"{L(C['Tariff'])}{r}", f"{L(C['Duration (h)'])}{r}"
    sc_ = f"{L(C['Storage cost (Rs/kWh)'])}{r}"
    if x['seg'] == 'Standalone BESS':
        # BESS_PSP_Master BESS!O56:R70: (Rs/MW/month x 12) / (days x 24 x availability x hours/24 x cycles x 1000)
        put(wp, r, C['Storage cost (Rs/kWh)'], f'=IF(AND(ISNUMBER({tf_}),N({du_})>0),{tf_}*100000*12/(Model!$P$7*24*Model!$P$8*({du_}/24)*Model!$P$9*1000),"")', fmt=DEC)
        put(wp, r, C['Incl. charging (Rs/kWh)'], f'=IF(ISNUMBER({sc_}),{sc_}+Model!$P$10*(1+Model!$P$11),"")', fmt=DEC)
    if x['fill']:
        kind, cm_ = x['fill'][0], f"{L(C['Contracted MW'])}{r}"
        if kind == 'ratio':
            put(wp, r, C['Storage MWh'], f"={cm_}*{RATIO_CELL[x['fill'][1]]}", FBLUE, NUM)
            put(wp, r, C['Storage MW'], f"={sh}/Model!$D$7", FBLUE, NUM)
        elif kind == 'disc' and x['fill'][1] is None:
            put(wp, r, C['Storage MW'], f"={sh}/Model!$D$7", FBLUE, NUM)
        wp.cell(row=r, column=C['Storage MWh']).comment = Comment(x['fill'][-1], 'Spark')
    put(wp, r, C['Award FY'], x['fy_loa'], fmt='0'); put(wp, r, C['SCOD FY'], x['scod_fy'], fmt='0')
    put(wp, r, C['Contracted MW'], float(x['cmw']), fmt=NUM)
last = r0 + len(won) - 1
wp.freeze_panes = 'C5'; wp.auto_filter.ref = f'B4:{L(C[PC[-1]])}{last}'
def RNG(n): return f"Projects!${L(C[n])}${r0}:${L(C[n])}${last}"

exec(open(os.path.join(HERE, 'splits.py')).read())
exec(open(os.path.join(HERE, 'model.py')).read())
exec(open(os.path.join(HERE, 'cea_notes.py')).read())
wb._sheets = [wb[n] for n in ('Projects', 'Splits', 'Operational', 'Model', 'CEA_Status', 'Notes')]
wb.save(OUT)
print('saved', OUT, 'rows', len(won), 'players', PLAYERS)
