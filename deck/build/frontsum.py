"""User deck v2, slide 2: lead summary paragraph + four sections with bulleted points (slides 4, 5, 6-7, 7-8)."""
import sys, copy
from pptx import Presentation
from lxml import etree
A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
SZ_LEAD, SZ_HEAD, SZ_BUL = 1100, 1100, 1050
prs = Presentation(sys.argv[1]); sh = [x for x in prs.slides[1].shapes if x.name == 'Content Placeholder 76'][0]
tb = sh.text_frame._txBody
ps = tb.findall(f'{{{A}}}p')
ppr0 = copy.deepcopy(ps[0].find(f'{{{A}}}pPr'))
for p in ps: tb.remove(p)
def para(runs, kind):
    p = etree.SubElement(tb, f'{{{A}}}p'); pp = copy.deepcopy(ppr0); p.append(pp)
    if kind == 'bullet':
        pp.set('marL', '171450'); pp.set('indent', '-171450')
        sb = pp.find(f'{{{A}}}spcBef'); sb[0].set('val', '100'); pp.find(f'{{{A}}}spcAft')[0].set('val', '100')
        bf = etree.SubElement(pp, f'{{{A}}}buFont'); bf.set('typeface', 'Arial')
        etree.SubElement(pp, f'{{{A}}}buChar').set('char', '•')
    elif kind == 'head':
        pp.find(f'{{{A}}}spcBef')[0].set('val', '500'); pp.find(f'{{{A}}}spcAft')[0].set('val', '100')
    for text, bold, scheme, sz in runs:
        r = etree.SubElement(p, f'{{{A}}}r'); rp = etree.SubElement(r, f'{{{A}}}rPr'); rp.set('lang', 'en-US'); rp.set('sz', str(sz)); rp.set('b', '1' if bold else '0'); rp.set('dirty', '0')
        sf = etree.SubElement(rp, f'{{{A}}}solidFill'); etree.SubElement(sf, f'{{{A}}}schemeClr').set('val', scheme)
        etree.SubElement(r, f'{{{A}}}t').text = text
LEAD = ("JSW Infra has won a 30-year (extendable by 20) concession for Ramayapatnam, a state-built deep-water port in Andhra Pradesh that is ~81% complete, "
        "with 34 MTPA of Phase-I capacity scalable to 138.5 MTPA. For a Rs. 15bn premium, a 10.08% revenue share and a 12% stake for APMB (paid in land), JSW gets a "
        "de-risked asset that earns from FY30E, ~3 years before Keni, anchored by its own Vijayanagar coking coal. It spends Rs. 75bn to start operations in Mar-29E "
        "and plans to double capacity to 68 MTPA by FY33E for a further Rs. 25bn. The deal lifts FY30E EBITDA by ~Rs. 5bn (+7%) and our FY30E value by ~Rs. 29/share (+6%) at 18x, "
        "and value builds as Phase II fills. Our FY28E estimates, the basis of our valuation, are virtually unchanged (18x FY28E EV/EBITDA gives Rs. 357 vs Rs. 360 before the deal), "
        "so we retain our TP of Rs. 360. With ~12% upside from the CMP, below our 15% threshold for BUY, we maintain ADD.")
SECTIONS = [
 ('Ramayapatnam at a glance: a state-built port with captive cargo', [
   ('Built by the state: ', '~81% physical progress (breakwater 98%, berths 95%, dredging 69%, rail link 30%) on a Rs. 49bn state budget; land acquired and resettlement done by the state'),
   ('Deal terms: ', 'JSW 88% / APMB 12%; 10.08% of gross revenue to APMB (1.8x the next bid); Rs. 15bn premium, half on conditions precedent and half at COD'),
   ('JSW’s plan: ', 'Rs. 75bn (premium, Rs. 52bn equipment capex, Rs. 8bn GST) for 34 MTPA by Mar-29E; Phase II adds ~34 MTPA for ~Rs. 25bn in FY31–32E'),
   ('Cargo: ', '~50% captive (10–11 MTPA of Vijayanagar coking coal, +5 MTPA with expansion); third party from hinterland power plants (~5.4 MT of coal imports), cement, granite and agri; marine fees of ~Rs. 80–100/t from BPCL’s planned refinery'),
   ('Concerns: ', '(i) lower profitability than Keni: ~5% post-tax ROCE at maturity vs ~13%, after the 10.08% revenue share; (ii) competition from Adani\u2019s Krishnapatnam, ~90 km south in the same hinterland, '
                  'with a ~2.7% royalty and room to undercut on price; (iii) high Phase-I capex of ~Rs. 2.0bn/MTPA vs ~Rs. 1.4bn at Keni; (iv) Phase I takes only 80,000 DWT vessels (no Capesize), '
                  'the rail link is ~30% built, and leverage peaks at 2.5x net debt/EBITDA in FY29E')]),
 ('Why the deal works for both sides', [
   ('The state: ', 'monetises a half-built port without more capital: Rs. 15bn upfront, 10.08% of revenue for 30–50 years (~4x Krishnapatnam’s ~2.7%) and a 12% stake through every phase'),
   ('JSW: ', 'earnings ~3 years earlier than Keni, de-risked execution, land at Rs. 1/acre, cheaper debt with the state as a partner, and Phase II at ~Rs. 0.7bn/MTPA vs Rs. 2.0bn for Phase I'),
   ('The trade-off: ', 'Phase I earns ~5% post-tax ROCE at maturity vs ~13% at Keni; JSW is paying for time and certainty')]),
 ('Projections and balance sheet: Rs. 75bn out before the first tonne', [
   ('FY30E: ', '18.7 MT at Rs. 550/t gives Rs. 10.3bn revenue and Rs. 5.1bn EBITDA after the 10.08% revenue share (50% margin, ~Rs. 55/t to the state)'),
   ('Returns: ', 'pre-tax ROCE of 3–5% in FY30–32E on the Rs. 67bn project cost, rising with volumes and Phase II'),
   ('Funding: ', '~80% project debt (Rs. 59bn at COD, Rs. 72bn by FY32E with Phase II); Keni capex moves out to FY30E'),
   ('Leverage: ', 'group debt rises to Rs. 216bn by FY30E (vs Rs. 162bn before the deal); net debt/EBITDA peaks at 2.5x in FY29E, a year earlier than before')]),
 ('Earnings and value: accretive from FY30E', [
   ('More earnings sooner: ', '+34 MTPA, +18.7 MT and +Rs. 5.1bn EBITDA in FY30E vs our pre-deal estimates'),
   ('Higher value: ', 'FY30E value per share rises from Rs. 504 to Rs. 533 at 18x (+Rs. 29, +6%); +Rs. 11 at 10x to +Rs. 33 at 20x, and accretive at any multiple above ~5x'),
   ('Long term: ', 'Ramayapatnam EBITDA rises to ~Rs. 14bn by FY40E as Phase II fills; adjusting for Keni’s deferral and APMB’s 12%, the core FY30E gain is ~Rs. 20/share')]),
]
para([(LEAD, True, 'accent1', SZ_LEAD)], 'lead')
for i, (head, bullets) in enumerate(SECTIONS, 1):
    para([(f'{i}. {head}', True, 'accent1', SZ_HEAD)], 'head')
    for lead, body in bullets:
        para([(lead, True, 'tx1', SZ_BUL), (body, False, 'tx1', SZ_BUL)], 'bullet')
for p in prs.slides[1].shapes:
    pass
prs.save(sys.argv[1]); print('frontsum ok')
