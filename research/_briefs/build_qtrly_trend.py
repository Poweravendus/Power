"""Build a 'Qtrly_Trend' sheet (quarterly / half-yearly P&L trend) in each company model.
Usage: python3 build_qtrly_trend.py <company>   (qualiance | bonfiglioli | pasupati)
All cells are links (green) or formulas (black); no new inputs. Re-runnable (replaces the sheet)."""
import sys
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L

A = 'Arial'
GRN = Font(name=A, size=9, color='008000')
BLK = Font(name=A, size=9)
BOLD = Font(name=A, size=9, bold=True)
WH = Font(name=A, size=9, bold=True, color='FFFFFF')
NOTE = Font(name=A, size=8, italic=True, color='595959')
NAVY = PatternFill('solid', fgColor='1F3864')
GREY = PatternFill('solid', fgColor='D9D9D9')
LIGHT = PatternFill('solid', fgColor='F2F2F2')

ROWS = [  # key, label, kind
    ('rev', 'Revenue from operations', 'num'),
    ('yoy', '  growth vs same period last year', 'pct'),
    ('pop', '  growth vs previous period', 'pct'),
    ('mat', 'Materials (incl. change in stock)', 'num'),
    ('gp', 'Gross profit', 'num'),
    ('gm', '  gross margin', 'pct'),
    ('emp', 'Employee cost', 'num'),
    ('oth', 'Other expenses', 'num'),
    ('ebitda', 'EBITDA (excl. other income)', 'num'),
    ('em', '  EBITDA margin', 'pct'),
    ('ebitda_yoy', '  EBITDA growth vs same period last year', 'pct'),
    ('oi', 'Other income', 'num'),
    ('dep', 'Depreciation', 'num'),
    ('fin', 'Finance cost', 'num'),
    ('exc', 'Exceptional / prior-period items (+ = income)', 'num'),
    ('pbt', 'PBT', 'num'),
    ('tax', 'Tax', 'num'),
    ('tr', '  tax rate', 'pct'),
    ('pat', 'PAT', 'num'),
    ('pm', '  PAT margin', 'pct'),
    ('pat_yoy', '  PAT growth vs same period last year', 'pct'),
    ('chk', 'CHECK: PBT built up minus PBT linked (should be 0)', 'chk'),
]


