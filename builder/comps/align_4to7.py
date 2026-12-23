"""Pages 5-7: FY27E/FY28E P/E, P/BV, EV/EBITDA for the 12 Comparison_1 companies set to page 3's (Comparison_1) values.
 Also reports whether page 4 EBITDA/PAT and page 6 RoE/PAT CAGR tie with Comps Master."""
import sys, openpyxl
from pptx import Presentation
PPT, MASTER, OUT = sys.argv[1:4]
V = openpyxl.load_workbook(MASTER, data_only=True); C = V['Comparison_1']; O = V['Orderbook Orderinflow']
P = Presentation(PPT)
T = lambda si: [sh.table for sh in P.slides[si].shapes if getattr(sh, 'has_table', False)]
COLS = 'DEFGHIJKLMNO'
PREF = ['JSW', 'Torrent', 'Tata Power', 'Acme', 'Adani Green', 'Adani Power', 'CESC', 'NTPC Ltd', 'NTPC Green', 'NHPC', 'SJVN', 'Power Grid']
P7 = ['JSW Energy', 'Torrent Power', 'Tata Power', 'Acme Solar', 'Adani Green', 'Adani power', 'CESC', 'NTPC', 'NTPC Green', 'NHPC', 'SJVN', None]
OBP = {'JSW': 5, 'Torrent': 3, 'Tata Power': 4, 'Acme': 12, 'Adani Green': 13, 'Adani Power': 14, 'CESC': 7, 'NTPC Ltd': 6, 'NTPC Green': 11, 'NHPC': 8, 'SJVN': 9, 'Power Grid': 10}
def set_text(cell, txt):
    p = cell.text_frame.paragraphs[0]
    if p.runs:
        p.runs[0].text = txt
        for rr in p.runs[1:]: rr._r.getparent().remove(rr._r)
    else: p.add_run().text = txt
def row(t, pf): return next(r for r in range(2, len(t.rows)) if t.cell(r, 0).text.startswith(pf))
t4, t5, t6 = T(3)[0], T(4)[0], T(5)[0]
fx = lambda v: 'NM' if v < 0 else f'{v:.1f}x'
pc = lambda v: f'({abs(v)*100:.0f}%)' if v < 0 else f'{v*100:.0f}%'
chg = 0; notes = []
for j, pf in enumerate(PREF):
    col = COLS[j]; g = lambda r: C[f'{col}{r}'].value
    r5, r6, r4 = row(t5, pf), row(t6, pf), row(t4, pf)
    for t, rr, cc, val in ((t5, r5, 9, g(59)), (t5, r5, 10, g(60)), (t5, r5, 21, g(63)), (t5, r5, 22, g(64)), (t6, r6, 3, g(67)), (t6, r6, 4, g(68))):
        if isinstance(val, (int, float)):
            txt = fx(val)
            if t.cell(rr, cc).text != txt: set_text(t.cell(rr, cc), txt); chg += 1
    # checks (report only)
    pr = OBP[pf]
    for lab, orow, c4 in (('PAT', pr, (18, 19)), ('EBITDA', pr + 14, (12, 13))):
        for k, oc in enumerate('PQ'):
            mv = O[f'{oc}{orow}'].value
            if isinstance(mv, (int, float)):
                sv = float(t4.cell(r4, c4[k]).text.replace(',', '').replace('(', '-').replace(')', '') or 'nan')
                if abs(round(mv / 1000) - sv) > 1: notes.append(f'{pf}: page 4 {lab} {"FY27E" if k == 0 else "FY28E"} {sv:.0f} vs Comps Master {mv/1000:.1f}')
    for lab, cr, c6 in (('RoE FY27E', 25, 9), ('RoE FY28E', 26, 10), ('PAT CAGR FY26-28E', 23, 13)):
        v = g(cr)
        if isinstance(v, (int, float)) and t6.cell(r6, c6).text != pc(v):
            notes.append(f'{pf}: page 6 {lab} {t6.cell(r6, c6).text} set to page 1 {pc(v)}'); set_text(t6.cell(r6, c6), pc(v)); chg += 1
# page 7 current columns
t7 = T(6); avg = {}
for tb, k27, k28, f in ((t7[0], 63, 64, lambda x: f'{x:.1f}'), (t7[1], 67, 68, lambda x: f'{x:.0f}')):
    acc = {6: [], 7: []}
    for r in range(2, len(tb.rows)):
        nm = tb.cell(r, 0).text.strip()
        if nm == 'Average':
            for c in (6, 7): set_text(tb.cell(r, c), f(sum(acc[c]) / len(acc[c])))
            avg[k28] = sum(acc[7]) / len(acc[7]); continue
        if nm not in P7: continue
        col = COLS[P7.index(nm)]
        for c, cr in ((6, k27), (7, k28)):
            v = C[f'{col}{cr}'].value; set_text(tb.cell(r, c), f(v)); acc[c].append(v)
head = [sh for sh in P.slides[6].shapes if sh.is_placeholder and sh.has_text_frame and 'P/BV' in sh.text_frame.text][0]
set_text(head.text_frame.paragraphs[0].runs and head or head, '') if False else None
tf = head.text_frame; p0 = tf.paragraphs[0]
txt = f"The one-year forward average P/BV multiple for power utilities is now ~{avg[64]:.1f}x, down from a peak of ~3.3x in Mar'25, and average EV/EBITDA has moderated to ~{avg[68]:.0f}x from a peak of ~15x"
p0.runs[0].text = txt
for rr in p0.runs[1:]: rr._r.getparent().remove(rr._r)
P.save(OUT); print('multiples changed on pages 5-6:', chg); print('page 7 headline:', txt)
print('ties to check:'); [print('  ', n) for n in notes] if notes else print('   none - all tie')
