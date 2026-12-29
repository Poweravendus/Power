import sys; sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad')
from build import Builder
import val_in as VI
from outlook import mv
O = '/tmp/claude-0/s/825975579187/scratchpad/samples/'
B = Builder(O + 'sample_f.pptx', O + 'sample_f_data.xlsx'); B._last_section = 'Sector Valuation'
B.d.hl_w, B.d.hl_col = 0.5, '8C8C8C'
g = {'B': B, '__name__': 'x'}
exec(compile(VI._code(VI.V + 'build_cycle.py', keep_slides=0), 'calc', 'exec'), g)
sec, evx, cats, SRC = g['sec'], g['evx'], g['cats'], g['SRC'].replace('company filings, ', '')
fy = lambda c: 'FY27' if c == 'FY27YTD' else c
pkgw = [mv(4, fy(c)) / 1000 for c in cats]; pk = [mv(13, fy(c)) for c in cats]
hl = [{'from': a, 'to': b, 'label': f'Phase {k}'} for k, (a, b) in enumerate((('FY17', 'FY21'), ('FY22', 'FY23'), ('FY24', 'FY25'), ('FY26', 'FY27YTD')), 1)]
lay = {'plot_y': 0.16, 'plot_h': 0.66}
front = dict(kind='barline', both_lines=True, transparent=True, hl_invisible=True, highlight=hl, cats=cats, title=' ',
             series=[('1-yr forward P/E, x', sec), ('1-yr forward EV/EBITDA, x', evx)],
             fmt='0.0"x"', colors=['336699', '0EAFE2'], vmin=-25, vmax=21, legend=False, **lay)
back = dict(kind='barline', title='Peak Demand (GW, bars) and Growth (% YoY, red), with Sector 1-yr Forward P/E and EV/EBITDA (x, blue)', cats=cats,
            series=[('Peak demand, GW', pkgw), ('Peak demand growth, % YoY', pk, 'line'), ('1-yr forward P/E, x', [None] * len(cats), 'line'), ('1-yr forward EV/EBITDA, x', [None] * len(cats), 'line')], fmt='0', line_fmt='0%',
            colors=['BFBFBF'], line_colors=['C00000', '336699', '0EAFE2'], keep_scale=True, bar_text=[f'{v:.0f}' for v in pkgw], bar_text_base=True, vmin=0, vmax=520, line_min=-0.08, line_max=0.30, highlight=hl, overlay=front, **lay)
com = [f"Phase 1 (FY17–FY21): peak demand grew only ~4% a year; P/E fell from {sec[0]:.1f}x to {sec[4]:.1f}x",
       f"Phase 2 (FY22–FY23): peak demand grew 6–7% a year to {pkgw[6]:.0f}GW; P/E rose to {sec[6]:.1f}x",
       f"Phase 3 (FY24–FY25): peak demand jumped {pk[7]*100:.0f}% in FY24 to {pkgw[7]:.0f}GW, and the evening peak kept growing in FY25 (+7%); investors paid ahead for new plants – P/E peaked at {sec[8]:.1f}x",
       f"Phase 4: peak demand fell {abs(pk[9])*100:.1f}% in FY26 and P/E eased to {sec[9]:.1f}x; FY27 so far has a record {pkgw[10]:.0f}GW peak (+{pk[10]*100:.0f}%)"]
B.slide('Sector Valuation', 'Capacity', f"SAMPLE F – The Utility Cycle – P/E rose from {sec[4]:.1f}x (FY21) to {sec[8]:.1f}x (FY25) as peak demand grew fast, and eased in FY26 as demand paused",
        [back], com, SRC + ". Peak demand: CEA (all-day peak); FY27 = record 271GW (May'26)", layout='1')
B.save(); print('ok')
