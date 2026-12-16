"""Slide 11: pre-deal (old model) vs post-deal (latest model), FY27E-FY32E: capacity, volumes, EBITDA, capex (Keni deferral), net debt."""
import sys
src = open(sys.path[0] + '/asset.py').read().split('Y0, H0 = 1.33, 5.42')[0]
src = src.replace('"s = prs.slides[3]"', '"s = prs.slides[10]"')
exec(src)
from pptx.enum.chart import XL_LEGEND_POSITION, XL_TICK_LABEL_POSITION
from pptx.enum.dml import MSO_LINE_DASH_STYLE
OLD = '/root/.claude/uploads/2c0b58ce-5fd3-51e5-88c1-06a103f7e73a/23690ef9-JSW_Infra_1.xlsx'
wo = openpyxl.load_workbook(OLD, data_only=True)
YRS = ['FY27E', 'FY28E', 'FY29E', 'FY30E']
def asum(w, r): return [w['Assumptions'].cell(r, c).value for c in range(13, 17)]          # M..P = FY27E..FY30E
def cons(w, r): return [w['Consol'].cell(r, c).value for c in range(16, 20)]               # P..S = FY27E..FY30E
from openpyxl.utils import column_index_from_string as CI
def capx(w, r): return [(w['Assumptions'].cell(r, c).value or 0) for c in range(CI('CU'), CI('CY'))]   # FY27..FY30
D = {}
for tag, w, keni_row in (('pre', wo, 1585), ('post', wb, 1634)):
    D[tag] = dict(cap=asum(w, 111), vol=asum(w, 27), ebitda=[x / 1000 for x in cons(w, 23)], capex=[x / 1000 for x in cons(w, 190)],
                  nd=[x / 1000 for x in cons(w, 233)], debt=[x / 1000 for x in cons(w, 78)], lev=cons(w, 231), keni=[x / 1000 for x in capx(w, keni_row)])
ram = [a / 1000 + b / 1000 for a, b in zip(capx(wb, 1641), capx(wb, 1642))]
GREYT = RGBColor(0x7F, 0x7F, 0x7F); GRN = RGBColor(0x00, 0x80, 0x3C)
# ---------------- table (left)
X0, Y0 = 0.17, 1.33
WID = [2.53] + [1.05] * 4
SECT = [('Capacity, MTPA', 'cap', 0), ('Volumes, MT', 'vol', 1), ('EBITDA, Rs bn', 'ebitda', 1), ('Capex, Rs bn', 'capex', 1),
        ('Net debt, Rs bn', 'nd', 1), ('Net debt / EBITDA, x', 'lev', 1)]
rows = []
for lab, k, d in SECT:
    rows += [('h', lab), ('pre', k, d), ('post', k, d), ('chg', k, d)]
    if k == 'capex':
        rows += [('kpre', 'keni', 1), ('kpost', 'keni', 1), ('ram', None, 1)]
H = [0.24, 0.24] + [round((6.75 - Y0 - 0.48) / len(rows), 3)] * len(rows)
tbl = table(X0, Y0, WID, H, 'PP table')
title_row(tbl, len(WID), 'Before vs after the Ramayapatnam deal (our estimates)', sz=10)
for c, h_ in enumerate(['Year ending March'] + YRS):
    put(tbl, 1, c, h_, True, WHITE, NAVY, L_ if c == 0 else C_, sz=8.5)
fmtv = lambda x, d, k: (f'{x:.1f}x' if k == 'lev' else fmt(x, d)) if x else '–'
for i, row in enumerate(rows):
    r = i + 2; kind = row[0]
    if kind == 'h':
        for c in range(len(WID)): put(tbl, r, c, row[1] if c == 0 else '', True, NAVY, LIGHT, L_, sz=8.5)
        continue
    _, k, d = row
    if kind in ('pre', 'post'):
        vals = D[kind][k]; lab = 'Before the deal' if kind == 'pre' else 'After the deal'
        cells = [fmtv(x, d, k) for x in vals]; col = GREYT if kind == 'pre' else BLACK; bold = kind == 'post'
    elif kind == 'chg':
        lab = 'Change'; vals = [b - a for a, b in zip(D['pre'][k], D['post'][k])]
        cells = [('+' if x > 0.05 else '') + (f'{x:.1f}x' if k == 'lev' else fmt(x, d)) if abs(x) > 0.05 else '–' for x in vals]
        col = None; bold = True
    elif kind in ('kpre', 'kpost'):
        lab = '  of which Keni, before' if kind == 'kpre' else '  of which Keni, after'
        cells = [fmtv(x, 1, '') for x in D['pre' if kind == 'kpre' else 'post']['keni']]; col = GREYT if kind == 'kpre' else BLACK; bold = False
    else:
        lab = '  of which Ramayapatnam (new)'; cells = [fmtv(x, 1, '') for x in ram]; col = RED; bold = False
    put(tbl, r, 0, lab, bold, col or BLACK, LIGHT if kind == 'chg' else None, L_, sz=8.5)
    for c, t_ in enumerate(cells):
        cc = col
        if kind == 'chg':
            v_ = vals[c]; good = (v_ > 0) if k in ('cap', 'vol', 'ebitda') else (v_ < 0)
            cc = BLACK if abs(v_) <= 0.05 else (GRN if good else RED)
        put(tbl, r, c + 1, t_, bold, cc, LIGHT if kind == 'chg' else None, PP_ALIGN.RIGHT, sz=8.5)
