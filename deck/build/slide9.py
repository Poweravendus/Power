"""Slide 7: Keni vs Ramayapatnam asset economics – right-hand panel and text (table/charts in table7.py)."""
import sys
src = open(sys.path[0] + '/slide2.py').read().split('# ---------------- 2x2 frames')[0]
exec(src.replace("slide2.xml", "slide9.xml"))
nid[0] = 10000
RX, RY, RW, RH = 6.58, 1.36, 6.25, 5.58
shape('Right panel', RX, RY, RW, RH, fc='#FFFFFF', ln='accent1')
shape('Right header', RX, RY, RW, 0.39, para([('Where each port’s EV goes (% of port EV, steady state)', 1100, True, '#FFFFFF')]), fc='accent1', ins=(72000, 18000))
bul = lambda lead, body: para([(lead + ' ', 1000, True), (body, 1000)], bullet=True, sb=500)
TILES = [('~Rs 160 bn', 'EV of each port at 18x: similar-sized businesses', 'accent1'),
         ('~32% of EV', 'goes to the state at Ramayapatnam (revenue share, premium, 12% equity); nil at Keni', '#' + RED),
         ('Rs 22 vs Rs 34', 'per share in present value (Mar-28): the earlier start narrows the gap, not closes it', 'accent1'),
         ('–34% vs –23%', 'fall in value per share at 15x: Ramayapatnam is more exposed to the multiple', '#' + RED)]
TW, TH, TX, TY = (RW - 0.24 - 0.12) / 2, (2.15 - 0.12) / 2, RX + 0.12, 4.68
for i, (big, small, col) in enumerate(TILES):
    x = TX + (i % 2) * (TW + 0.12); y = TY + (i // 2) * (TH + 0.12)
    shape(f'Value tile {i+1}', x, y, TW, TH,
          para([(big, 1600, True, col)], 'ctr') + para([(small, 850, False, '#000000')], 'ctr', sb=200),
          fc='tint', ln='accent1', geom='roundRect', adj=8000, ins=(54864, 27432))
for sp in tree.iter(f'{{{NSP}}}sp'):
    for tn in sp.iter(f'{{{NSA}}}t'):
        if tn.text == 'xxx':
            tn.text = 'Similar ports, different value capture: ~74% of Keni’s EV reaches JSW shareholders vs ~36% for Ramayapatnam'
        elif tn.text and tn.text.startswith('Source:'):
            tn.text = 'Source: Avendus Spark Research. Note: steady state at 75% utilisation, FY32E prices, 18x EV/EBITDA, undiscounted; Keni’s 65% margin is after its ~Rs 17/t royalty; APMB’s 12% applies to SPV equity (EV less 80% project debt); PV discounted to Mar-28 at 11.2%'
t.write(path, xml_declaration=True, encoding='UTF-8', standalone=True)
print('slide9 ok')
