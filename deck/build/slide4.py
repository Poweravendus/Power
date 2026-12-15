"""Slide 4: change in estimates – frames, headers, stat boxes (charts added in charts4.py)."""
import sys
src = open(sys.path[0] + '/slide2.py').read().split('# ---------------- 2x2 frames')[0]
exec(src.replace("slide2.xml", "slide4.xml"))
nid[0] = 7000
Q = {'TL': (0.17, 1.36, 6.25, 2.83), 'TR': (6.58, 1.36, 6.25, 2.83),
     'BL': (0.17, 4.33, 6.25, 2.86), 'BR': (6.58, 4.33, 6.25, 2.86)}
D = {  # header, big stat, stat label
 'TL': ('Capacity: +34 MTPA (+9%) in FY30E as Ramayapatnam Phase I starts', '+9.1%', 'FY30E capacity vs previous estimate'),
 'TR': ('Volume: +18.7 MT (+8%) in FY30E at 55% utilisation of Phase I', '+8.2%', 'FY30E volume vs previous estimate'),
 'BL': ('Revenue: +Rs 10.3 bn (+6%) in FY30E at ~Rs 550/t', '+6.3%', 'FY30E revenue vs previous estimate'),
 'BR': ('EBITDA: +Rs 5.1 bn (+7%) in FY30E at a 50% margin after revenue share', '+7.2%', 'FY30E EBITDA vs previous estimate'),
}
for k, (x, y, w, h) in Q.items():
    hd, big, lbl = D[k]
    shape(f'Quadrant {k}', x, y, w, h, fc='#FFFFFF', ln='accent1')
    shape(f'Quadrant Header {k}', x, y, w, 0.39, para([(hd, 1100, True, '#FFFFFF')]), fc='accent1', ins=(72000, 18000))
    shape(f'Stat {k}', x + 4.6, y + 0.95, 1.5, 1.0,
          para([(big, 1600, True, 'accent1')], 'ctr') + para([(lbl, 750)], 'ctr'),
          fc='#FFFFFF', ln='accent1', geom='roundRect', adj=10000, ins=(27432, 9144))
for sp in tree.iter(f'{{{NSP}}}sp'):
    for tn in sp.iter(f'{{{NSA}}}t'):
        if tn.text == 'xxx':
            tn.text = 'Change in estimates: Ramayapatnam adds 9% to FY30E capacity and ~7% to FY30E EBITDA'
        elif tn.text and tn.text.startswith('Source:'):
            tn.text = 'Source: Avendus Spark Research. Note: Previous estimate = before the Ramayapatnam award; shaded = Ramayapatnam contribution; FY29E estimates unchanged as the port starts in Mar-29E'
t.write(path, xml_declaration=True, encoding='UTF-8', standalone=True)
print('slide4 ok')