TX1 = X0 + sum(WID)
# ---------------- right: two charts + takeaways
RX = TX1 + 0.15; RW = 12.83 - RX
x, y, w, h = panel(RX, Y0, RW, 2.55, 'Total debt, Rs bn: higher and earlier after the deal', 'PC')
cd = CategoryChartData(); cd.categories = YRS
cd.add_series('Before the deal', [round(v, 1) for v in D['pre']['debt']])
cd.add_series('After the deal', [round(v, 1) for v in D['post']['debt']])
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(x), Inches(y), Inches(w), Inches(h), cd); gf.name = 'PC chart'
c = gf.chart; c.has_title = False; c.font.size = Pt(8); c.font.name = 'Calibri'
c.has_legend = True; c.legend.position = XL_LEGEND_POSITION.TOP; c.legend.include_in_layout = False; c.legend.font.size = Pt(8)
pl = c.plots[0]; pl.gap_width = 60; pl.overlap = 0
for sr, col in zip(pl.series, (RGBColor(0xBF, 0xBF, 0xBF), NAVY)):
    sr.format.fill.solid(); sr.format.fill.fore_color.rgb = col
pl.has_data_labels = True; dl = pl.data_labels; dl.number_format = '0'; dl.number_format_is_linked = False; dl.font.size = Pt(8); dl.position = XL_LABEL_POSITION.OUTSIDE_END
va = c.value_axis; va.visible = False; va.has_major_gridlines = False; va.minimum_scale = 0; va.maximum_scale = 250
c.category_axis.tick_labels.font.size = Pt(8); c.category_axis.format.line.color.rgb = RGBColor(0xBF, 0xBF, 0xBF)
y2 = Y0 + 2.65
x, y, w, h = panel(RX, y2, RW, 1.9, 'Net debt / EBITDA, x: peaks a year earlier at 2.5x', 'PL')
cd = CategoryChartData(); cd.categories = YRS
cd.add_series('Before the deal', [float(f'{v:.1f}') for v in D['pre']['lev']]); cd.add_series('After the deal', [float(f'{v:.1f}') for v in D['post']['lev']])
gf = s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(x), Inches(y), Inches(w), Inches(h), cd); gf.name = 'PL chart'
c = gf.chart; c.has_title = False; c.font.size = Pt(8); c.font.name = 'Calibri'
c.has_legend = True; c.legend.position = XL_LEGEND_POSITION.TOP; c.legend.include_in_layout = False; c.legend.font.size = Pt(8)
for sr, col in zip(c.plots[0].series, (RGBColor(0xA6, 0xA6, 0xA6), NAVY)):
    sr.format.line.color.rgb = col; sr.format.line.width = Pt(2); sr.smooth = False
    sr.marker.format.fill.solid(); sr.marker.format.fill.fore_color.rgb = col; sr.marker.format.line.color.rgb = col
for si, (sr, col) in enumerate(zip(c.plots[0].series, (GREYT, NAVY))):
    mine, other = D['post' if si else 'pre']['lev'], D['pre' if si else 'post']['lev']
    for i_ in range(4):
        dl_ = sr.points[i_].data_label; dl_.has_text_frame = True; dl_.text_frame.text = f'{mine[i_]:.1f}x'
        dl_.position = XL_LABEL_POSITION.ABOVE if mine[i_] >= other[i_] else XL_LABEL_POSITION.BELOW
        f_ = dl_.text_frame.paragraphs[0].runs[0].font; f_.size = Pt(7.5); f_.color.rgb = col; f_.bold = si == 1
va = c.value_axis; va.visible = False; va.has_major_gridlines = False; va.minimum_scale = 0; va.maximum_scale = 3.1
c.category_axis.tick_labels.font.size = Pt(8); c.category_axis.format.line.color.rgb = RGBColor(0xBF, 0xBF, 0xBF)
ty = y2 + 1.98; th = 6.78 - ty
box(RX, ty, RW, th, LIGHT, None, 'PP takeaway box')
dk30 = D['post']['ebitda'][3] - D['pre']['ebitda'][3]; dk32 = 0
kpre = sum(D['pre']['keni'][:3]); kpost = sum(D['post']['keni'][:3])
text(RX + 0.06, ty + 0.03, RW - 0.12, th - 0.06, [
  ('bullet', [('Keni deferred: ', 9, True, NAVY), (f'no Keni capex in FY27–29E (was Rs {kpre:.0f} bn); its Rs 39 bn now starts in FY30E, after Ramayapatnam is built', 9, False, TXT)]),
  ('bullet', [('More earnings sooner: ', 9, True, NAVY), (f'+34 MTPA, +{D["post"]["vol"][3] - D["pre"]["vol"][3]:.1f} MT and +Rs {dk30:.1f} bn EBITDA in FY30E', 9, False, TXT)]),
  ('bullet', [('More debt, earlier: ', 9, True, RED), (f'total debt of Rs {D["post"]["debt"][3]:.0f} bn by FY30E vs Rs {D["pre"]["debt"][3]:.0f} bn before (+Rs {D["post"]["debt"][3] - D["pre"]["debt"][3]:.0f} bn)', 9, False, TXT)]),
  ('bullet', [('Leverage peaks earlier: ', 9, True, RED), (f'net debt/EBITDA 2.5x in FY29E vs 2.1x in FY30E before', 9, False, TXT)])],
  'PP takeaway text', anchor=MSO_ANCHOR.MIDDLE)
prs.save(sys.argv[1]); print('prepost ok', kpre, kpost, dk30, dk32)
