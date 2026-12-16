"""Slide 14: simplified SOTP cross-check (table left, per-share build-up chart right), from the model's SOTP sheet."""
import sys
hdr = open(sys.path[0] + '/table10.py').read().split('# ================= SLIDE A')[0]
hdr = hdr.replace("s = _sl(prs, 10); SA = s; SB = prs.slides[12]", "s = prs.slides[13]")
exec(hdr)
P = wb['SOTP']
v = lambda c: P[c].value
SH = v('C6')

# ---------- table
COLS = ['Asset', 'MTPA', 'Valuation basis', 'EBITDA (Rs bn)', 'EV (Rs bn)', 'Rs/share', '% of EV']
WID = [2.15, 0.6, 2.45, 0.95, 0.8, 0.72, 0.62]
def basis(r):
    m, yr, n = v(f'F{r}'), v(f'D{r}'), v(f'H{r}')
    t = f"{m:g}x {yr}, disc. {n} yr{'s' if n > 1 else ''}"
    if (v(f'K{r}') or 0) > 0: t += ', less capex'
    if (v(f'L{r}') or 1) < 1: t += f", {v(f'L{r}'):.0%} stake"
    return t
TOT_EV = v('M44')
def asset(lab, r):
    return ('a', lab, v(f'C{r}'), basis(r), v(f'E{r}'), v(f'M{r}'), v(f'N{r}'))
def group(lab, rows, bas):
    return ('a', lab, sum(v(f'C{r}') or 0 for r in rows), bas, sum(v(f'E{r}') for r in rows), sum(v(f'M{r}') for r in rows), sum(v(f'N{r}') for r in rows))
OTH = [15, 19, 20, 21, 22, 23, 24, 25, 27, 28, 31]
R = [('h', 'A. Operating ports and terminals')]
R += [asset(n, r) for n, r in (('Jaigarh', 16), ('Dharamtar', 17), ('Jatadhar', 29), ('Slurry pipeline (Ph-I)', 30), ('Goa (South West Port)', 18), ('Fujairah liquid storage', 26))]
R += [group('Standalone + 10 other terminals', OTH, '18x FY29E, disc. 1 yr')]
R += [('s', 'Total operating (A)', v('C32'), '', v('E32'), v('M32'), v('N32'))]
R += [('h', 'B. Growth projects')]
R += [asset(n, r) for n, r in (('Ramayapatnam Phase I', 37), ('Keni', 38), ('Oman', 36), ('Murbe', 35), ('Kolkata Container Terminal 2', 34))]
R += [('s', 'Total growth (B)', v('C39'), '', v('E39'), v('M39'), v('N39'))]
R += [('s', 'C. JSW Logistics', None, basis(41), v('E41'), v('M41'), v('N41'))]
R += [('t', 'Total enterprise value (A + B + C)', None, '', v('E44'), v('M44'), v('N44')),
      ('b', 'Less: net debt, FY28E', None, '', None, -v('M45'), -v('N45')),
      ('b', 'Less: minority interest, FY28E', None, '', None, -v('M46'), -v('N46')),
      ('t', 'SOTP equity value / value per share', None, '', None, v('M47'), v('N49')),
      ('u', f"Upside vs CMP of Rs {v('N50'):.0f}", None, '', None, None, v('N51'))]
X0, Y0 = 0.17, 1.33
H = [0.24, 0.24] + [round((6.72 - 1.33 - 0.48) / len(R), 3)] * len(R)
tbl = table(X0, Y0, WID, H, 'SOTP table')
title_row(tbl, len(WID), 'Sum of the parts at Mar-28 (FY28E end)', sz=10)
for c, h in enumerate(COLS):
    put(tbl, 1, c, h, True, WHITE, NAVY, L_ if c in (0, 2) else C_, sz=9)
for i, row in enumerate(R):
    r = i + 2; k = row[0]
    if k == 'h':
        for c in range(len(WID)): put(tbl, r, c, row[1] if c == 0 else '', True, NAVY, None, L_, sz=9)
        continue
    _, lab, cap, bas, eb, ev, ps = row
    bold = k in ('s', 't', 'u'); fill = LIGHT if k in ('s', 't') else None
    pct = '' if k in ('b', 'u') or ev is None or row[1].startswith('SOTP equity') else f'{ev / TOT_EV:.0%}'
    psv = f'{ps:.0%}' if k == 'u' else (fmt(ps, 1) if ps is not None else '')
    vals = [lab, fmt(cap, 1) if cap else '', bas, fmt(eb / 1000, 1) if eb else '', fmt(ev / 1000, 1) if ev is not None else '', psv, pct]
    for c, t_ in enumerate(vals):
        put(tbl, r, c, t_, bold, BLACK, fill, L_ if c in (0, 2) else (C_ if c in (1,) else PP_ALIGN.RIGHT), sz=9)
