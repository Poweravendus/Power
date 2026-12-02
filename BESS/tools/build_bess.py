"""India BESS database + model builder.
usage: python3 -I tools/build_bess.py data/projects_base.json out.xlsx
  projects_base.json : one record per winning storage-linked award (see tools/extract_base.py)
Sheets: UC - Stnd. BESS, UC - Hybrid Storage, Future Awards, Operational, Historical Analysis, BESS Estimates, CEA."""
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

# ---------------------------------------------------------------- timing defaults used to pre-fill 'Months to COD' (punched per row; edit a row to delay it)
M_SB, M_RS, M_FUT = 36, 42, 39          # 18-month signing lag + 18 / 24 / ~21-month build
DEF_HRS = 4                              # hours where storage duration is not stated / disclosed
ASOF = datetime.datetime(2026, 12, 1)

# ---------------------------------------------------------------- records + storage fill (decisions of Nov-26, see storage_fill.py)
exec(open(os.path.join(HERE, 'storage_fill.py')).read())
won = [dict(x) for x in BASE + ADD_ROWS if FILL.get((x['scheme'], x['bidder']), ('',))[0] != 'drop' and x['src_row'] not in DROP_ROWS]
for x in won:
    x['award_note'] = x.get('award_note')
    if x['scheme'] in AWARD_FIX: x['award'], x['award_note'] = AWARD_FIX[x['scheme']]
    x['award'] = datetime.datetime.strptime(x['award'], '%Y-%m-%d')
    if x['scheme'] in SEG_FIX: x['seg'] = SEG_FIX[x['scheme']]
    if (x['scheme'], x['bidder']) in TARIFF_FIX: x['tariff'] = TARIFF_FIX[(x['scheme'], x['bidder'])]
    x['fill'] = FILL.get((x['scheme'], x['bidder']))
    if x['src_row'] in SIZE_FIX:
        cmw_, smw_, smwh_, note_ = SIZE_FIX[x['src_row']]
        x['cmw'] = cmw_; x['fill'] = ('disc', smw_, smwh_, note_)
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

# ACME scale factor: (portfolio total - merchant built - fixed ACME rows) / base of scaled rows
_acme = [x for x in won if x['dev'] == 'Acme']
def _base(x):
    if x['fill'] and x['fill'][0] == 'ratio': return round(float(x['cmw']) * RATIO_VAL[x['fill'][1]])
    if x['fill'] and x['fill'][0] in ('disc', 'zero'): return x['fill'][2] if x['fill'][0] == 'disc' else 0
    if x['est'] == 'h_est': return round(x['smw']) * 4
    return x['smwh'] or 0
ACME_MERCHANT = 1243.884   # Suryodaya merchant MWh in Operational (not tender-linked)
_fixed = sum(_base(x) for x in _acme if x['src_row'] not in ACME_SCALE); _scal = sum(_base(x) for x in _acme if x['src_row'] in ACME_SCALE)
ACME_K = round((ACME_PORTFOLIO - ACME_MERCHANT - _fixed) / _scal, 2)
print('ACME fixed', round(_fixed), 'scaled base', round(_scal), 'factor', ACME_K)
wb = Workbook(); wb.remove(wb.active)
# ================================================================ 1. Projects – two sheets
SH = {'SB': 'UC - Stnd. BESS', 'RS': 'UC - Hybrid Storage'}
XCOLS = ['Already built MWh', 'Still to build MWh', 'Still to build MW', 'Master row #']   # filled in model.py once Operational exists
COLS = {'SB': ['Tender', 'State', 'Developer', 'Storage MWh', 'Duration (h)', 'Storage MW', 'Award month', 'Award FY', 'Months to COD', 'COD', 'COD FY'] + XCOLS,
        'RS': ['Segment', 'Tender', 'State', 'Developer', 'Contracted MW', 'Storage MWh', 'Duration (h)', 'Storage MW', 'Award month', 'Award FY', 'Months to COD', 'COD', 'COD FY'] + XCOLS}
