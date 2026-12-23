"""Refresh the 7 comps slides from the user's workbooks.
 Slides 1-3: Power_Comps_Master 'Comparison_1'.  Slides 4-6: Power_Sector_Comps 'PPT Slide'.  Slide 7: current-multiple columns.
 Companies on both sets of slides use one set of numbers: FY27E-FY30E EBITDA/PAT from the user's models (Comps Master
 'Orderbook Orderinflow'), FY25-FY26 actuals and prices/MCap/EV from 'PPT Slide'; multiples recomputed at current prices."""
import sys, copy, json, openpyxl
from pptx import Presentation
SRC_PPT, MASTER, SECTOR, OUT, FRESH = sys.argv[1:6]
M = openpyxl.load_workbook(MASTER, data_only=True); C = M['Comparison_1']; O = M['Orderbook Orderinflow']
S = openpyxl.load_workbook(SECTOR, data_only=True)['PPT Slide']
P = Presentation(SRC_PPT)
num = lambda v: float(v) if isinstance(v, (int, float)) else (float(v) if isinstance(v, str) and v.replace('.', '', 1).replace('-', '', 1).isdigit() else None)
YRS = ['FY25', 'FY26', 'FY27E', 'FY28E', 'FY29E', 'FY30E']

# ---------- sheet blocks of PPT Slide ----------
def block_cols(start_title):
    out, cur = {}, None
    for c in range(2, S.max_column + 1):
        t = S.cell(3, c).value
        if t: cur = str(t).split(' (')[0].split(',')[0].strip()
        y = S.cell(4, c).value
        if cur and y: out.setdefault(cur, {})[str(y).strip()] = c
    return out
B = block_cols(None)
srow = {}
for r in range(5, 41):
    n = S.cell(r, 2).value
    if n: srow[str(n).strip()] = r
# overlapping companies: Comparison_1 column, PPT Slide row prefix, Orderbook PAT row, Orderbook RoE row
OV = {'JSW Energy': ('D', 'JSW Energy', 5, 75), 'Torrent Power': ('E', 'Torrent Power', 3, 74), 'Tata Power': ('F', 'Tata Power', 4, 73),
      'Acme Solar': ('G', 'Acme Solar', 12, None), 'Adani Green': ('H', 'Adani Green', 13, None), 'Adani Power': ('I', 'Adani Power', 14, None),
      'CESC': ('J', 'CESC', 7, 79), 'NTPC': ('K', 'NTPC Ltd', 6, 72), 'NTPC Green': ('L', 'NTPC Green', 11, None),
      'NHPC': ('M', 'NHPC', 8, 76), 'SJVN': ('N', 'SJVN', 9, 77), 'Power Grid': ('O', 'Power Grid', 10, 78)}
OYC = dict(zip(YRS, 'NOPQRS'))
def srow_of(prefix): return next(r for n, r in srow.items() if n.startswith(prefix))
BBG_ONLY = ['Adani Power']   # Comps Master takes these from a non-model comps file: use PPT Slide (Bloomberg) on every page
D = {}          # unified numbers for overlapping companies
log = []
FR = json.load(open(FRESH))['data']   # current model numbers (gen_fresh.py)
for k, (ccol, pre, prow, rrow) in OV.items():
    if k in BBG_ONLY: continue
    r = srow_of(pre); cmp_ = num(S.cell(r, 3).value); mcap = num(S.cell(r, 4).value); ev = num(S.cell(r, 5).value)
    sh = mcap / cmp_; fr = FR[k]
    g = lambda blk, y: num(S.cell(r, B[blk][y]).value) if y in B[blk] else None
    rev, eb, pat, bv, roe = {}, {}, {}, {}, {}
    for y in YRS:
        rev[y], eb[y], pat[y] = fr['rev'][y], fr['eb'][y], fr['pat'][y]
        for key, blk, dd in (('rev', 'Revenue', rev), ('eb', 'EBITDA', eb), ('pat', 'PAT', pat)):
            old = g(blk, y)
            if dd[y] is None: dd[y] = old
            elif old is not None and abs(dd[y] - old) > max(0.02 * abs(old), 0.15): log.append((k, blk, y, old, dd[y]))
        bv[y] = (fr.get('bv') or {}).get(y) or g('Book Value', y)
        roe[y] = (fr.get('roe') or {}).get(y)
        if roe[y] is None: roe[y] = g('RoE', y)
    # price Comps Master's valuation rows were struck at (its P/E x its own EPS), used to restate its dividend yield
    pe27m = num(C[f'{ccol}59'].value); mp27 = num(O[f'P{prow}'].value)
    pm = pe27m * (mp27 / 1000 / sh) if (pe27m and mp27 and mp27 > 0) else cmp_
    if 'bv' not in fr:   # no BVPS line in these models' links: book value implied by Comps Master's P/BV at its price
        for y, row in (('FY27E', 63), ('FY28E', 64)):
            pb = num(C[f'{ccol}{row}'].value)
            if pb: bv[y] = pm / pb
        if rrow:
            for y in ('FY27E', 'FY28E'):
                v = num(O[f'{OYC[y]}{rrow}'].value)
                if v is not None: roe[y] = v
        else:
            v = num(C[f'{ccol}26'].value)
            if v is not None: roe['FY28E'] = v
    D[k] = dict(row=r, cmp=cmp_, mcap=mcap, ev=ev, sh=sh, rev=rev, eb=eb, pat=pat, bv=bv, roe=roe, pm=pm)

