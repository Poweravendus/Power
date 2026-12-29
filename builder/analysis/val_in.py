"""Add the sector valuation slides (Utility Cycle, PAT growth vs P/E, EBITDA growth vs EV/EBITDA) into the main deck."""
import re
V = '/tmp/claude-0/s/825975579187/scratchpad/valslides/'

def _code(path, keep_slides=None):
    t = open(path).read()
    t = re.sub(r'^B\s*=\s*Builder\(.*\)\s*$', '', t, flags=re.M)
    t = re.sub(r'^B\.save\(\).*$', '', t, flags=re.M)
    if keep_slides is not None:
        idx = [m.start() for m in re.finditer(r'^B\.slide\(', t, flags=re.M)]
        if len(idx) > keep_slides: t = t[:idx[keep_slides]]
    return t

def growth_code():
    t = _code(V + 'build_growth.py')
    t = t.replace("common=dict(cats=cats,fmt='0%',line_fmt='0.0\"x\"',", "common=dict(cats=cats,fmt='0.0\"x\"',line_fmt='0%',")
    t = t.replace("series=[('PAT after minority, % YoY',pg),('1-yr forward P/E, x',pel,'line')],colors=['336699','FFC000'],line_min=0,line_max=24,",
                  "series=[('1-yr forward P/E, x',pel),('PAT after minority, % YoY',pg,'line')],colors=['336699','FFC000'],line_min=0,line_max=0.30,")
    t = t.replace("series=[('EBITDA, % YoY',eg),('1-yr forward EV/EBITDA, x',evl,'line')],colors=['336699','0EAFE2'],line_min=0,line_max=14,",
                  "series=[('1-yr forward EV/EBITDA, x',evl),('EBITDA, % YoY',eg,'line')],colors=['336699','0EAFE2'],line_min=0,line_max=0.30,")
    t = t.replace("title='Sector PAT Growth, % YoY, and 1-yr Forward P/E, x (average of the year)'", "title='Sector 1-yr Forward P/E, x (average of the year), and PAT Growth, % YoY (RHS)'")
    t = t.replace("title='Sector EBITDA Growth, % YoY, and 1-yr Forward EV/EBITDA, x (average of the year)'", "title='Sector 1-yr Forward EV/EBITDA, x (average of the year), and EBITDA Growth, % YoY (RHS)'")
    t = t.replace("colors=['336699','FFC000'],line_min=0,line_max=0.30,", "colors=['336699','FFC000'],vmin=0,vmax=22,line_min=0,line_max=0.6,both_lines=True,")
    t = t.replace("colors=['336699','0EAFE2'],line_min=0,line_max=0.30,", "colors=['336699','0EAFE2'],vmin=0,vmax=13,line_min=0,line_max=0.6,both_lines=True,")
    assert t.count("both_lines=True") == 2 and "line_fmt='0%'" in t
    return t

def cycle_slide(B):
    """Utility Cycle: one large chart (P/E and EV/EBITDA lines), phases marked only; all text in the comments panel."""
    g = {'B': B, '__name__': 'val_in'}
    exec(compile(_code(V + 'build_cycle.py', keep_slides=0), 'build_cycle_calc', 'exec'), g)
    sec, evx, cats = g['sec'], g['evx'], g['cats']
    from outlook import mv
    pk = [mv(13, 'FY27' if c == 'FY27YTD' else c) for c in cats]          # peak demand growth, demand-supply model row 13
    pkgw = [mv(4, 'FY27' if c == 'FY27YTD' else c) / 1000 for c in cats]  # peak demand (all-day), GW, model row 4
    from data12 import M as _M
    mon = ['Nov-26' if c == 'FY27YTD' else f'Mar-{c[2:]}' for c in cats]
    firm = [sum((_M('India - Installed Capacity', r).get(m) or 0) for r in (5, 6, 8, 9)) / 1000 for m in mon]   # coal+lignite, gas, hydro, nuclear
    EVE = {'FY20': 182.591, 'FY21': 179.382, 'FY22': 190.417, 'FY23': 201.724, 'FY24': 221.037, 'FY25': 235.679, 'FY26': 237.813, 'FY27YTD': 255.952}  # non-solar (evening) peak, GW
    base = [EVE.get(c, p) for c, p in zip(cats, pkgw)]          # FY17-FY19: all-day peak (no evening series; solar was small)
    spare = [f - b for f, b in zip(firm, base)]
    hl = [{'from': a, 'to': b, 'label': f'Phase {k}'} for k, (a, b) in enumerate((('FY17', 'FY21'), ('FY22', 'FY23'), ('FY24', 'FY25'), ('FY26', 'FY27YTD')), 1)]
    B.slide('Sector Valuation', 'Capacity',
        f"The Utility Cycle – P/E rose from {sec[4]:.1f}x (FY21) to {sec[8]:.1f}x (FY25) as demand grew faster than new capacity, and eased in FY26 as demand paused",
        [{'kind': 'barline', 'title': 'Peak Demand, GW (bars; YoY growth in brackets), and Sector 1-yr Forward P/E and EV/EBITDA, x (lines, RHS)', 'cats': cats,
          'series': [('Peak demand, GW', pkgw), ('1-yr forward P/E, x (RHS)', sec, 'line'), ('1-yr forward EV/EBITDA, x (RHS)', evx, 'line')],
          'fmt': '0', 'line_fmt': '0.0"x"', 'colors': ['BFBFBF'], 'line_colors': ['336699', '0EAFE2'],
          'bar_text': [f"{v:.0f}\n({g*100:+.0f}%)" for v, g in zip(pkgw, pk)],
          'vmin': 0, 'vmax': 300, 'line_min': 0, 'line_max': 21, 'highlight': hl}],
        [f"Phase 1 (FY17–FY21): firm capacity grew 5.7GW a year but peak demand only 4.4%; with {spare[4]:.0f}–{spare[1]:.0f}GW spare and coal PLF down to 54%, P/E fell from {sec[0]:.1f}x to {sec[4]:.1f}x",
         f"Phase 2 (FY22–FY23): peak demand grew 6–7% a year while only 1.6GW a year of firm capacity came; spare fell to {spare[6]:.0f}GW and P/E rose to {sec[6]:.1f}x",
         f"Phase 3 (FY24–FY25): peak demand jumped {pk[7]*100:.0f}% in FY24 and spare capacity at the evening peak fell to {spare[8]:.0f}GW; P/E peaked at {sec[8]:.1f}x and EV/EBITDA at {evx[8]:.1f}x",
         f"Phase 4: peak demand fell {abs(pk[9])*100:.1f}% in FY26, spare rose to {spare[9]:.0f}GW and P/E eased to {sec[9]:.1f}x; in FY27 the evening peak hit {base[10]:.0f}GW and spare fell to {spare[10]:.0f}GW, the lowest in the period"],
        g['SRC'].replace("company filings, ", "") + ". Spare = firm capacity (coal, gas, hydro, nuclear; year end, Nov'26 for FY27) less the evening (non-solar) peak; FY17–FY19 vs the all-day peak", layout='1')


