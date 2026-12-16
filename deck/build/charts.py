"""Add native charts to the zipped deck with python-pptx (post-process)."""
import sys
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
def _sl(prs, n):
    # source slide file -> position in deck (python-pptx renames parts on save)
    return prs.slides[{2: 1, 8: 4, 7: 6, 9: 8, 4: 9, 5: 10, 6: 11, 10: 12}[n] + 3]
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

# ---- BR: what JSW pays and when (from model) ----
import openpyxl
_m = openpyxl.load_workbook('/root/.claude/uploads/2c0b58ce-5fd3-51e5-88c1-06a103f7e73a/0888876d-JSW_Infra_2.xlsx', data_only=True, read_only=True)['Ramayapatnam']
_r = lambda row: [(_m.cell(row, c).value or 0) / 1000 for c in range(16, 20)]   # P..S = FY27E..FY30E, Rs bn
prem, capex, gst = _r(220), _r(218), _r(222)
rshare = [x * 0.1008 for x in _r(16)]
prs = Presentation(sys.argv[1]); s2 = _sl(prs,2)
cd = CategoryChartData()
cd.categories = ['FY27E', 'FY28E', 'FY29E', 'FY30E']
for nm, vals in (('Upfront premium', prem), ('Capex (ex-GST)', capex), ('GST (recoverable)', gst), ('Revenue share', rshare)):
    cd.add_series(nm, vals, number_format='0.0')
from pptx.enum.chart import XL_LEGEND_POSITION
gf = s2.shapes.add_chart(XL_CHART_TYPE.COLUMN_STACKED, Inches(6.64), Inches(4.88), Inches(3.3), Inches(1.6), cd)
gf.name = 'Payment schedule chart'
ch = gf.chart; ch.has_title = False; ch.has_legend = True
ch.legend.position = XL_LEGEND_POSITION.TOP; ch.legend.include_in_layout = False; ch.legend.font.size = Pt(7)
ch.font.size = Pt(8); ch.font.name = 'Calibri'
pl = ch.plots[0]; pl.gap_width = 55; pl.overlap = 100
for ser, col in zip(pl.series, ('CD191A', '336699', '8EB4E3', 'A6A6A6')):
    ser.format.fill.solid(); ser.format.fill.fore_color.rgb = RGBColor.from_string(col)
tot = [a + b + c + d for a, b, c, d in zip(prem, capex, gst, rshare)]
va = ch.value_axis; va.visible = False; va.has_major_gridlines = False; va.minimum_scale = 0; va.maximum_scale = max(tot) * 1.2
ca = ch.category_axis; ca.tick_labels.font.size = Pt(8); ca.format.line.color.rgb = RGBColor(0xBF, 0xBF, 0xBF)
# total labels above each column (on the top series' points)
top = pl.series[3]
for i, t in enumerate(tot):
    dl = top.points[i].data_label; dl.has_text_frame = True; dl.text_frame.text = f'{t:.1f}'
    dl.position = XL_LABEL_POSITION.INSIDE_BASE
    f = dl.text_frame.paragraphs[0].runs[0].font; f.size = Pt(9); f.bold = True; f.color.rgb = RGBColor(0, 0, 0)
prs.save(sys.argv[1]); print('chart BR ok')
