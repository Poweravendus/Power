"""Final deck (17-Dec-26): CMP Rs 320 everywhere; Mcap/EV/multiples re-based; SOTP slide from the final model's SOTP sheet."""
import sys, openpyxl
from pptx import Presentation
P = '/root/.claude/uploads/2c0b58ce-5fd3-51e5-88c1-06a103f7e73a/5da63d4c-JSW_Infra_2.xlsx'
wb = openpyxl.load_workbook(P, data_only=True); F = wb['NewFinSumm']; C = wb['Consol']; V = wb['Valuation']; S = wb['SOTP']
CMP0 = V['C2'].value; SH = 2330; CMP = 320.0
MC0, MC = CMP0 * SH, CMP * SH; dMC = MC0 - MC; k = CMP / CMP0
prs = Presentation(sys.argv[1])
def st(cell_or_shape, txt):
    tf = cell_or_shape.text_frame; p = tf.paragraphs[0]
    if p.runs:
        p.runs[0].text = txt
        for r in p.runs[1:]: r._r.getparent().remove(r._r)
    else: p.add_run().text = txt
    for q in tf.paragraphs[1:]: q._p.getparent().remove(q._p)
LOG = []
def chg(where, old, new):
    if old != new: LOG.append(f'{where}: {old!r} -> {new!r}')
# ---------- slide 2: CMP box, market cap
fp = prs.slides[1]
for sh in fp.shapes:
    if sh.name == 'CMP': chg('S2 CMP', sh.text_frame.text, 'Rs. 320'); st(sh, 'Rs. 320')
    if sh.name == 'KeyStockDataTable':
        for r in sh.table.rows:
            if r.cells[0].text.strip() == 'Market Cap':
                old = r.cells[1].text
                fx = 740 / 7.774                                   # INR/USD implied by the existing cell (to be confirmed)
                new = f'Rs. {MC / 1000:,.0f}bn (${MC / fx:,.0f}mn)'
                chg('S2 Mcap', old, new); st(r.cells[1], new)
# ---------- slide 3: valuation summary, JSW row (Mcap, EV)
for sh in prs.slides[2].shapes:
    if sh.has_table:
        for r in sh.table.rows:
            if r.cells[0].text.strip() == 'JSW Infra' and r.cells[1].text.strip() in ('320', '321', '322', '320.5'):
                nd26 = C.cell(233, 15).value
                vals = {1: '320', 2: f'{MC / 1e6 * 1000 / 1000:,.0f}' if False else f'{MC / 1000:,.0f}', 3: f'{(MC + nd26) / 1000:,.0f}'}
                for ci, v in vals.items(): chg(f'S3 col{ci}', r.cells[ci].text, v); st(r.cells[ci], v)
            if r.cells[0].text.strip() == 'JSW Infra' and len(r.cells) >= 16 and r.cells[1].text.strip() == '5.5':
                pass
# P/E and EV/EBITDA for JSW (FY24-FY28E) re-based to Rs 320; check rounding changes
pe = [V.cell(23, c).value * k for c in range(4, 9)]
eve = [V.cell(30, c).value - dMC / V.cell(29, c).value for c in range(4, 9)]
for sh in prs.slides[2].shapes:
    if sh.has_table:
        rows = list(sh.table.rows)
        for r in rows:
            if r.cells[0].text.strip() == 'JSW Infra' and r.cells[1].text.strip() == '5.5':
                for j, v in enumerate(pe): cell = r.cells[6 + j]; new = f'{v:,.0f}'; chg(f'S3 PE{j}', cell.text, new); st(cell, new)
                for j, v in enumerate(eve): cell = r.cells[11 + j]; new = f'{v:,.0f}'; chg(f'S3 EVE{j}', cell.text, new); st(cell, new)
# ---------- slide 10: valuation table CMP row + headline
s10 = prs.slides[9]
for sh in s10.shapes:
    if sh.has_table:
        for r in sh.table.rows:
            if r.cells[0].text.startswith('At CMP of Rs.'):
                chg('S10 label', r.cells[0].text, 'At CMP of Rs. 320/share'); st(r.cells[0], 'At CMP of Rs. 320/share')
                ncols = len(r.cells)
                vals = [V.cell(30, c).value - dMC / V.cell(29, c).value for c in range(4, 11)]
                for j, v in enumerate(vals[-(ncols - 2):]):
                    cell = r.cells[2 + j]; new = f'{v:,.0f}'; chg(f'S10 EVE{j}', cell.text, new); st(cell, new)
    if sh.is_placeholder and sh.has_text_frame and sh.text_frame.text.startswith('Valuation: 18x'):
        f28 = V.cell(30, 8).value - dMC / V.cell(29, 8).value; f29 = V.cell(30, 9).value - dMC / V.cell(29, 9).value
        new = f'Valuation: 18x FY28E EV/EBITDA gives a TP of Rs 360 (12% upside); at CMP, the stock trades at {f28:.1f}x FY28E and {f29:.1f}x FY29E EV/EBITDA on our estimates'
        chg('S10 head', sh.text_frame.text, new); st(sh, new)
