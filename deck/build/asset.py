"""Slide 4: Ramayapatnam at a glance – state-built status, the deal, JSW's plan, cargo. Pictorial, 4 panels."""
import sys
hdr = open(sys.path[0] + '/table10.py').read().split('# ================= SLIDE A')[0]
hdr = hdr.replace("s = _sl(prs, 10); SA = s; SB = prs.slides[16]", "s = prs.slides[3]")
exec(hdr)
from pptx.enum.chart import XL_LEGEND_POSITION
R_ = wb['Ramayapatnam']
DARK = RGBColor(0x1F, 0x38, 0x64); GREY = RGBColor(0xD9, 0xD9, 0xD9); MID = RGBColor(0x8E, 0xB4, 0xE3); TXT = RGBColor(0x26, 0x26, 0x26)

def box(x, y, w, h, fill=None, line=None, name='box', shape=MSO_SHAPE.RECTANGLE, lw=0.75):
    b = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h)); b.name = name; b.shadow.inherit = False
    if fill is None: b.fill.background()
    else: b.fill.solid(); b.fill.fore_color.rgb = fill
    if line is None: b.line.fill.background()
    else: b.line.color.rgb = line; b.line.width = Pt(lw)
    return b

def text(x, y, w, h, paras, name='text', anchor=MSO_ANCHOR.TOP, shp=None, al=PP_ALIGN.LEFT):
    """paras: list of paragraphs; each a list of (text, size, bold, colour) runs, or a tuple ('bullet', runs)."""
    t = shp or s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    t.name = name; tf = t.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.03); tf.margin_top = tf.margin_bottom = Inches(0.01)
    for i, para in enumerate(paras):
        bullet = isinstance(para, tuple) and para[0] == 'bullet'
        runs = para[1] if bullet else para
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); p.alignment = al
        if bullet:
            pPr = p._p.get_or_add_pPr(); pPr.set('marL', '128016'); pPr.set('indent', '-128016')
            etree.SubElement(pPr, qn('a:buChar')).set('char', '•'); p.space_before = Pt(2)
        for (tx, sz, b, col) in runs:
            r = p.add_run(); r.text = tx; f = r.font; f.size = Pt(sz); f.bold = b; f.color.rgb = col; f.name = 'Calibri'
    return t

def donut(x, y, d, vals, cols, name, hole=62):
    cd = CategoryChartData(); cd.categories = [str(i) for i in range(len(vals))]; cd.add_series('s', vals)
    gf = s.shapes.add_chart(XL_CHART_TYPE.DOUGHNUT, Inches(x), Inches(y), Inches(d), Inches(d), cd); gf.name = name
    c = gf.chart; c.has_legend = False; c.has_title = False
    pl = c.plots[0]
    for i, col in enumerate(cols):
        pt = pl.series[0].points[i]; pt.format.fill.solid(); pt.format.fill.fore_color.rgb = col; pt.format.line.color.rgb = WHITE
    hs = pl._element.find(qn('c:holeSize'))
    if hs is None: hs = etree.SubElement(pl._element, qn('c:holeSize'))
    hs.set('val', str(hole))
    return gf

def column(x, y, w, h, cats, vals, name, cols, labels, maxv):
    cd = CategoryChartData(); cd.categories = cats; cd.add_series('v', vals)
    gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(x), Inches(y), Inches(w), Inches(h), cd); gf.name = name
    c = gf.chart; c.has_legend = False; c.has_title = False; c.font.size = Pt(8.5); c.font.name = 'Calibri'
    pl = c.plots[0]; pl.gap_width = 55
    for i, col in enumerate(cols):
        pt = pl.series[0].points[i]; pt.format.fill.solid(); pt.format.fill.fore_color.rgb = col
        dl = pt.data_label; dl.has_text_frame = True; dl.text_frame.text = labels[i]; dl.position = XL_LABEL_POSITION.OUTSIDE_END
        f = dl.text_frame.paragraphs[0].runs[0].font; f.size = Pt(9); f.bold = True; f.color.rgb = TXT
    va = c.value_axis; va.visible = False; va.has_major_gridlines = False; va.minimum_scale = 0; va.maximum_scale = maxv
    ca = c.category_axis; ca.tick_labels.font.size = Pt(8.5); ca.format.line.color.rgb = RGBColor(0xBF, 0xBF, 0xBF)
    return gf

Y0, H0 = 1.33, 5.42
GAP = 0.15; PW = (12.66 - 3 * GAP) / 4
PX = [0.17 + i * (PW + GAP) for i in range(4)]
TITLES = ['1. Today: ~81% built by the state', '2. The deal: JSW 88%, APMB 12%', "3. JSW's plan: Rs 75 bn to COD, then Phase II", '4. Cargo: captive coal + refinery + hinterland']