# ---------- formatting helpers ----------
def f0(v):
    if v is None: return 'NA'
    return f'({abs(v):,.0f})' if v < 0 else f'{v:,.0f}'
def fx(v, nm_if_neg=True):
    if v is None: return 'NA'
    if v < 0: return 'NM' if nm_if_neg else f'({abs(v):.1f}x)'
    return f'{v:.1f}x'
def fp(v):
    if v is None: return 'NA'
    return f'({abs(v) * 100:.0f}%)' if v < 0 else f'{v * 100:.0f}%'
def set_text(cell, txt):
    tf = cell.text_frame; p = tf.paragraphs[0]
    if p.runs:
        p.runs[0].text = txt
        for rr in p.runs[1:]: rr._r.getparent().remove(rr._r)
    else:
        p.add_run().text = txt
    for extra in tf.paragraphs[1:]: extra._p.getparent().remove(extra._p)
def table(si): return [sh for sh in P.slides[si].shapes if getattr(sh, 'has_table', False)][0].table

# ---------- slides 4-6: from PPT Slide, unified rows for overlapping companies ----------
def sheet_text(r, c):
    v = S.cell(r, c).value
    if v is None: return ''
    if isinstance(v, str) and v.startswith('#N/A'): return 'NA'
    return v
caret_off = []
# (re)write every numeric cell with sheet values first
def fmt_by_block(blk, v):
    if v in ('', None): return ''
    if isinstance(v, str): return v
    if blk in ('P/E', 'P/BV'): return 'NM' if v < 0 else f'{v:.1f}x'
    if blk == 'EV/EBITDA': return f'({abs(v):.1f}x)' if v < 0 else f'{v:.1f}x'
    if blk in ('RoE', 'PAT CAGR'): return fp(v)
    return f0(v)
for si, first_col, ncols in ((3, 2, 22), (4, 26, 25), (5, 53, 22)):
    t = table(si)
    for r in range(6, 41):
        if r not in srow.values() or not S.cell(r, 3).value and si == 3 and not S.cell(r, 4).value: continue
        for j in range(1, ncols):
            c = first_col + j; blk = next((b for b, ys in B.items() if c in ys.values()), None)
            if blk is None: continue
            v = sheet_text(r, c)
            if v == '' : continue
            set_text(t.cell(r - 3, j), fmt_by_block(blk, v))
# company names and section labels from the sheet (column B / Z / BA of each block)
for si, first_col in ((3, 2), (4, 26), (5, 53)):
    t = table(si)
    for r in range(5, 41):
        v = S.cell(r, first_col).value
        if isinstance(v, str) and v.strip() and t.cell(r - 3, 0).text.strip(): set_text(t.cell(r - 3, 0), v.strip())
