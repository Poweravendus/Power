"""Slides 12-13: debt + cash flows (slide10.xml) and valuation (slide18.xml) – headline/source only (charts and tables in table10.py)."""
import sys
SRC = open(sys.path[0] + '/slide2.py').read().split('# ---------------- 2x2 frames')[0]
TEXT = {
    'slide10.xml': ('Balance sheet: ~Rs 283 bn of FY27–30E capex takes total debt to ~Rs 216 bn by FY30E; net debt/EBITDA peaks at ~2.5x in FY29E',
                    'Source: Company, Avendus Spark Research. Note: total debt = long- and short-term borrowings; FY27–30E capex and investments combined; totals include other minor items'),
    'slide18.xml': ('Valuation: 18x FY28E EV/EBITDA gives a TP of Rs 360 (~12% upside); the stock trades at 19.4x 12M forward, below its 23.9x average',
                    'Source: Bloomberg, Company, Avendus Spark Research. Note: TP of Rs 357 rounded to Rs 360; 12M forward EV/EBITDA on Bloomberg consensus, Jan-24 to Dec-26; target price = (multiple × EBITDA – prior-year net debt) / 2,330 mn shares'),
}
TEXT['slide19.xml'] = ('SOTP cross-check: Rs 372/share, ~3% above our Rs 360 TP; operating ports are ~75% of EV, growth projects add Rs 40/share after capex',
    'Source: Company, Avendus Spark Research. Note: EV discounted to FY28E at 11% CoE; growth projects net of capex after FY28E; ROCE post-tax (operating: latest year; projects: first full year). *Tuticorin, JNPT, Mangalore Cont., Kolkata CT, Ennore Bulk')
TEXT['slide20.xml'] = ('Ramayapatnam at a glance: ~81% built by the state; JSW spends Rs 75 bn to start operations in FY29E and plans to double capacity to 68 MTPA by FY33E',
    'Source: APMB, MoEFCC EAC minutes (Oct-21), CEA (FY26 coal imports), Rajya Sabha via media (Jul-26), Company, media reports, Avendus Spark Research. *Media reports. Note: FY27E+ spend, capacity, volumes and cargo split are our estimates')
TEXT['slide21.xml'] = ('Why the deal works for both sides: the state monetises a half-built port without more capital; JSW buys time, certainty and cheap room to grow',
    'Source: APMB (EoI, Oct-24), MoEFCC EAC minutes (Oct-21), media reports, Avendus Spark Research. Note: FY30E revenue share and per-MTPA capex are Avendus Spark estimates; map from APMB, not to scale')
TEXT['slide22.xml'] = ('Ramayapatnam projections: Rs 75 bn spent before COD, ~Rs 5 bn EBITDA in FY30E after the 10.08% revenue share; ROCE low until Phase II',
    'Source: Company, APMB, Avendus Spark Research. Note: all FY27E–FY32E figures are Avendus Spark estimates; capital employed = Phase I project cost of Rs 67 bn (ex-GST, excl. cash and Phase II work in progress)')
TEXT['slide23.xml'] = ('Before vs after the deal: +34 MTPA and +Rs 5 bn EBITDA in FY30E, Keni capex deferred; debt rises earlier (peak 2.5x EBITDA)',
    'Source: Company, Avendus Spark Research. Note: "before" = our model prior to the Ramayapatnam award; "after" = current model; FY27E–FY30E figures are Avendus Spark estimates; total debt = long- and short-term borrowings')
for fname, (head, src) in TEXT.items():
    g = {'__name__': 'slide10'}
    exec(SRC.replace("slide2.xml", fname), g)
    tree, NSP, NSA, t, path = g['tree'], g['NSP'], g['NSA'], g['t'], g['path']
    for sp in tree.iter(f'{{{NSP}}}sp'):
        for tn in sp.iter(f'{{{NSA}}}t'):
            if tn.text == 'xxx' or (tn.text or '').startswith(('Valuation:', 'Balance sheet:')):
                tn.text = head
            elif tn.text and tn.text.startswith('Source:'):
                tn.text = src
    t.write(path, xml_declaration=True, encoding='UTF-8', standalone=True)
print('slide10 ok')