# ===================== Panel 1: construction status
x, y, w, h = panel(PX[0], Y0, PW, H0, TITLES[0], 'P1')
donut(x - 0.05, y + 0.02, 1.35, [80.55, 19.45], [NAVY, GREY], 'P1 donut')
text(x - 0.05, y + 0.47, 1.35, 0.45, [[('80.6%', 15, True, NAVY)], [('physical progress', 7.5, False, TXT)]], 'P1 donut label', al=PP_ALIGN.CENTER)
text(x + 1.3, y + 0.05, w - 1.3, 1.3, [
    [('Owner: ', 8.5, True, NAVY), ('APMB via RPDCL (landlord model)', 8.5, False, TXT)],
    [('EPC: ', 8.5, True, NAVY), ('Navayuga Engg. + Aurobindo Realty JV; Rs 2,635 cr contract (Jul-21)', 8.5, False, TXT)],
    [('PMC: ', 8.5, True, NAVY), ('AECOM + URS Scott Wilson', 8.5, False, TXT)],
    [('Works began: ', 8.5, True, NAVY), ('Jun-22', 8.5, False, TXT)]], 'P1 facts')
text(x, y + 1.45, w, 0.22, [[('Progress by work package (Jul-26)', 9, True, NAVY)]], 'P1 bars title')
BARS = [('Breakwater', 97.98), ('Berths', 95.35), ('Road to NH-16 (5.5 km)', 95.0), ('Dredging', 68.73), ('Rail to Tettu (7.4 km)', 30.0)]
by = y + 1.72; LW, TW = 1.25, w - 1.25 - 0.45
for i, (lab, pct) in enumerate(BARS):
    yy = by + i * 0.36
    text(x, yy, LW, 0.22, [[(lab, 8.5, False, TXT)]], f'P1 bar label {i}', anchor=MSO_ANCHOR.MIDDLE)
    box(x + LW, yy + 0.04, TW, 0.15, GREY, None, f'P1 track {i}')
    box(x + LW, yy + 0.04, TW * pct / 100, 0.15, NAVY if pct >= 60 else RED, None, f'P1 fill {i}')
    text(x + LW + TW + 0.02, yy, 0.43, 0.22, [[(f'{pct:.0f}%', 8.5, True, NAVY if pct >= 60 else RED)]], f'P1 bar pct {i}', anchor=MSO_ANCHOR.MIDDLE)
fy = by + 5 * 0.36 + 0.12
box(x, fy, w, y + h - fy - 0.03, LIGHT, None, 'P1 cost box')
text(x + 0.03, fy + 0.03, w - 0.06, y + h - fy - 0.09, [
    [('Cost and timeline', 9, True, NAVY)],
    ('bullet', [('Phase I cost: ', 8.5, True, TXT), ('Rs 4,923 cr revised (Feb-24), up from Rs 3,736 cr in the 2020 DPR', 8.5, False, TXT)]),
    ('bullet', [('Deadline: ', 8.5, True, TXT), ('extended twice, now 30-Dec-26 (was Jun-25)', 8.5, False, TXT)]),
    ('bullet', [('Land: ', 8.5, True, TXT), ('95.5% of 851 acres of Phase I land acquired; resettlement of 675 families handled by the state', 8.5, False, TXT)])], 'P1 cost text')

# ===================== Panel 2: the deal
x, y, w, h = panel(PX[1], Y0, PW, H0, TITLES[1], 'P2')
donut(x + (w - 1.5) / 2, y + 0.02, 1.5, [88, 12], [NAVY, RED], 'P2 donut', hole=58)
text(x + (w - 1.5) / 2, y + 0.62, 1.5, 0.3, [[('Port SPV', 9, True, NAVY)]], 'P2 donut label', al=PP_ALIGN.CENTER)
text(x, y + 0.2, 0.75, 0.6, [[('JSW Infra', 8.5, True, NAVY)], [('88%: all capex', 8, False, TXT)], [('and operations', 8, False, TXT)]], 'P2 JSW lab')
text(x + w - 0.8, y + 0.2, 0.8, 0.6, [[('APMB', 8.5, True, RED)], [('12% non-', 8, False, TXT)], [('dilutable, no cash', 8, False, TXT)]], 'P2 APMB lab', al=PP_ALIGN.RIGHT)
TILES = [('10.08%', 'revenue share of gross revenue, from COD'), ('Rs 15 bn', 'upfront premium: 50% on CPs, 50% at COD'),
         ('30 + 20 yrs', 'DBFOT concession, extendable'), ('8-Dec-26', 'Letter of Award from APMB')]
