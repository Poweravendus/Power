"""Slide 7: Keni vs Ramayapatnam asset economics – right-hand panel and text (table/charts in table7.py)."""
import sys
src = open(sys.path[0] + '/slide2.py').read().split('# ---------------- 2x2 frames')[0]
exec(src.replace("slide2.xml", "slide8.xml"))
nid[0] = 9000
RX, RY, RW, RH = 6.58, 1.36, 6.25, 5.525
shape('Right panel', RX, RY, RW, RH, fc='#FFFFFF', ln='accent1')
shape('Right header', RX, RY, RW, 0.39, para([('Per tonne, FY30E: Ramayapatnam charges more, pays more to the state, earns less', 1100, True, '#FFFFFF')]), fc='accent1', ins=(72000, 18000))
for i, g in enumerate(('+13%', '–9%', '4.3x')):
    shape(f'Gap {i}', RX + 0.12 + i * 2.02, 4.3, 1.98, 0.24, para([(g, 1100, True, '#' + RED)], 'ctr'), ins=(0, 0))
bul = lambda lead, body: para([(lead + ' ', 1000, True), (body, 1000)], bullet=True, sb=500)
shape("Commentary", RX + 0.12, 4.62, RW - 0.24, 2.15,
      para([('What this means for volumes', 1100, True, 'accent1')]) +
      bul('Krishnapatnam is near full:', '98% utilised in FY26; our estimates add only ~12 MTPA by FY30E, so new hinterland cargo needs new capacity') +
      bul('Cost gap is structural:', 'royalty of ~Rs 55/t vs ~Rs 13/t; Ramayapatnam cannot undercut on price for third-party coal') +
      bul('Entry cost is in line:', 'Rs 2.0 bn/MTPA vs Rs 2.1 bn/MTPA Adani paid for Krishnapatnam in 2020–21') +
      bul('Implication:', 'captive cargo (~50% of FY30E volumes) is the base; third-party volume at Rs 550/t is the swing factor'),
      fc='tint', anchor='t', ins=(45720, 45720))
for sp in tree.iter(f'{{{NSP}}}sp'):
    for tn in sp.iter(f'{{{NSA}}}t'):
        if tn.text == 'xxx':
            tn.text = 'Krishnapatnam wins on cost, scale and connectivity; Ramayapatnam relies on captive cargo and Krishnapatnam running near full'
        elif tn.text and tn.text.startswith('Source:'):
            tn.text = 'Source: Adani Ports, APMB, media reports, Avendus Spark Research. Note: Krishnapatnam FY26/FY30E are Avendus Spark estimates; Adani acquired 100% at an implied EV of Rs 136.75 bn (2020–21); Ramayapatnam EBITDA/capital at steady state (75% utilisation)'
t.write(path, xml_declaration=True, encoding='UTF-8', standalone=True)
print('slide8 ok')