# dashed red box round Ramayapatnam + Keni rows
ri = [i + 2 for i, x in enumerate(R) if x[0] == 'a' and x[1] in ('Ramayapatnam Phase I', 'Keni')]
top = Y0 + sum(H[:ri[0]]); hh = sum(H[ri[0]:ri[-1] + 1])
bx = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(X0 - 0.02), Inches(top), Inches(sum(WID) + 0.04), Inches(hh))
bx.name = 'Ramayapatnam Keni box'; bx.fill.background(); bx.shadow.inherit = False
bx.line.color.rgb = RED; bx.line.width = Pt(1.75); bx.line.dash_style = MSO_LINE.DASH

# ---------- right: per-share build-up (waterfall) + takeaway
RX = X0 + sum(WID) + 0.2; RW = 12.83 - RX
cx, cy, cw, ch = panel(RX, Y0, RW, 3.9, 'SOTP build-up vs TP and CMP (Rs/share)', 'SOTP chart')
op, gr, lg, nd = v('N32'), v('N39'), v('N42'), v('N45') + v('N46')
sotp, tp, cmp_ = v('N49'), 360, v('N50')
cats = ['Operating', 'Growth', 'Logistics', 'Net debt\n& MI', 'SOTP', 'Our TP', 'CMP']
base = [0, op, op + gr, op + gr + lg - nd, 0, 0, 0]
vis = [op, gr, lg, nd, sotp, tp, cmp_]
cd = CategoryChartData(); cd.categories = cats
cd.add_series('base', base); cd.add_series('value', vis)
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_STACKED, Inches(cx), Inches(cy), Inches(cw), Inches(ch), cd)
gf.name = 'SOTP waterfall'; c = gf.chart
c.has_legend = False; c.font.size = Pt(9); c.font.name = 'Calibri'
pl = c.plots[0]; pl.gap_width = 45; pl.overlap = 100
sb, sv = pl.series
sb.format.fill.background(); sb.format.line.fill.background()
cols = [NAVY, NAVY, NAVY, RED, RGBColor(0x1F, 0x38, 0x64), RGBColor(0x8E, 0xB4, 0xE3), RGBColor(0xA6, 0xA6, 0xA6)]
for i, col in enumerate(cols):
    pt = sv.points[i]; pt.format.fill.solid(); pt.format.fill.fore_color.rgb = col
    dl = pt.data_label; dl.has_text_frame = True
    dl.text_frame.text = (f'({vis[i]:.0f})' if i == 3 else f'{vis[i]:.0f}')
    dl.position = XL_LABEL_POSITION.INSIDE_END
    f = dl.text_frame.paragraphs[0].runs[0].font; f.size = Pt(9); f.bold = True; f.color.rgb = WHITE if i != 6 else BLACK
va = c.value_axis; va.visible = False; va.has_major_gridlines = False; va.maximum_scale = 420; va.minimum_scale = 0
ca = c.category_axis; ca.tick_labels.font.size = Pt(9); ca.format.line.color.rgb = RGBColor(0xBF, 0xBF, 0xBF)
# takeaway
ty = Y0 + 3.9 + 0.12; th = 6.72 - ty
tx = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(RX), Inches(ty), Inches(RW), Inches(th))
tx.name = 'SOTP takeaway'; tx.fill.solid(); tx.fill.fore_color.rgb = LIGHT; tx.line.color.rgb = NAVY; tx.line.width = Pt(0.75); tx.shadow.inherit = False
tf = tx.text_frame; tf.word_wrap = True; tf.margin_left = tf.margin_right = Inches(0.08); tf.margin_top = Inches(0.05); tf.vertical_anchor = MSO_ANCHOR.TOP
ram, keni = v('N37'), v('N38')
lines = [('Takeaway', True, NAVY),
         (f'SOTP of Rs {sotp:.0f} sits ~{sotp / tp - 1:.0%} above our Rs 360 TP (18x FY28E EV/EBITDA); we keep the TP and use SOTP as a cross-check', False, BLACK),
         (f'Growth projects add Rs {gr:.0f}/share after capex: Ramayapatnam Rs {ram:.0f} and Keni Rs {keni:.0f}', False, BLACK),
         (f'Operating ports drive ~{v("M32") / TOT_EV:.0%} of EV; Jaigarh alone is Rs {v("N16"):.0f}/share', False, BLACK)]
for i, (t_, b, col) in enumerate(lines):
    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
    r_ = p.add_run(); r_.text = t_; r_.font.size = Pt(10 if i == 0 else 9.5); r_.font.bold = b; r_.font.color.rgb = col; r_.font.name = 'Calibri'
    if i == 0: p.alignment = PP_ALIGN.LEFT
    if i:
        pPr = p._p.get_or_add_pPr(); pPr.set('marL', '171450'); pPr.set('indent', '-171450')
        bu = etree.SubElement(pPr, qn('a:buChar')); bu.set('char', '•')
        p.space_before = Pt(3)
prs.save(sys.argv[1]); print('sotp ok')
