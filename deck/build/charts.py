"""Add native charts to the zipped deck with python-pptx (post-process)."""
import sys
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
def _sl(prs, n):
    # source slide file -> position in deck (python-pptx renames parts on save)
    return prs.slides[{2: 1, 8: 3, 7: 4, 9: 5, 4: 6, 5: 7, 6: 8, 10: 9}[n] + 2]
prs = Presentation(sys.argv[1])
s2 = _sl(prs,2)
cd = CategoryChartData()
cd.categories = ['JSW Infrastructure', 'Bothra–Kakinada Seaports', 'Vishwa Samudra Engg.']
cd.add_series('Revenue share bid', (0.1008, 0.0551, 0.0450), number_format='0.00%')
gf = s2.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(6.64), Inches(1.98), Inches(3.3), Inches(1.5), cd)
gf.name = 'Bid chart'
ch = gf.chart
ch.has_legend = False; ch.has_title = False
ch.font.size = Pt(8); ch.font.name = 'Calibri'
pl = ch.plots[0]; pl.gap_width = 70; pl.vary_by_categories = False
pl.has_data_labels = True
dl = pl.data_labels; dl.number_format = '0.00%'; dl.number_format_is_linked = False
dl.position = XL_LABEL_POSITION.OUTSIDE_END; dl.font.size = Pt(9); dl.font.bold = True
ser = pl.series[0]
for i, col in enumerate(('336699', 'A6A6A6', 'A6A6A6')):
    pt = ser.points[i]; pt.format.fill.solid(); pt.format.fill.fore_color.rgb = RGBColor.from_string(col)
va = ch.value_axis; va.visible = False; va.has_major_gridlines = False; va.maximum_scale = 0.125; va.minimum_scale = 0
ca = ch.category_axis; ca.tick_labels.font.size = Pt(8); ca.format.line.color.rgb = RGBColor(0xBF, 0xBF, 0xBF)
ca.has_major_gridlines = False
prs.save(sys.argv[1]); print('charts ok')

# ---- BR: capex per MTPA vs Keni ----
prs = Presentation(sys.argv[1]); s2 = _sl(prs,2)
cd = CategoryChartData()
cd.categories = ['Ph-I (34)', 'Ph-II (+34)', 'Ph-I+II (68)', 'Keni (30)']
cd.add_series('Rs bn per MTPA', (67.0 / 34, 25.0 / 34, 92.0 / 68, 41.19 / 30), number_format='0.00')
gf = s2.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(6.64), Inches(4.9), Inches(3.3), Inches(1.5), cd)
gf.name = 'Capex per MTPA chart'
ch = gf.chart; ch.has_legend = False; ch.has_title = False
ch.font.size = Pt(8); ch.font.name = 'Calibri'
pl = ch.plots[0]; pl.gap_width = 60; pl.vary_by_categories = False; pl.has_data_labels = True
dl = pl.data_labels; dl.number_format = '0.00'; dl.number_format_is_linked = False
dl.position = XL_LABEL_POSITION.OUTSIDE_END; dl.font.size = Pt(9); dl.font.bold = True
for i, col in enumerate(('336699', '8EB4E3', '336699', 'A6A6A6')):
    pt = pl.series[0].points[i]; pt.format.fill.solid(); pt.format.fill.fore_color.rgb = RGBColor.from_string(col)
va = ch.value_axis; va.visible = False; va.has_major_gridlines = False; va.maximum_scale = 2.4; va.minimum_scale = 0
ca = ch.category_axis; ca.tick_labels.font.size = Pt(8); ca.format.line.color.rgb = RGBColor(0xBF, 0xBF, 0xBF)
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.dml import MSO_LINE
box = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.36), Inches(5.13), Inches(1.45), Inches(1.26))
box.name = 'Parity highlight'; box.adjustments[0] = 0.08
box.fill.background(); box.line.color.rgb = RGBColor(0xCD, 0x19, 0x1A); box.line.width = Pt(1.75); box.line.dash_style = MSO_LINE.DASH; box.shadow.inherit = False
prs.save(sys.argv[1]); print('chart BR ok')
