import sys; sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad')
from build import Builder
import val_in as VI
from outlook import mv
from data12 import M as _M
O = '/tmp/claude-0/s/825975579187/scratchpad/samples/'
B = Builder(O + 'cycle_samples.pptx', O + 'cycle_samples_data.xlsx'); B._last_section = 'Valuation'
B.d.hl_w, B.d.hl_col = 0.5, '8C8C8C'
g = {'B': B, '__name__': 'x'}
exec(compile(VI._code(VI.V + 'build_cycle.py', keep_slides=0), 'calc', 'exec'), g)
sec, evx, cats, SRC = g['sec'], g['evx'], g['cats'], g['SRC'].replace('company filings, ', '')
fy = lambda c: 'FY27' if c == 'FY27YTD' else c
pk = [mv(13, fy(c)) for c in cats]; pkgw = [mv(4, fy(c)) / 1000 for c in cats]
mon = ['Nov-26' if c == 'FY27YTD' else f'Mar-{c[2:]}' for c in cats]
firm = [sum((_M('India - Installed Capacity', r).get(m) or 0) for r in (5, 6, 8, 9)) / 1000 for m in mon]
EVE = {'FY20': 182.591, 'FY21': 179.382, 'FY22': 190.417, 'FY23': 201.724, 'FY24': 221.037, 'FY25': 235.679, 'FY26': 237.813, 'FY27YTD': 255.952}  # non-solar (evening) peak, GW (CEA/Grid-India, as on the 'Supply at the Evening Peak' page)
base = [EVE.get(c, p) for c, p in zip(cats, pkgw)]          # FY17-FY19: all-day peak (solar was small; no evening series)
spare = [f - b for f, b in zip(firm, base)]
hl = [{'from': a, 'to': b, 'label': f'Phase {k}'} for k, (a, b) in enumerate((('FY17', 'FY21'), ('FY22', 'FY23'), ('FY24', 'FY25'), ('FY26', 'FY27YTD')), 1)]
com = [f"Phase 1 (FY17–FY21): peak demand grew only ~4% a year while firm capacity kept rising; P/E fell from {sec[0]:.1f}x to {sec[4]:.1f}x",
       f"Phase 2 (FY22–FY23): peak demand grew 6–7% a year and spare capacity fell from {spare[4]:.0f}GW to {spare[6]:.0f}GW; P/E rose to {sec[6]:.1f}x",
       f"Phase 3 (FY24–FY25): peak demand jumped {pk[7]*100:.0f}% in FY24 and spare capacity at the evening peak fell to {spare[8]:.0f}GW; investors paid ahead for new plants – P/E peaked at {sec[8]:.1f}x",
       f"Phase 4: peak demand fell {abs(pk[9])*100:.1f}% in FY26 and P/E eased to {sec[9]:.1f}x; in FY27 the evening peak hit {base[10]:.0f}GW and spare fell to {spare[10]:.0f}GW, the lowest in the period"]
head = f"The Utility Cycle – P/E rose from {sec[4]:.1f}x (FY21) to {sec[8]:.1f}x (FY25) as demand grew faster than new capacity, and eased in FY26 as demand paused"
mult = {'kind': 'line', 'title': 'Sector 1-yr Forward P/E and EV/EBITDA, x (average of the year)', 'cats': cats,
        'series': [('1-yr forward P/E, x', sec), ('1-yr forward EV/EBITDA, x', evx)], 'fmt': '0.0"x"', 'colors': ['336699', '0EAFE2'], 'vmin': 4, 'vmax': 22, 'show_vaxis': True, 'highlight': hl}
# Sample A: peak demand GW + growth (top), multiples (bottom)
B.slide('Valuation', 'Capacity', 'SAMPLE A – ' + head,
        [{'kind': 'barline', 'title': 'Peak Demand, GW (bars), and Peak Demand Growth, % YoY (RHS)', 'cats': cats,
          'series': [('Peak demand, GW', pkgw), ('Peak demand growth, % YoY (RHS)', pk, 'line')], 'fmt': '0', 'line_fmt': '0%',
          'colors': ['A5A5A5'], 'line_colors': ['C00000'], 'vmin': 0, 'vmax': 300, 'line_min': -0.1, 'line_max': 0.16, 'highlight': hl}, mult],
        com, SRC + '. Peak demand: CEA; FY27 = record 271GW (May\'26), growth = Avendus Spark estimate', layout='2stack')
# Sample B: spare firm capacity bars + multiples lines
B.slide('Valuation', 'Capacity', 'SAMPLE B – ' + head,
        [{'kind': 'barline', 'title': 'Spare Firm Capacity at the Evening Peak, GW (bars), and Sector 1-yr Forward P/E and EV/EBITDA, x (lines, RHS)', 'cats': cats,
          'series': [('Spare firm capacity at evening peak, GW', spare), ('1-yr forward P/E, x (RHS)', sec, 'line'), ('1-yr forward EV/EBITDA, x (RHS)', evx, 'line')],
          'fmt': '0', 'line_fmt': '0.0"x"', 'colors': ['BFBFBF'], 'line_colors': ['336699', '0EAFE2'], 'vmin': 0, 'vmax': 160, 'line_min': 0, 'line_max': 21, 'highlight': hl}],
        com, SRC + '. Spare = firm capacity (coal, gas, hydro, nuclear; year end, Nov\'26 for FY27) less the non-solar (evening) peak; FY17–FY19 vs the all-day peak (no evening series, solar was small)', layout='1')
B.save(); print('ok', [round(x) for x in spare])