def build(path, title, note_lines, groups, seg_rows=None):
    """groups: list of (group title, [col specs]); col spec = dict(label, map: key->formula str or None, yoy: label or None, pop: label or None)."""
    wb = openpyxl.load_workbook(path)
    if 'Qtrly_Trend' in wb.sheetnames:
        del wb['Qtrly_Trend']
    after = 'Quarterly' if 'Quarterly' in wb.sheetnames else 'Half-yearly'
    ws = wb.create_sheet('Qtrly_Trend', index=wb.sheetnames.index(after) + 1)
    ws['A1'] = title; ws['A1'].font = Font(name=A, size=11, bold=True)
    for i, t in enumerate(note_lines):
        ws.cell(2 + i, 1, t).font = NOTE
    r_hdr = 3 + len(note_lines) + 1
    # column positions
    col = 2; pos = {}; grp_spans = []
    for gtitle, cols in groups:
        start = col
        for c in cols:
            pos[c['label']] = col; col += 1
        grp_spans.append((gtitle, start, col - 1)); col += 1  # spacer
    last_col = col - 2
    for gtitle, s, e in grp_spans:
        ws.cell(r_hdr, s, gtitle).font = WH
        for cc in range(s, e + 1):
            ws.cell(r_hdr, cc).fill = NAVY
    ws.cell(r_hdr, 1, 'Rs. crore').font = WH; ws.cell(r_hdr, 1).fill = NAVY
    for gtitle, cols in groups:
        for c in cols:
            x = ws.cell(r_hdr + 1, pos[c['label']], c['label']); x.font = BOLD; x.fill = GREY
            x.alignment = Alignment(horizontal='center', wrap_text=True)
    ws.cell(r_hdr + 1, 1).fill = GREY
    ws.row_dimensions[r_hdr + 1].height = 26
    r0 = r_hdr + 2
    rowno = {k: r0 + i for i, (k, _, _) in enumerate(ROWS)}
    allrows = list(ROWS)
    if seg_rows:
        base = r0 + len(ROWS) + 1
        ws.cell(base, 1, 'Segments').font = BOLD
        for j, (k, lab, kind) in enumerate(seg_rows):
            rowno[k] = base + 1 + j
        allrows += seg_rows
    for k, lab, kind in allrows:
        r = rowno[k]
        ws.cell(r, 1, lab).font = BOLD if k in ('rev', 'ebitda', 'pat') else (Font(name=A, size=9, color='FF0000', bold=True) if kind == 'chk' else BLK)
    for gtitle, cols in groups:
        for c in cols:
            cl = L(pos[c['label']]); m = c['map']
            def ref(k):
                return f'{cl}{rowno[k]}'
            for k, lab, kind in allrows:
                r = rowno[k]; cell = ws.cell(r, pos[c['label']])
                f = None
                if k in m and m[k] is not None:
                    f = m[k]
                elif k == 'gp':
                    f = f'={ref("rev")}-{ref("mat")}'
                elif k == 'gm':
                    f = f'=IFERROR({ref("gp")}/{ref("rev")},"")'
                elif k == 'em':
                    f = f'=IFERROR({ref("ebitda")}/{ref("rev")},"")'
                elif k == 'tr':
                    f = f'=IFERROR({ref("tax")}/{ref("pbt")},"")'
                elif k == 'pm':
                    f = f'=IFERROR({ref("pat")}/{ref("rev")},"")'
                elif k in ('yoy', 'ebitda_yoy', 'pat_yoy') and c.get('yoy'):
                    base_k = {'yoy': 'rev', 'ebitda_yoy': 'ebitda', 'pat_yoy': 'pat'}[k]
                    pc = L(pos[c['yoy']])
                    f = f'=IFERROR({cl}{rowno[base_k]}/{pc}{rowno[base_k]}-1,"")'
                elif k == 'pop' and c.get('pop'):
                    pc = L(pos[c['pop']])
                    f = f'=IFERROR({cl}{rowno["rev"]}/{pc}{rowno["rev"]}-1,"")'
                elif k == 'chk' and 'pbt' in m and m.get('ebitda'):
                    f = f'=ROUND({ref("ebitda")}+{ref("oi")}-{ref("dep")}-{ref("fin")}+N({ref("exc")})-{ref("pbt")},2)'
                if f is not None:
                    cell.value = f
                    body = f[1:]
                    single_link = ('!' in body and body.count('!') == 1 and not any(op in body.split('!', 1)[1] for op in '+-*/') and not body.startswith('-'))
                    cell.font = Font(name=A, size=9, color='FF0000') if kind == 'chk' else (GRN if single_link else BLK)
                    cell.number_format = '0.0%' if kind == 'pct' else '#,##0.0;(#,##0.0);-'
                if c.get('shade'):
                    cell.fill = LIGHT
    ws.column_dimensions['A'].width = 44
    for cc in range(2, last_col + 2):
        ws.column_dimensions[L(cc)].width = 10.5
    ws.freeze_panes = ws.cell(r_hdr + 2, 2)
    ws.sheet_view.showGridLines = False
    wb.save(path)
    print('built Qtrly_Trend in', path, 'rows', max(rowno.values()), 'cols', last_col)


def qcols(sheet, colmap, rows):
    """Helper: map keys to links on a source sheet column."""
    return {k: (f"={sheet}!{colmap}{r}" if isinstance(r, int) else (r.format(c=colmap) if r else None)) for k, r in rows.items()}


