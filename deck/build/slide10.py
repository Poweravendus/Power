"""Slide 10: consolidated cash flows and valuation – headline/source only (tables in table10.py)."""
import sys
src = open(sys.path[0] + '/slide2.py').read().split('# ---------------- 2x2 frames')[0]
exec(src.replace("slide2.xml", "slide10.xml"))
for sp in tree.iter(f'{{{NSP}}}sp'):
    for tn in sp.iter(f'{{{NSA}}}t'):
        if tn.text == 'xxx':
            tn.text = 'Valuation: 18x FY28E EV/EBITDA gives a TP of Rs 360 (~13% upside); ~Rs 283 bn of FY27–30E capex keeps FCFF negative until FY30E'
        elif tn.text and tn.text.startswith('Source:'):
            tn.text = 'Source: Bloomberg, Company, Avendus Spark Research. Note: TP of Rs 357 rounded to Rs 360; 12M forward EV/EBITDA on Bloomberg consensus, Jan-24 to Dec-26; EV/EBITDA-based target price = (multiple × EBITDA – prior-year net debt) / 2,330 mn shares; CMP Rs 318'
t.write(path, xml_declaration=True, encoding='UTF-8', standalone=True)
print('slide10 ok')
