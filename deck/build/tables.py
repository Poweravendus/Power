"""Slides 5-6: port-wise capacity and volume tables from the new model, Ramayapatnam boxed in red."""
import sys, openpyxl
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.dml import MSO_LINE
from pptx.oxml.ns import qn
from lxml import etree
M = "/root/.claude/uploads/2c0b58ce-5fd3-51e5-88c1-06a103f7e73a/93b82609-JSW_Infra_2.xlsx"
ws = openpyxl.load_workbook(M, data_only=True)['Assumptions']
YRS = ['FY21', 'FY22', 'FY23', 'FY24', 'FY25', 'FY26', 'FY27E', 'FY28E', 'FY29E', 'FY30E']
COL = {y: 7 + i for i, y in enumerate(YRS)}  # FY21 = col G
SKIP = ('xxx', 'Slurry Pipeline Phase II')
def block(r0, r1):
    rows = []
    for r in range(r0, r1):
        n = ws.cell(r, 2).value
        if not n or n in SKIP: continue
        rows.append((n, [float(ws.cell(r, COL[y]).value or 0) for y in YRS]))
    return rows
INTL = ('Fujairah Liquid Storage', 'Oman Port')
NAVY, MID, LIGHT, RED = RGBColor(0x33, 0x66, 0x99), RGBColor(0x8D, 0xB4, 0xE2), RGBColor(0xDC, 0xE6, 0xF1), RGBColor(0xCD, 0x19, 0x1A)

def cagr(a, b, n):
    return 'NM' if a <= 0 or b <= 0 else f'{(b / a) ** (1 / n) - 1:.0%}'

