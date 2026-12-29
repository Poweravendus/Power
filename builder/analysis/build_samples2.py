import sys; sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad')
from build import Builder
import val_in as VI
from outlook import mv
from data12 import M as _M
O = '/tmp/claude-0/s/825975579187/scratchpad/samples/'
B = Builder(O + 'cycle_samples2.pptx', O + 'cycle_samples2_data.xlsx'); B._last_section = 'Sector Valuation'
B.d.hl_w, B.d.hl_col = 0.5, '8C8C8C'
g = {'B': B, '__name__': 'x'}
exec(compile(VI._code(VI.V + 'build_cycle.py', keep_slides=0), 'calc', 'exec'), g)
sec, evx, cats, SRC = g['sec'], g['evx'], g['cats'], g['SRC'].replace('company filings, ', '')
fy = lambda c: 'FY27' if c == 'FY27YTD' else c
pkgw = [mv(4, fy(c)) / 1000 for c in cats]; pk = [mv(13, fy(c)) for c in cats]
EVE = {'FY20': 182.591, 'FY21': 179.382, 'FY22': 190.417, 'FY23': 201.724, 'FY24': 221.037, 'FY25': 235.679, 'FY26': 237.813, 'FY27YTD': 255.952}
eve = [EVE.get(c, p) for c, p in zip(cats, pkgw)]                     # FY17-FY19 = all-day peak
eg = [pk[0]] + [eve[i] / eve[i - 1] - 1 for i in range(1, len(eve))]
eg[3] = pk[3]                                                          # FY20: basis changes, use all-day growth
mon = ['Nov-26' if c == 'FY27YTD' else f'Mar-{c[2:]}' for c in cats]
firm = [sum((_M('India - Installed Capacity', r).get(m) or 0) for r in (5, 6, 8, 9)) / 1000 for m in mon]
spare = [f - e for f, e in zip(firm, eve)]
hl = [{'from': a, 'to': b, 'label': f'Phase {k}'} for k, (a, b) in enumerate((('FY17', 'FY21'), ('FY22', 'FY23'), ('FY24', 'FY25'), ('FY26', 'FY27YTD')), 1)]
i = {c: k for k, c in enumerate(cats)}
com = [f"Phase 1 (FY17–FY21): the peak grew ~4% a year while firm capacity kept rising, leaving {spare[i['FY21']]:.0f}–{spare[i['FY18']]:.0f}GW spare; P/E fell from {sec[0]:.1f}x to {sec[4]:.1f}x",
       f"Phase 2 (FY22–FY23): the evening peak grew ~6% a year and spare fell to {spare[i['FY23']]:.0f}GW; P/E rose to {sec[6]:.1f}x",
       f"Phase 3 (FY24–FY25): the evening peak jumped {eg[i['FY24']]*100:.0f}% in FY24 and spare fell to {spare[i['FY25']]:.0f}GW; investors paid ahead for new plants – P/E peaked at {sec[8]:.1f}x",
       f"Phase 4: the evening peak grew only {eg[i['FY26']]*100:.1f}% in FY26 and P/E eased to {sec[9]:.1f}x; it is up {eg[i['FY27YTD']]*100:.0f}% in FY27 so far ({eve[-1]:.0f}GW), cutting spare to {spare[-1]:.0f}GW"]
head = f"The Utility Cycle – P/E rose from {sec[4]:.1f}x (FY21) to {sec[8]:.1f}x (FY25) as the evening peak outgrew firm capacity, and eased in FY26 as demand paused"
src = SRC + ". Evening = non-solar-hours peak (Grid-India/CEA); FY17–FY19 = all-day peak (no evening series). Spare = firm capacity (coal, gas, hydro, nuclear; year end, Nov'26 for FY27) less the evening peak"
B.slide('Sector Valuation', 'Capacity', 'SAMPLE C – ' + head,
        [{'kind': 'barline', 'title': 'Evening (Non-solar) Peak Demand, GW (bars; YoY growth in brackets), and Sector 1-yr Forward P/E and EV/EBITDA, x (lines, RHS)', 'cats': cats,
          'series': [('Evening peak demand, GW', eve), ('1-yr forward P/E, x (RHS)', sec, 'line'), ('1-yr forward EV/EBITDA, x (RHS)', evx, 'line')],
          'fmt': '0', 'line_fmt': '0.0"x"', 'colors': ['BFBFBF'], 'line_colors': ['336699', '0EAFE2'],
          'bar_text': [f"{v:.0f}\n({x*100:+.0f}%)" for v, x in zip(eve, eg)],
          'vmin': 0, 'vmax': 300, 'line_min': 0, 'line_max': 21, 'highlight': hl}], com, src, layout='1')
