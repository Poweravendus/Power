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

def add(B):
    B.d.hl_w, B.d.hl_col = 0.5, '8C8C8C'          # lighter phase boxes on the valuation slides
    g = {'B': B, '__name__': 'val_in'}
    exec(compile(_code(V + 'build_cycle.py', keep_slides=1), 'build_cycle', 'exec'), g)
    g = {'B': B, '__name__': 'val_in'}
    exec(compile(growth_code(), 'build_growth', 'exec'), g)
    del B.d.hl_w, B.d.hl_col
