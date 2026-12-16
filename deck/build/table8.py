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
GREY_D = RGBColor(0x59, 0x59, 0x59)
def _sl(prs, n):
    # source slide file -> position in deck (python-pptx renames parts on save)
    return prs.slides[{2: 1, 8: 4, 7: 6, 9: 8, 4: 9, 5: 10, 6: 11, 10: 12}[n] + 3]
prs = Presentation(sys.argv[1]); s = _sl(prs,8)
ROWS = [  # label, ram, kp, edge, section
 ('Scale and capability', '', '', '', 'sec'),
 ('Capacity, MTPA (FY30E)', '34', '87', 'K', ''),
 ('Master-plan capacity, MTPA', '138.5', '300', 'K', ''),
 ('Draft; largest vessel', '16 m; 80k DWT (Ph I)', '18.5 m; 200k DWT capesize', 'K', 'tall'),
 ('Rail link', '7.4 km to Tettu; under construction', '26 km double line to Venkatachalam; operational', 'K', 'tall'),
 ('Commercial terms', '', '', '', 'sec'),
 ('Revenue share to the state', '10.08%', '~2.7%', 'K', ''),
 ('State equity', '12%', 'Nil', 'K', ''),
 ('Realisation, Rs/t (FY30E)', '550', '485', 'K', ''),
 ('Cargo', '', '', '', 'sec'),
 ('Volume, MT (FY30E)', '18.7', '79.7', '–', ''),
 ('Utilisation', '55% (FY30E)', '98% (FY26); 92% (FY30E)', 'R', 'tall'),
 ('Anchor cargo', 'JSW group coal (~50% of volumes)', 'Third-party coal (~77% of volumes)', 'Even', 'tall'),
 ('Returns', '', '', '', 'sec'),
 ('EBITDA margin (FY30E)', '50%', '62%', 'K', ''),
 ('EBITDA per tonne, Rs (FY30E)', '275', '301', 'K', ''),
 ('Capital per MTPA, Rs bn', '2.0', '1.5 book; 2.1 Adani purchase', 'Even', 'tall'),
 ('EBITDA / capital', '11.1% (steady state)', '16.8% book; 13.7% on purchase', 'K', 'tall'),
]
X, Y, W = 0.17, 1.36, 6.25
widths = [1.75, 1.6, 1.85, 1.05]
heights = [0.42] + [0.34 if r[4] == 'tall' else (0.235 if r[4] == 'sec' else 0.255) for r in ROWS]
gf = s.shapes.add_table(len(heights), 4, Inches(X), Inches(Y), Inches(W), Inches(sum(heights)))
gf.name = 'Ramayapatnam vs Krishnapatnam table'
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
put(0, 0, 'Ramayapatnam vs Krishnapatnam', True, WHITE, NAVY, PP_ALIGN.LEFT)
put(0, 1, 'Ramayapatnam (JSW)', True, WHITE, NAVY, PP_ALIGN.CENTER); put(0, 2, 'Krishnapatnam (Adani)', True, WHITE, NAVY, PP_ALIGN.CENTER)
put(0, 3, 'Edge', True, WHITE, NAVY, PP_ALIGN.CENTER)
EDGE = {'K': ('Krishnapatnam', GREY_D), 'R': ('Ramayapatnam', RED), 'Even': ('Even', BLACK), '–': ('–', BLACK)}
for i, (lab, r, k, e, kind) in enumerate(ROWS):
    row = i + 1
    if kind == 'sec':
        for c in range(4): put(row, c, lab if c == 0 else '', True, NAVY, LIGHT, PP_ALIGN.LEFT, sz=8.5)
        continue
    put(row, 0, lab, False, fill=None, al=PP_ALIGN.LEFT, bot=True, sz=8)
    put(row, 1, r, False, al=PP_ALIGN.CENTER, bot=True, sz=8); put(row, 2, k, False, al=PP_ALIGN.CENTER, bot=True, sz=8)
    et, ec = EDGE[e]; put(row, 3, et, True, ec, al=PP_ALIGN.CENTER, bot=True, sz=8)
fr = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(X), Inches(Y), Inches(W), Inches(sum(heights)))
fr.name = 'Table frame'; fr.fill.background(); fr.shadow.inherit = False; fr.line.color.rgb = NAVY; fr.line.width = Pt(0.75)
bx = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(X + widths[0] + 0.02), Inches(Y + 0.02), Inches(widths[1] - 0.04), Inches(sum(heights) - 0.04))
bx.name = 'Ramayapatnam highlight'; bx.fill.background(); bx.shadow.inherit = False
bx.line.color.rgb = RED; bx.line.width = Pt(1.75); bx.line.dash_style = MSO_LINE.DASH
# three paired charts
CH = [('Realisation (Rs/t)', 550, 485, '#,##0'), ('EBITDA per tonne (Rs)', 275, 301, '#,##0'), ('Royalty to state (Rs/t)', 55, 13, '#,##0')]
for i, (ttl, k, r, fmt) in enumerate(CH):
    cd = CategoryChartData(); cd.categories = ['Ramayapatnam', 'Krishnapatnam']; cd.add_series(ttl, (k, r), number_format=fmt)
    g = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(6.7 + i * 2.02), Inches(1.85), Inches(1.98), Inches(2.45), cd)
    g.name = f'Chart {ttl}'; ch = g.chart; ch.has_legend = False; ch.has_title = True
    ch.chart_title.text_frame.text = ttl
    tf = ch.chart_title.text_frame.paragraphs[0].runs[0].font; tf.size = Pt(9); tf.bold = True; tf.color.rgb = NAVY
    ch.font.size = Pt(8); ch.font.name = 'Calibri'
    pl = ch.plots[0]; pl.gap_width = 60; pl.vary_by_categories = False; pl.has_data_labels = True
    dl = pl.data_labels; dl.number_format = fmt; dl.number_format_is_linked = False
    dl.position = XL_LABEL_POSITION.OUTSIDE_END; dl.font.size = Pt(9); dl.font.bold = True
    for j, col in enumerate((RED, GREY)):
        pt = pl.series[0].points[j]; pt.format.fill.solid(); pt.format.fill.fore_color.rgb = col
    va = ch.value_axis; va.visible = False; va.has_major_gridlines = False; va.minimum_scale = 0; va.maximum_scale = max(k, r) * 1.25
    ca = ch.category_axis; ca.tick_labels.font.size = Pt(8); ca.format.line.color.rgb = RGBColor(0xBF, 0xBF, 0xBF)
prs.save(sys.argv[1]); print('table8 ok')