def growth_combined(B):
    """One slide: PAT growth vs P/E (top) and EBITDA growth vs EV/EBITDA (bottom), phases as labels only; all text in the comments panel."""
    g = {'B': B, '__name__': 'val_in'}
    exec(compile(_code(V + 'build_growth.py', keep_slides=0), 'build_growth_calc', 'exec'), g)
    pe, ev, pat, eb, cg, CAPEX, di, cats = g['pe'], g['ev'], g['pat'], g['eb'], g['cg'], g['CAPEX'], g['di'], g['cats']
    hl = [{'from': a, 'to': b, 'label': f'Phase {k}'} for k, (a, b, _) in enumerate(g['PH'], 1)]
    base = dict(kind='barline', cats=cats, fmt='0.0"x"', line_fmt='0%', both_lines=True, line_min=0, line_max=0.6, highlight=hl)
    B.slide('Sector Valuation', 'Capacity',
        f"Growth vs Valuation – multiples followed the demand–supply cycle, not earnings: P/E hit {pe[25]:.1f}x in FY25 as PAT growth slowed",
        [dict(base, title='Sector 1-yr Forward P/E, x (average of the year), and PAT Growth, % YoY (RHS)',
              series=[('1-yr forward P/E, x', g['pel']), ('PAT after minority, % YoY', g['pg'], 'line')], colors=['336699', 'FFC000'], vmin=0, vmax=22),
         dict(base, title='Sector 1-yr Forward EV/EBITDA, x (average of the year), and EBITDA Growth, % YoY (RHS)',
              series=[('1-yr forward EV/EBITDA, x', g['evl']), ('EBITDA, % YoY', g['eg'], 'line')], colors=['336699', '0EAFE2'], vmin=0, vmax=13)],
        [f"Phases 1–2 (FY17–FY23): with spare capacity and low coal PLF, P/E fell to {pe[21]:.1f}x (FY21) despite ~{cg(pat,16,23):.0f}% PAT growth; it rose to {pe[23]:.1f}x as power demand picked up (+8.8% a year)",
         f"Phase 3 (FY24–FY25): peak demand hit a record 250GW and spare capacity fell to ~53GW; investors paid ahead for new plants' PAT – P/E rose to {pe[25]:.1f}x though PAT growth slowed to ~8%",
         f"Capex of the 12 listed utilities rose from Rs{CAPEX[23]:,}bn (FY23) to Rs{CAPEX[26]:,}bn (FY26); new plants add interest and depreciation before they add profit",
         f"Phase 4: FY26 power demand grew only 0.8% and P/E eased to {pe[26]:.1f}x. Phase 5: PAT grows ~{cg(pat,27,30):.0f}% a year to FY30E as these plants start earning"],
        g["SRC"] + "; FY27E–FY30E and capex: Avendus Spark models", layout='2stack')


def add(B):
    B.d.hl_w, B.d.hl_col = 0.5, '8C8C8C'          # lighter phase boxes on the valuation slides
    g = {'B': B, '__name__': 'val_in'}
    cycle_slide(B)
    growth_combined(B)
    del B.d.hl_w, B.d.hl_col
