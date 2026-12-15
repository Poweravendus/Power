"""Slide 7: Keni vs Ramayapatnam asset economics – right-hand panel and text (table/charts in table7.py)."""
import sys
src = open(sys.path[0] + '/slide2.py').read().split('# ---------------- 2x2 frames')[0]
exec(src.replace("slide2.xml", "slide9.xml"))
nid[0] = 10000
RX, RY, RW, RH = 6.58, 1.36, 6.25, 5.58
shape('Right panel', RX, RY, RW, RH, fc='#FFFFFF', ln='accent1')
shape('Right header', RX, RY, RW, 0.39, para([('Where each port’s EV goes (% of port EV, steady state)', 1100, True, '#FFFFFF')]), fc='accent1', ins=(72000, 18000))
bul = lambda lead, body: para([(lead + ' ', 1000, True), (body, 1000)], bullet=True, sb=500)
shape('Value takeaway', RX + 0.12, 6.42, RW - 0.24, 0.42,
      para([('Rs 24.6 vs Rs 50.1 per share at steady state; ', 1050, True, '#000000'), ('Rs 22 vs Rs 34 in present value (Mar-28), as Ramayapatnam starts ~3 years earlier', 1050, False, '#000000')], 'ctr'),
      fc='tint', ln='accent1', ins=(54864, 18288))
for sp in tree.iter(f'{{{NSP}}}sp'):
    for tn in sp.iter(f'{{{NSA}}}t'):
        if tn.text == 'xxx':
            tn.text = 'Similar ports, different value capture: ~74% of Keni’s EV reaches JSW shareholders vs ~36% for Ramayapatnam'
        elif tn.text and tn.text.startswith('Source:'):
            tn.text = 'Source: Avendus Spark Research. Note: steady state at 75% utilisation, FY32E prices, 18x EV/EBITDA, undiscounted; Keni’s 65% margin is after its ~Rs 17/t royalty; APMB’s 12% applies to SPV equity (EV less 80% project debt); PV discounted to Mar-28 at 11.2%'
t.write(path, xml_declaration=True, encoding='UTF-8', standalone=True)
print('slide9 ok')