which = sys.argv[1]
if which == 'qualiance':
    P = '/home/user/Power/research/Qualiance_International/QUALIANCE_Model_v2.xlsx'
    hy = {'rev': 3, 'oi': 4, 'mat': "='Half-yearly'!{c}5+'Half-yearly'!{c}6", 'emp': 7, 'oth': 8, 'dep': 12, 'fin': 13,
          'exc': "=-'Half-yearly'!{c}15", 'pbt': 16, 'tax': 17, 'pat': 18,
          'ebitda': "='Half-yearly'!{c}3-'Half-yearly'!{c}5-'Half-yearly'!{c}6-'Half-yearly'!{c}7-'Half-yearly'!{c}8"}
    pl = {'rev': 3, 'mat': 8, 'emp': 11, 'oth': 12, 'ebitda': 15, 'oi': 18, 'dep': 20, 'fin': 22, 'exc': 23, 'pbt': 24, 'tax': 25, 'pat': 27}
    def H(c):
        return {k: (f"='Half-yearly'!{c}{v}" if isinstance(v, int) else v.format(c=c)) for k, v in hy.items()}
    def PL(c):
        return {k: f"='P&L'!{c}{v}" for k, v in pl.items()}
    def IMPL(c_pl, c_hy):  # full year (P&L) minus first half (Half-yearly)
        out = {}
        for k in pl:
            hk = hy.get(k)
            h = (f"'Half-yearly'!{c_hy}{hk}" if isinstance(hk, int) else (hk.format(c=c_hy)[1:] if hk else '0'))
            sign = '-' if not (isinstance(hk, str) and hk.startswith('=-')) else '+'
            h2 = h.lstrip('-') if sign == '+' else h
            out[k] = f"='P&L'!{c_pl}{pl[k]}{sign}({h2})"
        return out
    groups = [
        ('Half-years (SME: results are half-yearly only)', [
            dict(label='1HFY26A', map=H('C')),
            dict(label='2HFY26A', map=H('D'), pop='1HFY26A'),
            dict(label='1HFY27A', map=H('F'), yoy='1HFY26A', pop='2HFY26A'),
            dict(label='2HFY27E (base, implied)', map=IMPL('F', 'F'), yoy='2HFY26A', pop='1HFY27A', shade=True)]),
        ('Full years', [
            dict(label='FY24A', map=PL('C')),
            dict(label='FY25A', map=PL('D'), yoy='FY24A'),
            dict(label='FY26A (audited)', map=H('E'), yoy='FY25A'),
            dict(label='FY27E (base)', map=PL('F'), yoy='FY26A (audited)', shade=True)]),
    ]
    notes = ['Qualiance is on the NSE SME platform, which reports half-yearly, not quarterly. No half-year figures exist before 1HFY26 (unlisted). Half-years are audited / limited-review figures.',
             '2HFY27E = base FY27E (live scenario) minus 1HFY27 actual. FY26 here is the audited figure (P&L sheet uses restated FY26: PAT Rs.11.9 cr vs audited Rs.10.7 cr).',
             'Green = link to Half-yearly / P&L sheets, black = formula. Shaded = estimate.']
    build(P, 'Qualiance International - half-yearly P&L trend', notes, groups)

