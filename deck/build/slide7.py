"""Slide 7: Keni vs Ramayapatnam asset economics – right-hand panel and text (table/charts in table7.py)."""
import sys
src = open(sys.path[0] + '/slide2.py').read().split('# ---------------- 2x2 frames')[0]
exec(src.replace("slide2.xml", "slide7.xml"))
nid[0] = 8000
RX, RY, RW, RH = 6.58, 1.36, 6.25, 5.525
shape('Right panel', RX, RY, RW, RH, fc='#FFFFFF', ln='accent1')
shape('Right header', RX, RY, RW, 0.39, para([('Pays more per tonne, earns less per tonne', 1100, True, '#FFFFFF')]), fc='accent1', ins=(72000, 18000))
for i, g in enumerate(('+44%', '–25%', '–7.7pp')):
    shape(f'Gap {i}', RX + 0.12 + i * 2.02, 4.3, 1.98, 0.24, para([(g, 1100, True, '#' + RED)], 'ctr'), ins=(0, 0))
bul = lambda lead, body: para([(lead + ' ', 1000, True), (body, 1000)], bullet=True, sb=500)
shape("Commentary", RX + 0.12, 4.62, RW - 0.24, 2.15,
      para([('Why returns are lower', 1100, True, 'accent1')]) +
      bul('Upfront premium:', 'the Rs 15 bn premium adds ~Rs 440/t of capital; the biggest drag, ~2.4pp of ROCE') +
      bul('Revenue share:', '10.08% to APMB takes ~Rs 60/t off EBITDA, ~1.7pp of ROCE') +
      bul('Lower margin:', '~60% before revenue share vs 65% at Keni') +
      bul('APMB’s 12%:', 'JSW funds all the capital but keeps 88% of profit; post-tax ROCE on JSW’s share is ~4.3%') +
      bul('Offsets:', 'earnings start ~3 years before Keni; Phase II costs only ~Rs 0.7 bn per MTPA'),
      fc='tint', anchor='t', ins=(45720, 45720))
for sp in tree.iter(f'{{{NSP}}}sp'):
    for tn in sp.iter(f'{{{NSA}}}t'):
        if tn.text == 'xxx':
            tn.text = 'The trade-off: Ramayapatnam Phase I earns ~5% post-tax ROCE vs ~13% at Keni, but starts ~3 years earlier'
        elif tn.text and tn.text.startswith('Source:'):
            tn.text = 'Source: Avendus Spark Research. Note: normalised steady state for both ports at 75% utilisation and FY32E prices (illustrative, not a model year); the SOTP uses first full-year volumes, so its ROCE is lower; capital employed ex-GST'
t.write(path, xml_declaration=True, encoding='UTF-8', standalone=True)
print('slide7 ok')