TITLES = {'SB': 'Standalone BESS awards – one row per winning bidder (Renewable_All_Bids_Master)',
          'RS': 'RE + storage awards (solar/hybrid + ESS, FDRE, peak, RTC) – one row per winning bidder (Renewable_All_Bids_Master)'}
CMAP, LAST, PROWS = {}, {}, {}
FUT_SEG = 'Future award'; FUT_YEARS = [2027, 2028, 2029, 2030, 2031, 2032]
FA_P0 = 13 + len(PLAYERS) + 4   # first player row of Future Awards table 3 (asserted in model.py)
r0 = 5
def addm(d, m):
    y, mo = divmod(d.month - 1 + m, 12); return datetime.datetime(d.year + y, mo + 1, min(d.day, 28))
def mdiff(a, t): return (t.year - a.year) * 12 + (t.month - a.month)
LATE = datetime.datetime(2027, 6, 1)     # overdue & unbuilt -> ~6 months after 1-Dec-26
def months_to_cod(x, key):
    m = M_SB if key == 'SB' else M_RS
    if x['src_row'] in COD_FIX:
        f = COD_FIX[x['src_row']][0]
        return mdiff(x['award'], datetime.datetime(2027, 3, 1) if f == 2027 else datetime.datetime(f - 1, 10, 1)), COD_FIX[x['src_row']][1]
    if addm(x['award'], m) < ASOF:
        return mdiff(x['award'], LATE), f'Overdue: standard {m} months had passed by Dec-26 and project not fully built – pushed to ~Jun-27'
    return m, None