ty = y + 1.62; TWd = (w - 0.1) / 2; THt = 0.78
for i, (big, small) in enumerate(TILES):
    tx_ = x + (i % 2) * (TWd + 0.1); ty_ = ty + (i // 2) * (THt + 0.08)
    b = box(tx_, ty_, TWd, THt, LIGHT, None, f'P2 tile {i}')
    text(tx_, ty_ + 0.04, TWd, THt - 0.06, [[(big, 14, True, NAVY)], [(small, 8, False, TXT)]], f'P2 tile text {i}', al=PP_ALIGN.CENTER)
by = ty + 2 * (THt + 0.08) + 0.05
text(x, by, w, 0.22, [[('Bids on revenue share (only variable)*', 9, True, NAVY)]], 'P2 bids title')
BIDS = [('JSW Infrastructure', 10.08, NAVY), ('Bothra–Kakinada Seaports', 5.51, MID), ('Vishwa Samudra Engg.', 4.50, MID)]
for i, (lab, pct, col) in enumerate(BIDS):
    yy = by + 0.26 + i * 0.3
    text(x, yy, 1.4, 0.22, [[(lab, 8.5, i == 0, TXT)]], f'P2 bid label {i}', anchor=MSO_ANCHOR.MIDDLE)
    bw = (w - 1.4 - 0.5) * pct / 10.08
    box(x + 1.4, yy + 0.04, bw, 0.15, col, None, f'P2 bid bar {i}')
    text(x + 1.4 + bw + 0.03, yy, 0.5, 0.22, [[(f'{pct:.2f}%', 8.5, True, col if i == 0 else TXT)]], f'P2 bid pct {i}', anchor=MSO_ANCHOR.MIDDLE)
text(x, by + 1.2, w, y + h - by - 1.2, [[('JSW bid 1.8x the runner-up; fixed terms (premium, 12% stake, tenure) set by APMB', 8, False, TXT)]], 'P2 note')

# ===================== Panel 3: JSW's plan
x, y, w, h = panel(PX[2], Y0, PW, H0, TITLES[2], 'P3')
spend = [R_.cell(223, c).value / 1000 for c in (16, 17, 18)]          # FY27E-FY29E total spend
ph2 = sum(R_.cell(242, c).value or 0 for c in range(16, 22)) / 1000   # Phase II spend
STEPS = [('Dec-26', 'Letter of Award', ''),
         ('FY27E', f'Rs {spend[0]:.1f} bn', 'first half of premium, on conditions precedent'),
         ('FY28–29E', f'Rs {spend[1] + spend[2]:.1f} bn', 'Rs 52 bn equipment capex + Rs 8 bn GST + second half of premium'),
         ('Mar-29E', 'COD: 34 MTPA', 'mechanised berths, covered coal sheds'),
         ('FY31–32E', f'Phase II: Rs {ph2:.0f} bn', 'next 34 MTPA on the same breakwater and channel')]
sy = y + 0.05; SH = 0.5
for i, (when, what, why) in enumerate(STEPS):
    yy = sy + i * SH
    cir = box(x + 0.02, yy + 0.06, 0.26, 0.26, NAVY if i < 4 else MID, None, f'P3 dot {i}', MSO_SHAPE.OVAL)
    text(0, 0, 0, 0, [[(str(i + 1), 8.5, True, WHITE)]], f'P3 dot num {i}', anchor=MSO_ANCHOR.MIDDLE, shp=cir, al=PP_ALIGN.CENTER)
    if i < len(STEPS) - 1:
        ln = s.shapes.add_connector(1, Inches(x + 0.15), Inches(yy + 0.32), Inches(x + 0.15), Inches(yy + SH + 0.06)); ln.line.color.rgb = NAVY; ln.line.width = Pt(1)
    text(x + 0.34, yy, w - 0.34, SH, [[(when + ': ', 8.5, True, NAVY), (what, 8.5, True, TXT)], [(why, 8, False, TXT)]], f'P3 step {i}')
cy = sy + len(STEPS) * SH + 0.08
text(x, cy, w, 0.22, [[('Capacity path (MTPA)', 9, True, NAVY)]], 'P3 cap title')
column(x - 0.05, cy + 0.18, w + 0.1, y + h - cy - 0.2, ['FY29E\nPhase I', 'FY33E\nPhase II', 'Master\nplan'], [34, 68, 138.5],
       'P3 capacity', [NAVY, MID, GREY], ['34', '68', '138.5'], 165)

# ===================== Panel 4: cargo split, captive and third-party potential
TITLES3 = '4. Cargo: ~50% captive, ~50% third party'
x, y, w, h = panel(PX[3], Y0, PW, H0, TITLES3, 'P4')
A_ = wb['Assumptions']
vol32 = R_['U209'].value                                   # FY32E volume, MT
coke, therm, oth, tp = (R_[c].value for c in ('N207', 'N208', 'N209', 'N210'))
cap_share = 1 - tp
vij_cc = A_['G1683'].value                                 # Vijayanagar coking coal need, FY30E (MT)
cd = CategoryChartData(); cd.categories = ['Captive', 'Thermal', 'Other']
cd.add_series('mix', [cap_share, therm, oth])
gf = s.shapes.add_chart(XL_CHART_TYPE.PIE, Inches(x - 0.05), Inches(y + 0.02), Inches(1.45), Inches(1.45), cd); gf.name = 'P4 pie'
c = gf.chart; c.has_legend = False; c.has_title = False
for i, col in enumerate([NAVY, MID, GREY]):
    pt = c.plots[0].series[0].points[i]; pt.format.fill.solid(); pt.format.fill.fore_color.rgb = col; pt.format.line.color.rgb = WHITE
    dl = pt.data_label; dl.has_text_frame = True; dl.text_frame.text = f'{[cap_share, therm, oth][i]:.0%}'; dl.position = XL_LABEL_POSITION.CENTER
    f = dl.text_frame.paragraphs[0].runs[0].font; f.size = Pt(9); f.bold = True; f.color.rgb = WHITE if i == 0 else TXT
LEG = [(NAVY, 'Captive: coking coal', f'~{vol32 * cap_share:.0f} MT'),
       (MID, '3rd party: thermal coal', f'~{vol32 * therm:.1f} MT'),
       (GREY, '3rd party: other bulk', f'~{vol32 * oth:.1f} MT')]
text(x + 1.42, y + 0.02, w - 1.42, 0.3, [[(f'FY32E est.: {vol32:.1f} MT', 9, True, NAVY)]], 'P4 pie title')
for i, (col, lab, val) in enumerate(LEG):
    yy = y + 0.36 + i * 0.36
    box(x + 1.45, yy + 0.05, 0.13, 0.13, col, None, f'P4 key {i}')
    text(x + 1.62, yy, w - 1.62, 0.36, [[(lab, 8, False, TXT)], [(val, 8, True, TXT)]], f'P4 key text {i}')
# captive box
cy = y + 1.52
box(x, cy, w, 0.86, LIGHT, None, 'P4 captive box')
text(x + 0.03, cy + 0.02, w - 0.06, 0.82, [
    [('Captive: JSW Steel Vijayanagar coking coal', 8.5, True, NAVY)],
    ('bullet', [('10–11 MTPA ', 8, True, TXT), ('now imported via Krishnapatnam (~90 km south); earlier earmarked for Keni', 8, False, TXT)]),
    ('bullet', [('+5 MTPA ', 8, True, TXT), ('as Vijayanagar expands in 2–2.5 yrs; group share rises above 50% in Phase II', 8, False, TXT)])], 'P4 captive text')
# third-party potential
ty = cy + 0.92
text(x, ty, w, 0.2, [[('Third party: hinterland bulk + refinery', 8.5, True, NAVY)]], 'P4 tp title')
TP = [('Thermal coal for gencos', 'SEIL (2,640 MW), Simhapuri (600 MW), Meenakshi (1,000 MW), APGENCO SDSTPS (2,400 MW)', '~5.4 MT imports (FY26)'),
      ('Krishnapatnam pool', 'same hinterland; its coal customers are the first target', '59 MT handled (FY26)'),
      ('Cement, granite, agri', 'Guntur/Kurnool cement (Shree, UltraTech, Ramco, Chettinad); Chimakurthy granite; agri products', 'bulk exports'),
      ('BPCL refinery (liquid)', '9 MMTPA crude from ~FY32; BPCL builds its own berth, JSW earns pilotage and towage', 'Rs 80–100/t, zero capex')]
ry = ty + 0.22; RH = (y + h - ry - 0.05) / len(TP)
for i, (seg, who, vol) in enumerate(TP):
    yy = ry + i * RH
    if i: 
        ln = s.shapes.add_connector(1, Inches(x), Inches(yy - 0.01), Inches(x + w), Inches(yy - 0.01)); ln.line.color.rgb = GREY; ln.line.width = Pt(0.5)
    text(x, yy, w, RH, [[(seg + ': ', 8, True, RED if i == 3 else NAVY), (vol, 8, True, TXT)], [(who, 7.5, False, TXT)]], f'P4 tp {i}')
prs.save(sys.argv[1]); print('asset ok')