elif which == 'bonfiglioli':
    P = '/home/user/Power/research/Bonfiglioli_Transmissions/BONFIG_Model_v2.xlsx'
    q = {'rev': 3, 'mat': 6, 'emp': 7, 'oth': 8, 'ebitda': 9, 'dep': 11, 'oi': 12, 'fin': 13, 'pbt': 14, 'tax': 15, 'pat': 16,
         'seg_ia': 21, 'seg_oh': 22, 'seg_wind': 23, 'seg_oth': 24}
    pl = {'rev': 3, 'mat': 7, 'emp': 9, 'oth': 13, 'ebitda': 14, 'dep': 16, 'oi': 18, 'fin': 19, 'pbt': 20, 'tax': 21, 'pat': 25}
    def Q(c, segs=True):
        return {k: f"=Quarterly!{c}{v}" for k, v in q.items() if segs or not k.startswith('seg')}
    def PL(c):
        return {k: f"='P&L'!{c}{v}" for k, v in pl.items()}
    def IMPL(c_pl, c_q):
        return {k: f"='P&L'!{c_pl}{pl[k]}-Quarterly!{c_q}{q[k]}" for k in pl}
    groups = [
        ('Quarters (company year = calendar year; Q3FY26 = Jul-Sep 2026)', [
            dict(label='Q3FY25', map=Q('B')),
            dict(label='Q4FY25 (derived)', map=Q('C'), pop='Q3FY25'),
            dict(label='Q1FY26 (derived)', map=Q('D'), pop='Q4FY25 (derived)'),
            dict(label='Q2FY26', map=Q('E'), pop='Q1FY26 (derived)'),
            dict(label='Q3FY26', map=Q('F'), yoy='Q3FY25', pop='Q2FY26'),
            dict(label='Q4FY26E (base, implied)', map=IMPL('E', 'J'), yoy='Q4FY25 (derived)', pop='Q3FY26', shade=True)]),
        ('Half-years', [
            dict(label='H1FY25', map=Q('G')),
            dict(label='H2FY25 (derived)', map=IMPL('D', 'G'), pop='H1FY25'),
            dict(label='H1FY26', map=Q('H'), yoy='H1FY25', pop='H2FY25 (derived)'),
            dict(label='H2FY26E (base, implied)', map=IMPL('E', 'H'), yoy='H2FY25 (derived)', pop='H1FY26', shade=True)]),
        ('Nine months and full years', [
            dict(label='9MFY25', map=Q('I')),
            dict(label='9MFY26', map=Q('J'), yoy='9MFY25'),
            dict(label='FY24A', map=PL('C')),
            dict(label='FY25A', map=PL('D'), yoy='FY24A'),
            dict(label='FY26E (base)', map=PL('E'), yoy='FY25A', shade=True)]),
    ]
    segs = [('seg_ia', 'Industry & Automation revenue', 'num'), ('seg_oh', 'Off-Highway Mobility revenue', 'num'),
            ('seg_wind', 'Wind revenue', 'num'), ('seg_oth', 'Others (scrap, incentives)', 'num')]
    notes = ['Year = January-December (FY26 = calendar 2026). Q4FY25 and Q1FY26 are derived (full year or half-year minus the reported periods); quarterly segment data exists only where shown.',
             'H2FY25 = FY25 (restated, P&L) minus H1FY25 (results basis): the Prospectus and results show slightly different H1FY25 figures (Quarterly sheet memo rows 26-27), so treat H2FY25 as approximate.',
             'Q4FY26E and H2FY26E = base FY26E (live scenario) minus reported 9M / H1. Green = link, black = formula, shaded = estimate.']
    build(P, 'Bonfiglioli Transmissions - quarterly and half-yearly P&L trend', notes, groups, seg_rows=segs)