B.slide('Sector Valuation', 'Capacity', 'SAMPLE D – ' + head,
        [{'kind': 'barline', 'title': 'Spare Firm Capacity at the Evening Peak, GW (bars; evening-peak growth in brackets), and Sector 1-yr Forward P/E and EV/EBITDA, x (lines, RHS)', 'cats': cats,
          'series': [('Spare firm capacity at evening peak, GW', spare), ('1-yr forward P/E, x (RHS)', sec, 'line'), ('1-yr forward EV/EBITDA, x (RHS)', evx, 'line')],
          'fmt': '0', 'line_fmt': '0.0"x"', 'colors': ['BFBFBF'], 'line_colors': ['336699', '0EAFE2'],
          'bar_text': [f"{v:.0f}\n(peak {x*100:+.0f}%)" for v, x in zip(spare, eg)],
          'vmin': 0, 'vmax': 160, 'line_min': 0, 'line_max': 21, 'highlight': hl}], com, src, layout='1')
sg = [None] * len(cats)
for c in ('FY24', 'FY25', 'FY26', 'FY27YTD'): sg[i[c]] = pk[i[c]]                # solar-hours peak growth (all-day peak = solar-hour peak from FY24)
com_e = [f"Phase 1 (FY17–FY21): peak demand grew only ~4% a year and P/E fell from {sec[0]:.1f}x to {sec[4]:.1f}x",
         f"Phase 2 (FY22–FY23): peak demand grew ~6% a year; P/E rose to {sec[6]:.1f}x",
         f"Phase 3 (FY24–FY25): both peaks jumped in FY24 (solar hours +{pk[i['FY24']]*100:.0f}%, evening +{eg[i['FY24']]*100:.0f}%); in FY25 the daytime peak grew only {pk[i['FY25']]*100:.0f}% but the evening peak still grew {eg[i['FY25']]*100:.0f}% – P/E peaked at {sec[8]:.1f}x",
         f"Phase 4: in FY26 the evening peak grew only {eg[i['FY26']]*100:.0f}% and the daytime peak fell {abs(pk[i['FY26']])*100:.0f}%; P/E eased to {sec[9]:.1f}x. FY27 so far: evening +{eg[i['FY27YTD']]*100:.0f}%, daytime +{pk[i['FY27YTD']]*100:.0f}%"]
B.slide('Sector Valuation', 'Capacity', 'SAMPLE E – ' + head,
        [{'kind': 'barline', 'both_lines': True, 'title': 'Sector 1-yr Forward P/E and EV/EBITDA, x, and Peak Demand Growth in Solar and Non-solar Hours, % YoY (RHS)', 'cats': cats,
          'series': [('1-yr forward P/E, x', sec), ('1-yr forward EV/EBITDA, x', evx), ('Evening (non-solar) peak growth, % (RHS)', eg, 'line'), ('Solar-hours peak growth, % (RHS)', sg, 'line')],
          'fmt': '0.0"x"', 'line_fmt': '0%', 'colors': ['336699', '0EAFE2'], 'line_colors': ['C00000', 'FFC000'],
          'vmin': -8, 'vmax': 21, 'line_min': -0.04, 'line_max': 0.3, 'highlight': hl}], com_e,
        src.split('. Spare')[0] + '; solar-hours peak = all-day peak from FY24 (afternoon peak), not available separately before FY24', layout='1')
B.save(); print('ok', [round(x) for x in eve], [round(x*100,1) for x in eg], [round(x) for x in spare])