for key in ('SB', 'RS'):
    ws = wb.create_sheet(SH[key])
    std(ws, {'B': 58, 'C': 16, 'D': 16, 'H': 11, 'I': 9, 'J': 9, 'K': 9} if key == 'SB' else {'B': 15, 'C': 58, 'D': 16, 'E': 16, 'J': 11, 'K': 9, 'L': 9})
    title(ws, 2, TITLES[key])
    put(ws, 3, 2, f'COD = award month + months to COD (blue: {M_SB if key == "SB" else M_RS} = 18-month signing lag + {18 if key == "SB" else 24}-month build; overdue / company-guided rows adjusted – edit a row to delay it). Blue = estimate or judgement.', FI)
    cols = COLS[key]; C = {n: 2 + i for i, n in enumerate(cols)}; CMAP[key] = C
    header(ws, 4, 2, cols)
    rows = [x for x in won if (x['seg'] == 'Standalone BESS') == (key == 'SB')]; PROWS[key] = rows
    for i, x in enumerate(rows):
        r = r0 + i
        if 'Segment' in C: put(ws, r, C['Segment'], x['seg'])
        put(ws, r, C['Tender'], x['scheme']); put(ws, r, C['State'], x['state']); put(ws, r, C['Developer'], x['dev'])
        if 'Contracted MW' in C: put(ws, r, C['Contracted MW'], float(x['cmw']), fmt=NUM)
        sh = f"{L(C['Storage MWh'])}{r}"; hh = f"{L(C['Duration (h)'])}{r}"
        kind = x['fill'][0] if x['fill'] else None
        if key == 'SB':
            hrs = 2 if x['est'] == 'h_guvnl' else round(x['smwh'] / float(x['cmw']), 2)
            mwh, mwh_f, hrs_f = float(x['cmw']) * hrs, F, F
        elif kind == 'ratio':
            mwh, mwh_f, hrs, hrs_f = round(float(x['cmw']) * RATIO_VAL[x['fill'][1]]), FBLUE, DEF_HRS, FBLUE
        elif kind == 'zero':
            mwh, mwh_f, hrs, hrs_f = 0, F, DEF_HRS, F
        elif kind == 'disc':
            mwh, mwh_f = round(x['fill'][2]), F
            hrs, hrs_f = (round(x['fill'][2] / x['fill'][1], 2), F) if x['fill'][1] else (DEF_HRS, FBLUE)
        elif x['est'] == 'h_est':
            mwh, mwh_f, hrs, hrs_f = round(x['smw']) * DEF_HRS, FBLUE, DEF_HRS, FBLUE
        else:
            mwh, mwh_f, hrs, hrs_f = round(x['smwh']), F, round(x['smwh'] / x['smw'], 2), F
        note = x['fill'][-1] if x['fill'] else None
        if kind == 'ratio': note = f"{note}. Estimate: contracted MW x {RATIO_VAL[x['fill'][1]]} MWh/MW ({'FDRE' if x['fill'][1] == 'FDRE' else 'RTC'} ratio)"
        if x['est'] == 'h_est': note = f'Tender gives storage MW only: {round(x["smw"])} MW x {DEF_HRS}h'
        if x['src_row'] in ACME_SCALE:
            mwh, mwh_f = round(mwh * ACME_K), FBLUE
            note = f"{ACME_SCALE[x['src_row']]}: storage not disclosed per project; x{ACME_K} so ACME total ties to ~20 GWh BESS in ACME Q2FY27 presentation"
        put(ws, r, C['Storage MWh'], mwh, mwh_f, NUM)
        if note: ws.cell(row=r, column=C['Storage MWh']).comment = Comment(note, 'Spark')
        put(ws, r, C['Duration (h)'], hrs, hrs_f, DEC1)
        put(ws, r, C['Storage MW'], f'={sh}/{hh}', fmt=NUM)
        am = put(ws, r, C['Award month'], x['award'], FBLUE if x['award_note'] else F, MON)
        if x['award_note']: am.comment = Comment(x['award_note'], 'Spark')
        a_, mo_, k_ = (f"{L(C[n])}{r}" for n in ('Award month', 'Months to COD', 'COD'))
        put(ws, r, C['Award FY'], '=' + fy(a_), fmt='0')
        m, mnote = months_to_cod(x, key)
        mc = put(ws, r, C['Months to COD'], m, FBLUE, '0')
        if mnote: mc.comment = Comment(mnote, 'Spark')
        put(ws, r, C['COD'], f'=EDATE({a_},{mo_})', fmt=MON)
        put(ws, r, C['COD FY'], '=' + fy(k_), fmt='0')
        put(ws, r, C['Master row #'], x['src_row'], FI, '0')
    LAST[key] = r0 + len(rows) - 1
    if key == 'RS':                                   # future awards as project rows (estimates; split by market share on Future Awards sheet)
        r = LAST[key] + 1
        put(ws, r, C['Tender'], 'Future awards – estimates (not yet awarded): Future Awards table 3 x 1,000, one row per player per award year', FB); r += 1
        for y in FUT_YEARS:
            for p in PLAYERS:
                put(ws, r, C['Segment'], FUT_SEG, FI); put(ws, r, C['Tender'], f'Future award FY{str(y)[2:]} (estimate)', FI)
                put(ws, r, C['State'], 'n/a', FI); put(ws, r, C['Developer'], p)
                put(ws, r, C['Storage MWh'], f"='Future Awards'!{L(4 + FUT_YEARS.index(y))}{FA_P0 + PLAYERS.index(p)}*1000", FG, NUM)
                put(ws, r, C['Duration (h)'], DEF_HRS, FBLUE, DEC1)
                sh, hh = f"{L(C['Storage MWh'])}{r}", f"{L(C['Duration (h)'])}{r}"
                put(ws, r, C['Storage MW'], f'={sh}/{hh}', fmt=NUM)
                am = datetime.datetime(2027, 2, 1) if y == 2027 else datetime.datetime(y - 1, 10, 1)
                put(ws, r, C['Award month'], am, FBLUE, MON)
                a_, mo_, k_ = (f"{L(C[n])}{r}" for n in ('Award month', 'Months to COD', 'COD'))
                put(ws, r, C['Award FY'], '=' + fy(a_), fmt='0')
                put(ws, r, C['Months to COD'], M_FUT, FBLUE, '0')
                put(ws, r, C['COD'], f'=EDATE({a_},{mo_})', fmt=MON)
                put(ws, r, C['COD FY'], '=' + fy(k_), fmt='0')
                put(ws, r, C['Already built MWh'], 0, fmt=NUM)
                put(ws, r, C['Still to build MWh'], f'={sh}', fmt=NUM)
                put(ws, r, C['Still to build MW'], f"={L(C['Storage MW'])}{r}", fmt=NUM)
                r += 1
        LAST[key] = r - 1
    ws.freeze_panes = 'C5' if key == 'RS' else 'B5'; ws.auto_filter.ref = f'B4:{L(1 + len(cols))}{LAST[key]}'
