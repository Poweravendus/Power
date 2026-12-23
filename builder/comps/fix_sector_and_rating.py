"""(a) Comps Master: Adani Power credit rating -> ICRA AA+ (upgraded Nov-26; CARE AA+ Aug-26, IND AA+ Sep-26).
 (b) Power Sector Comps 'Market Values' (pasted Bloomberg values): ACME MCap on post-QIP 705.985mn shares; EV = MCap + FY26 net debt (ACME model);
     cached values of the 'PPT Slide' / 'Model Estimates' cells that read them updated too."""
import sys
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/patch')
from xlsxpatch import Book, q
from lxml import etree
MS, MS_OUT, SC, SC_OUT = sys.argv[1:5]
b = Book(MS); st = b.get_cell('Comparison_1', 'I54')
b.set_cell('Comparison_1', 'I54', string='ICRA AA+', style=st.get('s') if st is not None else None); b.save(MS_OUT); print('Comps Master I54 -> ICRA AA+')
s = Book(SC)
cmp_ = 401.35; mcap = cmp_ * 705.985 / 1000; ev = mcap + 128.29958
def val(sheet, ref, v):
    c = s.get_cell(sheet, ref); f = c.find(q('f')); sty = c.get('s')
    if f is not None:   # keep the formula, refresh the cached value
        old = c.find(q('v'))
        if old is not None: c.remove(old)
        if 't' in c.attrib: del c.attrib['t']
        e = etree.SubElement(c, q('v')); e.text = repr(float(v))
    else: s.set_cell(sheet, ref, value=v, style=sty)
    print(f'  {sheet} {ref} -> {v:.2f}' + (' (formula kept)' if f is not None else ''))
val('Market Values', 'E25', mcap); val('Market Values', 'F25', ev)
val('PPT Slide', 'D6', mcap); val('PPT Slide', 'E6', ev); val('Model Estimates', 'F17', mcap)
s.save(SC_OUT)
