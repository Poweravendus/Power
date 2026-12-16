"""Slide 7 table (left half) and three paired bar charts (right)."""
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.dml import MSO_LINE
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.oxml.ns import qn
from lxml import etree
NAVY, LIGHT, RED, GREY = RGBColor(0x33, 0x66, 0x99), RGBColor(0xDC, 0xE6, 0xF1), RGBColor(0xCD, 0x19, 0x1A), RGBColor(0xA6, 0xA6, 0xA6)
WHITE, BLACK = RGBColor(0xFF, 0xFF, 0xFF), RGBColor(0, 0, 0)
def _sl(prs, n):
    # source slide file -> position in deck (python-pptx renames parts on save)
    return prs.slides[{2: 1, 8: 4, 7: 6, 9: 8, 4: 9, 5: 10, 6: 11, 10: 12}[n] + 3]
prs = Presentation(sys.argv[1]); s = _sl(prs,7)
ROWS = [  # label, keni, ram, bold, tall
 ('Structure', '100% owned private port', 'DBFOT concession, 30 yrs', False, True),
 ('State’s take', 'Royalty ~Rs 17/t (~3% of revenue)', '10.08% revenue share + 12% equity', False, True),
 ('COD', 'Dec-31', 'Mar-29', False, False),
 ('Capacity, MTPA', '30', '34', False, False),
 ('Total capital employed (incl. premium, ex-GST)', '41,190', '67,000', True, False),
 ('   of which upfront premium', '–', '15,000', False, False),
 ('Capex / tonne, Rs/t', '1,373', '1,971', True, False),
 ('Realisation, Rs/t', '600', '583', False, False),
 ('EBITDA margin, %', '65%', '50%', False, False),
 ('Utilisation, %', '75%', '75%', False, False),
 ('EBITDA (capacity × utilisation × realisation × margin)', '8,775', '7,440', False, False),
 ('EBITDA / tonne, Rs/t', '390', '292', False, False),
 ('Less: Depreciation (4.5% of capital employed)', '1,854', '3,015', False, False),
 ('EBIT', '6,921', '4,425', True, False),
 ('Less: Tax (25.17%)', '1,742', '1,114', False, False),
 ('NOPAT (EBIT – tax)', '5,179', '3,311', True, False),
 ('Pre-tax ROCE = EBIT / capital employed', '16.8%', '6.6%', True, False),
 ('Post-tax ROCE = NOPAT / capital employed', '12.6%', '4.9%', True, False),
 ('Payback (capital / EBITDA), years', '4.7 yrs', '9.0 yrs', False, False),
]
X, Y, W = 0.17, 1.36, 6.25
widths = [3.55, 1.3, 1.4]
heights = [0.42, 0.22] + [0.36 if r[4] else 0.245 for r in ROWS]
gf = s.shapes.add_table(len(heights), 3, Inches(X), Inches(Y), Inches(W), Inches(sum(heights)))
gf.name = 'Keni vs Ramayapatnam table'
tbl = gf.table; tp = tbl._tbl.tblPr
for a in ('firstRow', 'bandRow'): tp.set(a, '0')
sid = tp.find(qn('a:tableStyleId'))
if sid is not None: sid.text = '{5940675A-B579-460E-94D1-54222C63F5DA}'
for i, w in enumerate(widths): tbl.columns[i].width = Inches(w)
for i, h in enumerate(heights): tbl.rows[i].height = Inches(h)
def put(r, c, txt, bold=False, col=BLACK, fill=None, al=PP_ALIGN.RIGHT, bot=False, sz=9):
    cell = tbl.cell(r, c)
    cell.margin_left = cell.margin_right = Inches(0.06); cell.margin_top = cell.margin_bottom = Inches(0)
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf = cell.text_frame; tf.word_wrap = True; tf.text = txt or ' '; p = tf.paragraphs[0]; p.alignment = al
    f = p.runs[0].font; f.size = Pt(sz + 1); f.bold = bold; f.name = 'Calibri'; f.color.rgb = col
    ep = p._p.find(qn('a:endParaRPr'))
    if ep is None: ep = etree.SubElement(p._p, qn('a:endParaRPr'))
    ep.set('lang', 'en-US'); ep.set('sz', str(int((sz + 1) * 100)))
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ('a:lnL', 'a:lnR', 'a:lnT', 'a:lnB'):
        ln = etree.SubElement(tcPr, qn(tag), w='9525' if (tag == 'a:lnB' and bot) else '0')
        if tag == 'a:lnB' and bot:
            sf = etree.SubElement(ln, qn('a:solidFill')); etree.SubElement(sf, qn('a:srgbClr'), val='BFBFBF')
        else:
            etree.SubElement(ln, qn('a:noFill'))
    if fill is None: cell.fill.background()
    else: cell.fill.solid(); cell.fill.fore_color.rgb = fill
    for f2 in [x for x in tcPr if x.tag in (qn('a:solidFill'), qn('a:noFill'))]:
        tcPr.remove(f2); tcPr.append(f2)
