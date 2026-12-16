"""Slide 4 stacked charts: earlier estimate (solid) + Ramayapatnam (shaded)."""
import sys
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.enum.dml import MSO_PATTERN
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
def _sl(prs, n):
    # source slide file -> position in deck (python-pptx renames parts on save)
    return prs.slides[{2: 1, 8: 4, 7: 6, 9: 8, 4: 9, 5: 10, 6: 11, 10: 12}[n] + 3]
prs = Presentation(sys.argv[1]); s = _sl(prs,4)
RED, BLUE = RGBColor(0xCD, 0x19, 0x1A), RGBColor(0x33, 0x66, 0x99)
C = [  # name, x, y, old FY29, old FY30, ram FY30, unit, fmt
 ('Capacity', 0.25, 1.80, 311.9, 371.9, 34.0, 'MTPA'),
 ('Volume', 6.66, 1.80, 195.2, 228.2, 18.7, 'MT'),
 ('Revenue', 0.25, 4.77, 128.2, 164.0, 10.3, 'Rs bn'),
 ('EBITDA', 6.66, 4.77, 57.8, 71.9, 5.1, 'Rs bn'),
]
for name, x, y, o29, o30, r30, unit in C:
    cd = CategoryChartData()
    cd.categories = ['FY30E previous estimate', 'FY30E new estimate']
    cd.add_series('Previous estimate', (o30, o30), number_format='#,##0.0')
    cd.add_series('Ramayapatnam', (0, r30), number_format='#,##0.0')
    cd.add_series('lbl', (0, (o30 + r30) * 0.07), number_format='#,##0.0')
    gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_STACKED, Inches(x), Inches(y), Inches(4.3), Inches(2.3), cd)
    gf.name = f'{name} chart'
    ch = gf.chart; ch.has_title = True
    ch.chart_title.text_frame.text = f'FY30E {name if name == "EBITDA" else name.lower()} ({unit}): previous vs new estimate'
    tf = ch.chart_title.text_frame.paragraphs[0].runs[0].font; tf.size = Pt(9); tf.bold = True; tf.color.rgb = BLUE
    ch.font.size = Pt(8); ch.font.name = 'Calibri'
    ch.has_legend = True; ch.legend.position = XL_LEGEND_POSITION.BOTTOM; ch.legend.include_in_layout = False; ch.legend.font.size = Pt(8)
    pl = ch.plots[0]; pl.gap_width = 110; pl.overlap = 100
    s1, s2, s3 = pl.series
    s3.format.fill.background(); s3.format.line.fill.background()
    s1.format.fill.solid(); s1.format.fill.fore_color.rgb = BLUE
    s1.data_labels.show_value = True; s1.data_labels.number_format = '#,##0.0'; s1.data_labels.number_format_is_linked = False
    s1.data_labels.position = XL_LABEL_POSITION.INSIDE_END; s1.data_labels.font.size = Pt(9); s1.data_labels.font.bold = True
    s1.data_labels.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    f = s2.format.fill; f.patterned(); f.pattern = MSO_PATTERN.WIDE_UPWARD_DIAGONAL
    f.fore_color.rgb = RED; f.back_color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    s2.format.line.color.rgb = RED; s2.format.line.width = Pt(1)
    tfp = s3.points[1].data_label; tfp.has_text_frame = True; tfp.text_frame.text = f'{o30 + r30:,.1f} (+{r30:,.1f})'
    tfp.position = XL_LABEL_POSITION.INSIDE_BASE
    r = tfp.text_frame.paragraphs[0].runs[0].font; r.size = Pt(9); r.bold = True; r.color.rgb = RED
    from lxml import etree
    lg = ch.legend._element
    le = etree.SubElement(lg, '{http://schemas.openxmlformats.org/drawingml/2006/chart}legendEntry')
    etree.SubElement(le, '{http://schemas.openxmlformats.org/drawingml/2006/chart}idx').set('val', '2')
    etree.SubElement(le, '{http://schemas.openxmlformats.org/drawingml/2006/chart}delete').set('val', '1')
    lg.remove(le); lg.find('{http://schemas.openxmlformats.org/drawingml/2006/chart}legendPos').addnext(le)
    va = ch.value_axis; va.visible = False; va.has_major_gridlines = False; va.minimum_scale = 0; va.maximum_scale = (o30 + r30) * 1.08
    ca = ch.category_axis; ca.tick_labels.font.size = Pt(8); ca.format.line.color.rgb = RGBColor(0xBF, 0xBF, 0xBF)
prs.save(sys.argv[1]); print('charts4 ok')