# overrides for overlapping companies
for k, d in D.items():
    r = d['row']; sh = d['sh']
    vals = {}
    for y in YRS:
        eps = d['pat'][y] / sh if d['pat'][y] is not None else None
        vals[('Revenue', y)] = d['rev'][y]; vals[('EBITDA', y)] = d['eb'][y]; vals[('PAT', y)] = d['pat'][y]; vals[('EPS', y)] = eps
        vals[('P/E', y)] = (d['cmp'] / eps if eps and eps > 0 else -1) if eps is not None else None
        vals[('Book Value', y)] = d['bv'][y]
        vals[('P/BV', y)] = d['cmp'] / d['bv'][y] if d['bv'][y] else None
        # EV: keep the sheet's year-wise EV (that year's net debt); FY27E/FY28E from Comps Master, moved to today's price
        sc, se_ = B['EV/EBITDA'].get(y), B['EBITDA'].get(y)
        smult, seb = num(S.cell(r, sc).value), num(S.cell(r, se_).value)
        ev_y = smult * seb if (smult is not None and seb) else d['ev']
        vals[('EV/EBITDA', y)] = ev_y / d['eb'][y] if d['eb'][y] else None
        vals[('RoE', y)] = d['roe'][y]
    p26, p28 = d['pat']['FY26'], d['pat']['FY28E']
    vals[('PAT CAGR', 'FY26-FY28E')] = ((p28 / p26) ** 0.5 - 1) if (p26 and p28 and p26 > 0 and p28 > 0) else None
    e28, b28 = vals[('EPS', 'FY28E')], d['bv']['FY28E']
    for m, key in ((15, '@15x'), (20, '@20x'), (25, '@25x')): vals[('Target Price @ P/E', key)] = e28 * m if e28 else None
    for m, key in ((2, '@2x'), (3, '@3x'), (4, '@4x')): vals[('Target Price @ P/BV', key)] = b28 * m if b28 else None
    d['vals'] = vals
    for si, first_col in ((3, 2), (4, 26), (5, 53)):
        t = table(si)
        for (blk, y), v in vals.items():
            c = B.get(blk, {}).get(y)
            if c is None or not (first_col <= c < first_col + len(t.columns)): continue
            if blk in ('P/E',) and v == -1: txt = 'NM'
            elif blk in ('Revenue', 'EPS', 'EBITDA', 'PAT', 'Book Value', 'Target Price @ P/E', 'Target Price @ P/BV'): txt = f0(v)
            else: txt = fmt_by_block(blk, v) if v is not None else 'NA'
            set_text(t.cell(r - 3, c - first_col), txt)
        # '^' (not under coverage) is kept as in the user's sheet even where the estimates are the user's own

# ---------- slides 1-3: Comparison_1 ----------
MAP1 = {1: 5, 2: 6, 3: 7, 4: 8, 5: 9, 6: 10, 7: 11, 8: 12, 11: 15, 12: 16, 13: 17, 15: 20, 16: 21, 18: 23, 19: 24, 20: 25, 21: 26, 23: 28, 24: 29, 25: 30, 26: 31, 27: 32, 28: 33, 29: 34}
MAP2 = {1: 36, 2: 37, 4: 40, 5: 41, 6: 42, 7: 43, 10: 46, 11: 47, 12: 48, 13: 49, 14: 50, 17: 53, 18: 54}
MAP3 = {2: 59, 3: 60, 6: 63, 7: 64, 10: 67, 11: 68}
PCT = {7, 8, 15, 16, 18, 19, 20, 21, 23, 28}
def f1(tr, v, slide):
    if v is None: return None
    if isinstance(v, str):
        if slide == 2 and tr in (10, 11, 12, 13, 14): return '\uf0fc' if v.strip() == 'a' else ('\uf0fb' if v.strip() == 'r' else v)
        try: v = float(v)
        except ValueError: return v
    if slide == 1:
        if tr in PCT: return fp(v)
        if tr == 24: return f'{v:.1f} '
        if tr in (25, 29): return f'{v:.1f}'
        return f0(v)
    if slide == 2:
        if tr in (2, 5, 17): return fp(v)
        if tr == 4: return f0(v)
        return f0(v)
    return f'{v:.1f}x'
comps12 = list(OV.keys())
for si, mp in ((0, MAP1), (1, MAP2), (2, MAP3)):
    t = table(si)
    for tr, cr in mp.items():
        for j, k in enumerate(comps12):
            txt = f1(tr, C[f'{OV[k][0]}{cr}'].value, si + 1)
            if txt is not None: set_text(t.cell(tr, 2 + j), txt)
# BBG-only companies on slides 1-3: growth, RoE and valuation rows from PPT Slide
t3 = table(2); t1 = table(0)
for k in BBG_ONLY:
    j = comps12.index(k); r = srow_of(OV[k][1]); gv = lambda blk, y: num(S.cell(r, B[blk][y]).value)
    cg = lambda a_, b_, n: ((b_ / a_) ** (1 / n) - 1) if (a_ and b_ and a_ > 0 and b_ > 0) else None
    rows1 = {15: cg(gv('EBITDA', 'FY26'), gv('EBITDA', 'FY28E'), 2), 16: cg(gv('EBITDA', 'FY26'), gv('EBITDA', 'FY30E'), 4),
             18: cg(gv('PAT', 'FY26'), gv('PAT', 'FY28E'), 2), 19: cg(gv('PAT', 'FY26'), gv('PAT', 'FY30E'), 4),
             20: gv('RoE', 'FY26'), 21: gv('RoE', 'FY28E')}
    for tr, v in rows1.items(): set_text(t1.cell(tr, 2 + j), fp(v) if v is not None else 'NA')
    for tr, (blk, y) in {2: ('P/E', 'FY27E'), 3: ('P/E', 'FY28E'), 6: ('P/BV', 'FY27E'), 7: ('P/BV', 'FY28E'), 10: ('EV/EBITDA', 'FY27E'), 11: ('EV/EBITDA', 'FY28E')}.items():
        v = gv(blk, y); set_text(t3.cell(tr, 2 + j), 'NM' if (v is None or v < 0) else f'{v:.1f}x')