put(0, 0, 'Keni vs Ramayapatnam Phase 1 – asset economics (steady state, FY32E prices)', True, WHITE, NAVY, PP_ALIGN.LEFT)
put(0, 1, 'Keni', True, WHITE, NAVY, PP_ALIGN.CENTER); put(0, 2, 'Ramayapatnam Ph 1', True, WHITE, NAVY, PP_ALIGN.CENTER)
for c in range(3): put(1, c, 'Rs. mn unless stated' if c == 0 else '', True, fill=LIGHT, al=PP_ALIGN.LEFT, sz=8.5)
for i, (lab, k, r, b, tall) in enumerate(ROWS):
    row = i + 2; al = PP_ALIGN.CENTER
    put(row, 0, lab, b, fill=LIGHT, al=PP_ALIGN.LEFT, bot=True, sz=8.5)
    put(row, 1, k, b, al=al, bot=True, sz=8.5); put(row, 2, r, b, al=al, bot=True, sz=8.5)
fr = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(X), Inches(Y), Inches(W), Inches(sum(heights)))
fr.name = 'Table frame'; fr.fill.background(); fr.shadow.inherit = False; fr.line.color.rgb = NAVY; fr.line.width = Pt(0.75)
bx = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(X + widths[0] + widths[1] + 0.02), Inches(Y + 0.02), Inches(widths[2] - 0.04), Inches(sum(heights) - 0.04))
bx.name = 'Ramayapatnam highlight'; bx.fill.background(); bx.shadow.inherit = False
bx.line.color.rgb = RED; bx.line.width = Pt(1.75); bx.line.dash_style = MSO_LINE.DASH
# three paired charts
CH = [('Capital per tonne of capacity (Rs)', 1373, 1971, '#,##0'), ('EBITDA per tonne (Rs)', 390, 292, '#,##0'), ('Post-tax ROCE', 0.126, 0.049, '0.0%')]
for i, (ttl, k, r, fmt) in enumerate(CH):
    cd = CategoryChartData(); cd.categories = ['Keni', 'Ramayapatnam']; cd.add_series(ttl, (k, r), number_format=fmt)
    g = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(6.7 + i * 2.02), Inches(1.85), Inches(1.98), Inches(2.45), cd)
    g.name = f'Chart {ttl}'; ch = g.chart; ch.has_legend = False; ch.has_title = True
    ch.chart_title.text_frame.text = ttl
    tf = ch.chart_title.text_frame.paragraphs[0].runs[0].font; tf.size = Pt(9); tf.bold = True; tf.color.rgb = NAVY
    ch.font.size = Pt(8); ch.font.name = 'Calibri'
    pl = ch.plots[0]; pl.gap_width = 60; pl.vary_by_categories = False; pl.has_data_labels = True
    dl = pl.data_labels; dl.number_format = fmt; dl.number_format_is_linked = False
    dl.position = XL_LABEL_POSITION.OUTSIDE_END; dl.font.size = Pt(9); dl.font.bold = True
    for j, col in enumerate((GREY, RED)):
        pt = pl.series[0].points[j]; pt.format.fill.solid(); pt.format.fill.fore_color.rgb = col
    va = ch.value_axis; va.visible = False; va.has_major_gridlines = False; va.minimum_scale = 0; va.maximum_scale = max(k, r) * 1.25
    ca = ch.category_axis; ca.tick_labels.font.size = Pt(8); ca.format.line.color.rgb = RGBColor(0xBF, 0xBF, 0xBF)
prs.save(sys.argv[1]); print('table7 ok')