def RNG(key, n): return f"'{SH[key]}'!${L(CMAP[key][n])}${r0}:${L(CMAP[key][n])}${LAST[key]}"
def S2(col, *crit):
    """SUMIFS over both project sheets – actual awards only (excludes the future-award estimate rows)."""
    ex = {'SB': [], 'RS': [('Segment', f'"<>{FUT_SEG}"')]}
    parts = []
    for k in ('SB', 'RS'):
        cr = list(crit) + ex[k]
        parts.append('SUMIFS(' + ','.join([RNG(k, col)] + [f'{RNG(k, c)},{v}' for c, v in cr]) + ')' if cr else f'SUM({RNG(k, col)})')
    return '+'.join(parts)
def S2all(col, *crit):
    """SUMIFS over both project sheets incl. future-award rows (used for still-to-build in the Model)."""
    return '+'.join('SUMIFS(' + ','.join([RNG(k, col)] + [f'{RNG(k, c)},{v}' for c, v in crit]) + ')' for k in ('SB', 'RS'))

exec(open(os.path.join(HERE, 'splits.py')).read())
exec(open(os.path.join(HERE, 'model.py')).read())
exec(open(os.path.join(HERE, 'cea_notes.py')).read())
ORDER = [(SH['SB'], '1F4E79'), (SH['RS'], '1F4E79'), (SH['FA'], 'C55A11'), ('Operational', '548235'),
         ('Historical Analysis', '7030A0'), ('BESS Estimates', 'C00000'), ('CEA', '7F7F7F')]
wb._sheets = [wb[n] for n, _ in ORDER]
# house look: grey background, black text, black bold headers with a rule (blue kept only for punched inputs, red for notes)
from copy import copy
GREYBG = PatternFill('solid', fgColor='F2F2F2'); RULE = Side(style='thin', color='000000')
for n, tab in ORDER:
    ws = wb[n]; ws.sheet_properties.tabColor = tab
    mr, mc = ws.max_row + 3, min(ws.max_column + 1, 40)
    for row in ws.iter_rows(min_row=1, max_row=mr, min_col=1, max_col=mc):
        for cell in row:
            fg = (cell.fill.fgColor.rgb or '')[-6:] if cell.fill and cell.fill.fill_type else ''
            col = (cell.font.color.rgb or '')[-6:] if cell.font and cell.font.color and isinstance(cell.font.color.rgb, str) else ''
            if fg == '336699':                                  # header row
                cell.font = copy(cell.font); cell.font = Font(name='Arial', size=9, bold=True, color='000000')
                cell.border = Border(bottom=RULE)
            elif fg == 'DCE6F2':                                # section bar
                cell.font = Font(name='Arial', size=9, bold=True, color='000000')
            elif col in ('FFFFFF', '008000'):
                f = copy(cell.font); f.color = '000000'; cell.font = f
            cell.fill = GREYBG
wb.save(OUT)
print('saved', OUT, 'standalone', LAST['SB'] - r0 + 1, 'RE+storage', LAST['RS'] - r0 + 1, 'players', PLAYERS)