def build(slide, title, section, rows, fmt, headline, source, total_label):
    for sh in slide.shapes:
        if sh.has_text_frame:
            for p in sh.text_frame.paragraphs:
                for r in p.runs:
                    if r.text == 'xxx': r.text = headline
                    elif r.text.startswith('Source:'): r.text = source
    tot = [sum(v[i] for _, v in rows) for i in range(10)]
    intl = [sum(v[i] for n, v in rows if n in INTL) for i in range(10)]
    dom = [t - x for t, x in zip(tot, intl)]
    body = [('sec', section, None)] + [('row', n, v) for n, v in rows] + [('tot', total_label, tot)]
    nr, nc = len(body) + 2, 13
    X, Y, W = 0.17, 1.32, 12.66
    widths = [2.56] + [0.82] * 10 + [0.95, 0.95]
    rh = min(0.225, 5.75 / nr)
    gf = slide.shapes.add_table(nr, nc, Inches(X), Inches(Y), Inches(W), Inches(rh * nr))
    gf.name = title
    tbl = gf.table
    tblPr = tbl._tbl.tblPr
    for a in ('firstRow', 'bandRow'): tblPr.set(a, '0')
    sid = tblPr.find(qn('a:tableStyleId'))
    if sid is not None: sid.text = '{5940675A-B579-460E-94D1-54222C63F5DA}'  # no style, table grid
    for i, w in enumerate(widths): tbl.columns[i].width = Inches(w)
    for r in range(nr): tbl.rows[r].height = Inches(rh)
    def put(r, c, txt, bold=False, col=RGBColor(0, 0, 0), fill=None, al=PP_ALIGN.RIGHT, top=False, bot=False):
        cell = tbl.cell(r, c)
        cell.margin_left = cell.margin_right = Inches(0.05); cell.margin_top = cell.margin_bottom = Inches(0)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf = cell.text_frame; tf.text = txt if txt else ' '; p = tf.paragraphs[0]; p.alignment = al
        f = p.runs[0].font; f.size = Pt(9.5); f.bold = bold; f.name = 'Calibri'; f.color.rgb = col
        ep = p._p.find(qn('a:endParaRPr'))
        if ep is None: ep = etree.SubElement(p._p, qn('a:endParaRPr'))
        ep.set('lang', 'en-US'); ep.set('sz', '850')
        if fill is None: cell.fill.background()
        else: cell.fill.solid(); cell.fill.fore_color.rgb = fill
        tcPr = cell._tc.get_or_add_tcPr()
        for tag in ('a:lnL', 'a:lnR', 'a:lnT', 'a:lnB'):
            e = tcPr.find(qn(tag))
            if e is not None: tcPr.remove(e)
        for tag, on in (('a:lnL', False), ('a:lnR', False), ('a:lnT', top), ('a:lnB', bot)):
            ln = etree.SubElement(tcPr, qn(tag), w='9525' if on else '0')
            if on:
                sf = etree.SubElement(ln, qn('a:solidFill')); etree.SubElement(sf, qn('a:srgbClr'), val='808080')
            else:
                etree.SubElement(ln, qn('a:noFill'))
        # schema order: borders must precede fill
        for f in [x for x in tcPr if x.tag in (qn('a:solidFill'), qn('a:noFill'))]:
            tcPr.remove(f); tcPr.append(f)
    # header rows
    for c in range(nc):
        put(0, c, '', fill=LIGHT if c >= 11 else None)
        put(1, c, '', fill=LIGHT if c >= 11 else None, bot=True)
    put(0, 0, title, True, al=PP_ALIGN.LEFT)
    tbl.cell(0, 11).merge(tbl.cell(0, 12)); put(0, 11, 'CAGR', True, fill=LIGHT, al=PP_ALIGN.CENTER, bot=True)
    for i, y in enumerate(YRS): put(1, 1 + i, y, True, bot=True)
    put(1, 11, 'FY21–25', True, fill=LIGHT, bot=True); put(1, 12, 'FY26–30E', True, fill=LIGHT, bot=True)
    ram_row = None
    for k, (kind, name, vals) in enumerate(body):
        r = k + 2
        if kind == 'sec':
            for c in range(nc): put(r, c, '', fill=MID)
            put(r, 0, name, True, RGBColor(0xFF, 0xFF, 0xFF), MID, PP_ALIGN.LEFT); continue
        if kind == 'gap':
            for c in range(nc): put(r, c, '', fill=LIGHT if c in (0, 11, 12) else None)
            continue
        b = kind == 'tot'
        if name == 'Ramayapatnam': ram_row = r
        put(r, 0, name, b, fill=LIGHT, al=PP_ALIGN.LEFT, top=b, bot=b)
        for i, v in enumerate(vals):
            put(r, 1 + i, '-' if abs(v) < 1e-9 else fmt(v), b, top=b, bot=b)
        put(r, 11, cagr(vals[0], vals[4], 4), b, fill=LIGHT, top=b, bot=b)
        put(r, 12, cagr(vals[5], vals[9], 4), b, fill=LIGHT, top=b, bot=b)
    fr = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(X), Inches(Y), Inches(W), Inches(rh * nr))
    fr.name = 'Table frame'; fr.fill.background(); fr.shadow.inherit = False
    fr.line.color.rgb = NAVY; fr.line.width = Pt(0.75)
    if ram_row is not None:
        box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(X + 0.02), Inches(Y + rh * ram_row + 0.01), Inches(W - 0.04), Inches(rh - 0.02))
        box.name = 'Ramayapatnam highlight'; box.fill.background(); box.shadow.inherit = False
        box.line.color.rgb = RED; box.line.width = Pt(1.75); box.line.dash_style = MSO_LINE.DASH
    return tot

def _sl(prs, n):
    # source slide file -> position in deck (python-pptx renames parts on save)
    return prs.slides[{2: 1, 8: 4, 7: 6, 9: 8, 4: 9, 5: 10, 6: 11, 10: 12}[n] + 3]
prs = Presentation(sys.argv[1])
cap = block(88, 111); vol = block(3, 27)
f1 = lambda v: f'{v:,.1f}' if abs(v - round(v)) > 1e-6 else f'{v:,.0f}'
f0 = lambda v: f'{v:,.0f}'
ct = build(_sl(prs,5), 'JSW Infra Consolidated', 'Port wise capacity – MTPA', cap, f1,
      'Capacity more than doubles to ~406 MTPA by FY30E (22% CAGR); Ramayapatnam adds 34 MTPA, ~15% of the FY26–30E addition',
      'Source: Company, Avendus Spark Research. Note: Keni (30 MTPA) is expected from Dec-31E, beyond the period shown', 'Total')
vt = build(_sl(prs,6), 'JSW Infra Consolidated', 'Port wise volumes – mn tonnes', vol, f0,
      'Volumes double to ~247 MT by FY30E (20% CAGR); Ramayapatnam contributes ~19 MT, ~15% of the FY26–30E increase',
      'Source: Company, Avendus Spark Research', 'Total')
print('cap', [round(x, 1) for x in ct], 'vol', [round(x, 1) for x in vt])
prs.save(sys.argv[1]); print('tables ok')
