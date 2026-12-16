"""Slide 14: SOTP cross-check, full-slide table from the model's SOTP sheet."""
import sys
hdr = open(sys.path[0] + '/table10.py').read().split('# ================= SLIDE A')[0]
hdr = hdr.replace("s = _sl(prs, 10); SA = s; SB = prs.slides[12]", "s = prs.slides[13]")
exec(hdr)
P = wb['SOTP']
v = lambda c: P[c].value
TOT_EV = v('M44')
COLS = ['Asset', 'Capacity (MTPA)', 'EBITDA year', 'EBITDA (Rs bn)', 'EV/EBITDA (x)', 'Discounted (yrs)', 'JSW stake',
        'EV, net of capex (Rs bn)', 'Value (Rs/share)', '% of EV', 'ROCE (pre-tax)', 'ROCE basis']
WID = [2.36, 0.95, 0.9, 0.95, 0.95, 0.95, 0.8, 1.2, 1.0, 0.75, 0.9, 0.95]
def asset(lab, r):
    return ('a', lab, v(f'C{r}'), v(f'D{r}'), v(f'E{r}'), v(f'F{r}'), v(f'H{r}'), v(f'L{r}'), v(f'M{r}'), v(f'N{r}'), v(f'P{r}'), v(f'Q{r}'))
def tot(k, lab, r, cap=True):
    return (k, lab, v(f'C{r}') if cap else None, '', v(f'E{r}') if v(f'E{r}') else None, None, None, None, v(f'M{r}'), v(f'N{r}'), None, '')
OTH = [27, 28, 24, 31, 22]
R = [('h', 'A. Operating ports and terminals')]
R += [asset(n, r) for n, r in (('Jaigarh', 16), ('Slurry pipeline (Phase I)', 30), ('Jatadhar', 29), ('Dharamtar', 17), ('Goa (South West Port)', 18),
                               ('Fujairah liquid storage', 26), ('Paradip East Quay Coal', 20), ('Standalone (JSW Infrastructure)', 15), ('Mangalore Coal', 23),
                               ('Paradip Iron Ore', 19), ('Ennore Coal', 21), ('PNP Port', 25))]
R += [('a', 'Other terminals (5)*', sum(v(f'C{r}') for r in OTH), 'FY29E', sum(v(f'E{r}') for r in OTH),
       '12–18', 1, 1, sum(v(f'M{r}') for r in OTH), sum(v(f'N{r}') for r in OTH), None, '')]
R += [tot('s', 'Total operating (A)', 32)]
R += [('h', 'B. Growth projects')]
R += [asset(n, r) for n, r in (('Ramayapatnam Phase I', 37), ('Keni', 38), ('Oman', 36), ('Murbe', 35), ('Kolkata Container Terminal 2', 34))]
R += [tot('s', 'Total growth (B)', 39)]
R += [('s', 'C. JSW Logistics') + asset('', 41)[2:]]
R += [tot('t', 'Total enterprise value (A + B + C)', 44, cap=False),
      ('b', 'Less: net debt, FY28E', None, '', None, None, None, None, -v('M45'), -v('N45'), None, ''),
      ('b', 'Less: minority interest, FY28E', None, '', None, None, None, None, -v('M46'), -v('N46'), None, ''),
      ('t', 'SOTP equity value / value per share', None, '', None, None, None, None, v('M47'), v('N49'), None, ''),
      ('u', f"Upside vs CMP of Rs {v('N50'):g}", None, '', None, None, None, None, None, v('N51'), None, '')]
X0, Y0 = 0.17, 1.33
avail = 6.75 - Y0 - 0.24 - 0.36
H = [0.24, 0.36] + [round(avail / len(R), 3)] * len(R)
tbl = table(X0, Y0, WID, H, 'SOTP table')
title_row(tbl, len(WID), 'JSW Infrastructure: sum of the parts at Mar-28 (FY28E end)', sz=10)
for c, h in enumerate(COLS):
    put(tbl, 1, c, h, True, WHITE, NAVY, L_ if c == 0 else C_, sz=9)
    tf = tbl.cell(1, c).text_frame; tf.word_wrap = True
for i, row in enumerate(R):
    r = i + 2; k = row[0]
    if k == 'h':
        for c in range(len(WID)): put(tbl, r, c, row[1] if c == 0 else '', True, NAVY, None, L_, sz=8.5)
        continue
    _, lab, cap, yr, eb, mult, yrs, stake, ev, ps, roce, rb = row
    bold = k in ('s', 't', 'u'); fill = LIGHT if k in ('s', 't') else None
    pct = f'{ev / TOT_EV:.0%}' if k in ('a', 's') or lab.startswith('Total enterprise') else ''
    vals = [lab, fmt(cap, 1) if cap else '', yr or '', fmt(eb / 1000, 1) if eb else '',
            (mult if isinstance(mult, str) else f'{mult:g}x') if mult else '',
            str(yrs) if yrs else '', f'{stake:.0%}' if stake else '',
            fmt(ev / 1000, 1) if ev is not None else '',
            f'{ps:.0%}' if k == 'u' else (fmt(ps, 1) if ps is not None else ''),
            pct, f'{roce:.0%}' if roce is not None else '', rb or '']
    for c, t_ in enumerate(vals):
        put(tbl, r, c, t_, bold, BLACK, fill, L_ if c == 0 else (C_ if c in (2, 4, 5, 6, 11) else PP_ALIGN.RIGHT), sz=8.5)
ri = [i + 2 for i, x in enumerate(R) if x[0] == 'a' and x[1] in ('Ramayapatnam Phase I', 'Keni')]
top = Y0 + sum(H[:ri[0]]); hh = sum(H[ri[0]:ri[-1] + 1])
bx = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(X0 - 0.02), Inches(top), Inches(sum(WID) + 0.04), Inches(hh))
bx.name = 'Ramayapatnam Keni box'; bx.fill.background(); bx.shadow.inherit = False
bx.line.color.rgb = RED; bx.line.width = Pt(1.75); bx.line.dash_style = MSO_LINE.DASH
prs.save(sys.argv[1]); print('sotp ok')
