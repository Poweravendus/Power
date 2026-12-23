"""Demand-supply model: apply the PSP reclassification (3,845.6MW legacy on-stream PSPs that do not pump = hydro) to FY20-FY26 too,
so FY27E no longer steps down. Hydro history is total large hydro minus PSP, so it picks the 3,845.6MW up automatically."""
import sys
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/patch')
from xlsxpatch import Book
SRC, OUT = sys.argv[1:3]
b = Book(SRC); S = 'Model with Storage'
def f(ref, formula):
    st = b.get_cell(S, ref); b.set_cell(S, ref, formula=formula, style=st.get('s') if st is not None else None)
for col in 'V W X Y Z AA'.split(): f(f'{col}125', '4500-3845.6')
f('AB125', '4595.6+2580-3845.6')
f('AC125', 'AB125+AC184')
f('AC119', 'AB119+AC178')
f('AD199', 'AVERAGE(X199:AB199)')
log = [
 ('V125:AA125', '4500 typed (each year)', '=4500-3845.6 (654.4)'),
 ('AB125', '=4595.6+2580 (7,175.6)', '=4595.6+2580-3845.6 (3,330)'),
 ('AC125', '=AB125+AC184-3845.6 (3,580)', '=AB125+AC184 (3,580, unchanged)'),
 ('AC119', '=AB119+AC178+3845.6', '=AB119+AC178 (value unchanged)'),
 ('AD199', '=AVERAGE(X199:AB199)*AB119/(AB119+3845.6)', '=AVERAGE(X199:AB199) (history PLFs now on the PSP-incl. hydro base)'),
]
why = ("PSP reclassification (item 3b, 20-Dec) applied to history as well: the 3,845.6MW of legacy on-stream PSPs that do not pump "
       "(Kadana, Sardar Sarovar, Ghatghar, Bhira, Srisailam, Kadamparai, Nagarjunasagar) count as hydro in every year, so PSP no longer "
       "steps down in FY27E and FY27E evening supply no longer half-counts them as storage")
sh = b.sheet('Change_Log')
import re
from xlsxpatch import q
rows = [int(c.get('r')[1:]) if c.get('r')[1:].isdigit() else 0 for c in sh.iter(q('c')) if re.match(r'^B\d+$', c.get('r') or '')]
r0 = max(rows) + 1; n0 = r0 - 3
for i, (cell, old, new) in enumerate(log):
    r = r0 + i
    for col, val in zip('BCDEFGHI', [str(n0 + i), S, cell, old, new, why, 'DK, 23-Dec-26', '23-Dec-2026']):
        if col == 'B': b.set_cell('Change_Log', f'{col}{r}', value=n0 + i)
        else: b.set_cell('Change_Log', f'{col}{r}', string=val)
b.save(OUT); print('logged rows', r0, '-', r0 + len(log) - 1)