# ---------- slide 12: finsum valuation metrics (FY26..FY29E = NewFinSumm cols 11..14; table cols 5..8)
FC = range(11, 15)
g = lambda r: [F.cell(r, c).value for c in FC]
rev, ebitda = g(5), g(7)
ev = [x - dMC for x in g(79)]
VM = {'Market cap (Rs.mn)': ([MC] * 4, 0), 'P/E (x)': ([x * k for x in g(77)], 0), 'P/Sales (x)': ([MC / x for x in rev], 1),
      'EV (Rs.mn) (ex-CWIP)': (ev, 0), 'EV/ EBITDA (x)': ([e / b for e, b in zip(ev, ebitda)], 0),
      'EV/ OCF(x)': ([e / (o0 / r0) for e, o0, r0 in zip(ev, g(79), g(81))], 0), 'FCF Yield (%)': ([x * MC0 / MC * 100 for x in g(82)], 1),
      'Price to BV (x)': ([x * k for x in g(83)], 1), 'Dividend yield (%)': ([x / k * 100 for x in g(86)], 1)}
for sh in prs.slides[11].shapes:
    if sh.has_table:
        sec = None
        for r in sh.table.rows:
            lab = ' '.join(r.cells[0].text.split())
            if lab == 'Valuation metrics': sec = lab; continue
            if sec and lab in VM:
                vals, d = VM[lab]
                for j, v in enumerate(vals):
                    cell = r.cells[5 + j]; new = f'{v:,.{d}f}'; chg(f'S12 {lab} {j}', cell.text, new); st(cell, new)
# ---------- slide 15: SOTP
v = lambda c: S[c].value
TOT = v('M44')
def fmt(x, d=1):
    if x is None: return ''
    s_ = f'{abs(x):,.{d}f}'; return f'({s_})' if x < 0 else s_
ROWMAP = {'Jaigarh': 16, 'Slurry pipeline (Phase I)': 30, 'Jatadhar': 29, 'Dharamtar': 17, 'Goa (South West Port)': 18, 'Fujairah liquid storage': 26,
          'Paradip East Quay Coal': 20, 'Standalone (JSW Infrastructure)': 15, 'Mangalore Coal': 23, 'Paradip Iron Ore': 19, 'Ennore Coal': 21, 'PNP Port': 25,
          'Ramayapatnam Phase I': 37, 'Keni': 38, 'Oman': 36, 'Murbe': 35, 'Kolkata Container Terminal 2': 34, 'C. JSW Logistics': 41}
OTH = [27, 28, 24, 31, 22]
s15 = prs.slides[14]
for sh in s15.shapes:
    if sh.has_table:
        for r in sh.table.rows:
            lab = r.cells[0].text.strip(); cells = r.cells
            def setc(i, txt):
                chg(f'S15 {lab} c{i}', cells[i].text, txt); st(cells[i], txt)
            if lab in ROWMAP:
                rr = ROWMAP[lab]
                setc(3, fmt(v(f'E{rr}') / 1000)); setc(4, f"{v(f'F{rr}'):g}x"); setc(5, str(v(f'H{rr}')))
                setc(7, fmt(v(f'M{rr}') / 1000)); setc(8, fmt(v(f'N{rr}'))); setc(9, f"{v(f'M{rr}') / TOT:.0%}")
                if v(f'P{rr}') is not None: setc(10, f"{v(f'P{rr}'):.0%}")
            elif lab.startswith('Other terminals'):
                setc(3, fmt(sum(v(f'E{x}') for x in OTH) / 1000)); setc(7, fmt(sum(v(f'M{x}') for x in OTH) / 1000))
                setc(8, fmt(sum(v(f'N{x}') for x in OTH))); setc(9, f"{sum(v(f'M{x}') for x in OTH) / TOT:.0%}")
            elif lab.startswith('Total operating'):
                setc(3, fmt(v('E32') / 1000)); setc(7, fmt(v('M32') / 1000)); setc(8, fmt(v('N32'))); setc(9, f"{v('M32') / TOT:.0%}")
            elif lab.startswith('Total growth'):
                setc(3, fmt(v('E39') / 1000)); setc(7, fmt(v('M39') / 1000)); setc(8, fmt(v('N39'))); setc(9, f"{v('M39') / TOT:.0%}")
            elif lab.startswith('Total enterprise'):
                setc(3, fmt(v('E44') / 1000)); setc(7, fmt(v('M44') / 1000)); setc(8, fmt(v('N44')))
            elif lab.startswith('Less: net debt'):
                setc(7, fmt(-v('M45') / 1000)); setc(8, fmt(-v('N45')))
            elif lab.startswith('Less: minority'):
                setc(7, fmt(-v('M46') / 1000)); setc(8, fmt(-v('N46')))
            elif lab.startswith('SOTP equity'):
                setc(7, fmt(v('M47') / 1000)); setc(8, fmt(v('N49')))
            elif lab.startswith('Upside vs CMP'):
                setc(0, 'Upside vs CMP of Rs 320'); setc(8, f"{v('N49') / CMP - 1:.0%}")
    if sh.is_placeholder and sh.has_text_frame and sh.text_frame.text.startswith('SOTP cross-check'):
        new = (f"SOTP cross-check: Rs {v('N49'):.0f}/share, in line with our Rs 360 TP; operating ports are about {v('M32') / TOT:.0%} of EV, "
               f"growth projects add Rs {v('N39'):.0f}/share after capex")
        chg('S15 head', sh.text_frame.text, new); st(sh, new)
prs.save(sys.argv[2]); print('\n'.join(LOG)); print(len(LOG), 'changes')