elif which == 'pasupati':
    P = '/home/user/Power/research/Pasupati_Acrylon/PASUPTAC_Model_v2.xlsx'
    q = {'rev': 3, 'oi': 4, 'mat': "=Quarterly!{c}5+Quarterly!{c}6", 'emp': 7, 'fin': 8, 'dep': 9, 'oth': 10, 'ebitda': 11, 'exc': "=-Quarterly!{c}13",
         'pbt': 15, 'tax': 17, 'pat': 18, 'sr_f': 21, 'sr_c': 22, 'sr_e': 23, 'sp_f': 25, 'sp_c': 26, 'sp_e': 27}
    pl = {'rev': 5, 'mat': 10, 'emp': 12, 'oth': 14, 'ebitda': 16, 'dep': 18, 'oi': 20, 'fin': 21, 'exc': 22, 'pbt': 23, 'tax': 25, 'pat': 27}
    def Q(c):
        return {k: (f"=Quarterly!{c}{v}" if isinstance(v, int) else v.format(c=c)) for k, v in q.items()}
    def QSUM(c1, c2):
        out = {}
        for k, v in q.items():
            if isinstance(v, int):
                out[k] = f"=Quarterly!{c1}{v}+Quarterly!{c2}{v}"
            elif k == 'mat':
                out[k] = f"=Quarterly!{c1}5+Quarterly!{c1}6+Quarterly!{c2}5+Quarterly!{c2}6"
            elif k == 'exc':
                out[k] = f"=-(Quarterly!{c1}13+Quarterly!{c2}13)"
        return out
    def PL(c):
        return {k: f"='P&L'!{c}{v}" for k, v in pl.items()}
    def IMPL(c_pl, c_q):
        out = {}
        for k, v in pl.items():
            qv = q[k]
            if isinstance(qv, int):
                out[k] = f"='P&L'!{c_pl}{v}-Quarterly!{c_q}{qv}"
            elif k == 'mat':
                out[k] = f"='P&L'!{c_pl}{v}-Quarterly!{c_q}5-Quarterly!{c_q}6"
            elif k == 'exc':
                out[k] = f"='P&L'!{c_pl}{v}+Quarterly!{c_q}13"
        return out
    qlab = ['Q3FY24', 'Q4FY24', 'Q1FY25', 'Q2FY25', 'Q3FY25', 'Q4FY25', 'Q1FY26', 'Q2FY26', 'Q3FY26', 'Q4FY26', 'Q1FY27', 'Q2FY27']
    qcols_ = 'BCDEFGHIJKLM'
    quarters = []
    for i, (lab, c) in enumerate(zip(qlab, qcols_)):
        d = dict(label=lab, map=Q(c))
        if i >= 1: d['pop'] = qlab[i - 1]
        if i >= 4: d['yoy'] = qlab[i - 4]
        quarters.append(d)
    groups = [
        ('Quarters', quarters),
        ('Half-years', [
            dict(label='H1FY25', map=QSUM('D', 'E')),
            dict(label='H2FY25', map=QSUM('F', 'G'), pop='H1FY25'),
            dict(label='H1FY26', map=QSUM('H', 'I'), yoy='H1FY25', pop='H2FY25'),
            dict(label='H2FY26', map=QSUM('J', 'K'), yoy='H2FY25', pop='H1FY26'),
            dict(label='H1FY27', map=QSUM('L', 'M'), yoy='H1FY26', pop='H2FY26'),
            dict(label='H2FY27E (base, implied)', map=IMPL('L', 'O'), yoy='H2FY26', pop='H1FY27', shade=True)]),
        ('Full years', [
            dict(label='FY25A', map=PL('J')),
            dict(label='FY26A', map=PL('K'), yoy='FY25A'),
            dict(label='FY27E (base)', map=PL('L'), yoy='FY26A', shade=True)]),
    ]
    segs = [('sr_f', 'Segment revenue - acrylic fibre', 'num'), ('sr_c', 'Segment revenue - CPP film', 'num'), ('sr_e', 'Segment revenue - ethanol', 'num'),
            ('sp_f', 'Segment result (PBIT) - fibre', 'num'), ('sp_c', 'Segment result (PBIT) - CPP film', 'num'), ('sp_e', 'Segment result (PBIT) - ethanol', 'num')]
    notes = ['Quarterly results as reported (Quarterly sheet). Other expenses include power and fuel (not split quarterly).',
             'H2FY27E = base FY27E (live scenario) minus H1FY27 actual. Segment figures are not forecast for the implied half or full years.',
             'Green = link, black = formula, shaded = estimate.']
    # segment rows for half-years: sums
    for g in groups[1][1]:
        if 'implied' in g['label']:
            continue
    build(P, 'Pasupati Acrylon - quarterly and half-yearly P&L trend', notes, groups, seg_rows=segs)
