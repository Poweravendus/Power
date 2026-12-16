"""Slide 7: hinterland map + why the deal works for both sides (near and long term) + the trade-off."""
import sys
src = open(sys.path[0] + '/asset.py').read().split('Y0, H0 = 1.33, 5.42')[0]
src = src.replace('"s = prs.slides[3]"', '"s = prs.slides[6]"')
exec(src)
RS = R_['N211'].value
rev30, rev32 = R_['S212'].value, R_['U212'].value
A_ = wb['Assumptions']
ph1, ph2 = A_['L1641'].value / 1000, A_['L1642'].value / 1000
Y0, H0 = 1.33, 5.42
# ---------------- left: hinterland map
MW = 3.3
x, y, w, h = panel(0.17, Y0, MW, H0, 'Hinterland (as per APMB)', 'H')
# panel frame/title must sit behind the XML-drawn map: move them to the back of the tree
for nm_ in ('H frame', 'H title'):
    sh_ = [q for q in s.shapes if q.name == nm_][0]; el = sh_._element; sp = el.getparent(); sp.remove(el); sp.insert(2, el)
ty = y + 3.72
text(x, ty, w, h - 3.4, [
    [('Primary: ', 9, True, DARK), ('Nellore, Prakasam, Guntur, Kurnool (AP); Nalgonda, Mahbubnagar, Ranga Reddy, Hyderabad (Telangana)', 9, False, TXT)],
    [('Secondary: ', 8.5, True, NAVY), ('Chittoor, Kadapa, Anantapur, Krishna (AP); border districts of Telangana, Maharashtra and Karnataka', 8.5, False, TXT)],
    [('Ports: ', 8.5, True, NAVY), ('Ramayapatnam sits ~90 km north of Adani\u2019s Krishnapatnam, which serves the same belt', 8.5, False, TXT)]], 'H text')

# ---------------- right: 2 x 2 grid
GX = 0.17 + MW + 0.15; GW = 12.83 - GX
LBL = 0.9; CW = (GW - LBL - 0.1) / 2
CX = [GX + LBL + 0.05, GX + LBL + 0.1 + CW]
hy = Y0
for i, (t, col) in enumerate((('What APMB / the state gets', RED), ('What JSW Infra gets', NAVY))):
    b = box(CX[i], hy, CW, 0.3, col, None, f'G head {i}')
    text(0, 0, 0, 0, [[(t, 10, True, WHITE)]], f'G head text {i}', anchor=MSO_ANCHOR.MIDDLE, shp=b, al=PP_ALIGN.CENTER)
bul = lambda lead, body: ('bullet', [(lead + ' ', 10, True, TXT), (body, 10, False, TXT)])
CELLS = {
 ('Near term', 0): [
   bul('Cash now:', 'Rs 15 bn upfront premium, half on conditions precedent (FY27E) and half at COD'),
   bul('No more state capital:', 'JSW funds the Rs 75 bn Phase I outlay (equipment, sheds, GST) and runs the port'),
   bul('Revenue from day one:', f'{RS:.2%} of gross revenue from COD, ~Rs {rev30 * RS / 1000:.1f} bn in FY30E; earlier if interim cargo starts before COD'),
   bul('A finished asset:', 'the ~81%-built port is completed and put to work instead of waiting for a buyer')],
 ('Near term', 1): [
   bul('Earnings ~3 years earlier:', 'COD in FY29E vs Keni (environmental clearance pending; we assume Dec-31E)'),
   bul('Execution de-risked:', 'breakwater, berths and road largely built by the state; land and approvals in place; JSW scope is mainly equipment'),
   bul('Captive cargo in hand:', '10–11 MTPA of Vijayanagar coking coal moves from Krishnapatnam to JSW’s own port'),
   bul('Cheaper debt:', 'a state shareholder supports lender appetite, ~10–20 bps on ~Rs 59 bn of debt')],
 ('Long term', 0): [
   bul('A revenue annuity:', f'{RS:.2%} of gross revenue for 30–50 years, 1.8x the next bid and ~4x Krishnapatnam’s ~2.7%'),
   bul('Equity upside without cash:', '12% non-dilutable stake through every phase to 138.5 MTPA, paid for in land'),
   bul('Industrial anchor:', 'BPCL’s 9 MMTPA refinery, a 25,000-job project and a gateway for central AP and Telangana')],
 ('Long term', 1): [
   bul('Land at Rs 1/acre:', '~2,550 acres released as the port grows (850 acres for Phase I), hard to assemble in bulk today'),
   bul('Cheap expansion:', f'Phase II adds ~34 MTPA for ~Rs {ph2:.1f} bn/MTPA vs Rs {ph1:.1f} bn/MTPA for Phase I, on the same breakwater and channel; path to 138.5 MTPA'),
   bul('More cargo with no capex:', 'group share rises as Vijayanagar adds ~5 MTPA; BPCL pays pilotage and towage at ~Rs 80–100/t on its own berth'),
   bul('A partner in approvals:', 'the state has skin in the game for future environmental clearances and expansions')],
}
ry = hy + 0.36; RH = [1.95, 2.0]
for r, lab in enumerate(('Near term', 'Long term')):
    yy = ry + sum(RH[:r]) + r * 0.06
    b = box(GX, yy, LBL, RH[r], LIGHT, None, f'G row {r}')
    text(0, 0, 0, 0, [[(lab, 10, True, NAVY)]], f'G row text {r}', anchor=MSO_ANCHOR.MIDDLE, shp=b, al=PP_ALIGN.CENTER)
    for c in range(2):
        box(CX[c], yy, CW, RH[r], None, NAVY if c else RED, f'G cell {r}{c}', lw=0.75)
        text(CX[c] + 0.05, yy + 0.04, CW - 0.1, RH[r] - 0.08, CELLS[(lab, c)], f'G cell text {r}{c}')
# ---------------- bottom strip: the trade-off
by = ry + sum(RH) + 0.12; bh = Y0 + H0 - by
b = box(GX, by, GW, bh, LIGHT, None, 'G tradeoff')
text(GX + 0.08, by + 0.03, GW - 0.16, bh - 0.06, [
    [('The trade-off: ', 10.5, True, RED), ('JSW pays for certainty. It gives up 10.08% of revenue and 12% of equity, so Phase I earns a ~5% post-tax ROCE (normalised) vs ~13% at Keni; '
      'in return it gets a ~81%-built port, earnings from FY29E and a cheap path to 138.5 MTPA', 10.5, False, TXT)]], 'G tradeoff text', anchor=MSO_ANCHOR.MIDDLE)
prs.save(sys.argv[1]); print('rationale ok')