# slide 3 valuations and slide 1 dividend yield at current prices (same numbers as slides 5-6)
def _cg(a_, b_, n): return ((b_ / a_) ** (1 / n) - 1) if (a_ and b_ and a_ > 0 and b_ > 0) else None
for j, k in enumerate(comps12):
    if k in BBG_ONLY: continue
    d = D[k]
    for tr, v in {15: _cg(d['eb']['FY26'], d['eb']['FY28E'], 2), 16: _cg(d['eb']['FY26'], d['eb']['FY30E'], 4),
                  18: _cg(d['pat']['FY26'], d['pat']['FY28E'], 2), 19: _cg(d['pat']['FY26'], d['pat']['FY30E'], 4),
                  20: d['roe']['FY26'], 21: d['roe']['FY28E']}.items():
        set_text(t1.cell(tr, 2 + j), fp(v) if v is not None else 'NA')
for j, k in enumerate(comps12):
    if k in BBG_ONLY: continue
    v = D[k]['vals']
    for tr, key in ((2, ('P/E', 'FY27E')), (3, ('P/E', 'FY28E')), (6, ('P/BV', 'FY27E')), (7, ('P/BV', 'FY28E')), (10, ('EV/EBITDA', 'FY27E')), (11, ('EV/EBITDA', 'FY28E'))):
        x = v[key]; set_text(t3.cell(tr, 2 + j), 'NM' if (x is None or x < 0) else f'{x:.1f}x')
    dy = num(C[f'{OV[k][0]}28'].value)
    if dy is not None and D[k]['pm']: set_text(t1.cell(23, 2 + j), fp(dy * D[k]['pm'] / D[k]['cmp']))

# ---------- slide 7: current FY27E / FY28E multiples ----------
s7 = [sh for sh in P.slides[6].shapes if getattr(sh, 'has_table', False)]
alias = {'Acme Solar': 'Acme Solar', 'Adani Green': 'Adani Green', 'Adani power': 'Adani Power', 'CESC': 'CESC', 'JSW Energy': 'JSW Energy', 'NHPC': 'NHPC',
         'NTPC': 'NTPC', 'NTPC Green': 'NTPC Green', 'SJVN': 'SJVN', 'Tata Power': 'Tata Power', 'Torrent Power': 'Torrent Power'}
avg = {}
for tb, blk, f in ((s7[0].table, 'P/BV', lambda x: f'{x:.1f}'), (s7[1].table, 'EV/EBITDA', lambda x: f'{x:.0f}')):
    cols = {6: 'FY27E', 7: 'FY28E'}; acc = {6: [], 7: []}
    for ri in range(2, len(tb.rows)):
        nm = tb.cell(ri, 0).text.strip()
        if nm == 'Average':
            for c in (6, 7): set_text(tb.cell(ri, c), f(sum(acc[c]) / len(acc[c]))); avg[(blk, cols[c])] = sum(acc[c]) / len(acc[c])
            continue
        k = alias.get(nm)
        if k not in D and k not in BBG_ONLY: continue
        for c, y in cols.items():
            x = D[k]['vals'][(blk, y)] if k in D else num(S.cell(srow_of(OV[k][1]), B[blk][y]).value)
            if x is not None and x > 0: set_text(tb.cell(ri, c), f(x)); acc[c].append(x)
head = [sh for sh in P.slides[6].shapes if sh.is_placeholder and sh.has_text_frame and 'P/BV' in sh.text_frame.text][0]
set_text(head, f"The one-year forward average P/BV multiple for power utilities is now ~{avg[('P/BV', 'FY28E')]:.1f}x, down from a peak of ~3.3x in Mar'25, and average EV/EBITDA has moderated to ~{avg[('EV/EBITDA', 'FY28E')]:.0f}x from a peak of ~15x")
P.save(OUT)
json.dump({'log': log, 'caret_off': caret_off, 'avg': {f'{a}|{b}': v for (a, b), v in avg.items()},
           'price_gap': {k: (round(D[k]['cmp'], 1), round(D[k]['pm'], 1)) for k in D if abs(D[k]['pm'] / D[k]['cmp'] - 1) > 0.02}},
          open(OUT + '.json', 'w'), indent=1)
print('saved', OUT, '| estimate overrides', len(log), '| ^ removed', caret_off)
