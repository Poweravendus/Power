"""User deck, slide 2: lead paragraph + one section heading + prose paragraphs with run-in headings (house format); CMP/TP/Rating boxes."""
import sys, copy
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from lxml import etree
A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
SZ = int(sys.argv[2]) if len(sys.argv) > 2 else 1100
prs = Presentation(sys.argv[1]); fp = prs.slides[1]
sh = [x for x in fp.shapes if x.name == 'Content Placeholder 76'][0]
tb = sh.text_frame._txBody
ps = tb.findall(f'{{{A}}}p'); ppr0 = copy.deepcopy(ps[0].find(f'{{{A}}}pPr'))
for k in ('marL', 'indent'):
    if k in ppr0.attrib: del ppr0.attrib[k]
for t in ('buFont', 'buChar'):
    for e in ppr0.findall(f'{{{A}}}{t}'): ppr0.remove(e)
for p in ps: tb.remove(p)
def para(runs, before=300):
    p = etree.SubElement(tb, f'{{{A}}}p'); pp = copy.deepcopy(ppr0); p.append(pp)
    pp.find(f'{{{A}}}spcBef')[0].set('val', str(before)); pp.find(f'{{{A}}}spcAft')[0].set('val', '200')
    etree.SubElement(pp, f'{{{A}}}buNone')
    for text, b, i, u, scheme in runs:
        r = etree.SubElement(p, f'{{{A}}}r'); rp = etree.SubElement(r, f'{{{A}}}rPr'); rp.set('lang', 'en-US'); rp.set('sz', str(SZ))
        rp.set('b', '1' if b else '0'); rp.set('i', '1' if i else '0')
        if u: rp.set('u', 'sng')
        rp.set('dirty', '0')
        sf = etree.SubElement(rp, f'{{{A}}}solidFill'); etree.SubElement(sf, f'{{{A}}}schemeClr').set('val', scheme)
        etree.SubElement(r, f'{{{A}}}t').text = text
LEAD = ("JSW Infra has won a 30-year (extendable by 20) concession for Ramayapatnam, a state-built deep-water port in Andhra Pradesh that is 81% complete, "
        "with 34 MTPA of Phase-I capacity scalable to 138.5 MTPA. For a Rs. 15bn premium, a 10.08% revenue share and a 12% stake for APMB (paid in land), JSW gets a "
        "de-risked asset that earns from FY30E, about three years before Keni, anchored by its own Vijayanagar coking coal. It spends Rs. 75bn to start operations in Mar-29E "
        "and plans to double capacity to 68 MTPA by FY33E for another Rs. 25bn. The deal lifts FY30E EBITDA by Rs. 5bn (+7%) and our FY30E value by Rs. 29/share (+6%) at 18x. "
        "Our FY28E estimates, the basis of our valuation, are virtually unchanged, so we retain our TP of Rs. 360 (18x FY28E EV/EBITDA) and, with 12% upside, maintain ADD. "
        "Over a three-year period, we see the stock potentially valued at Rs. 533/share at 18x FY30E EV/EBITDA (Rs. 504 before the deal), "
        "a return of about 67% from the CMP including a cumulative dividend of Rs. 3/share.")
HEAD = 'A state-built port that brings earnings forward, at the cost of lower returns'
PARAS = [
 ('Ramayapatnam at a glance', "The state has completed 81% of the port (breakwater 98%, berths 95%, dredging 69%, rail link 30%) on a Rs. 49bn budget and has acquired the land. "
  "JSW holds 88% and APMB 12%; APMB receives 10.08% of gross revenue, 1.8x the next bid, plus a Rs. 15bn premium, half on conditions precedent and half at COD. "
  "JSW spends Rs. 75bn (premium, Rs. 52bn of equipment and Rs. 8bn of GST) to start 34 MTPA by Mar-29E, and Phase II adds 34 MTPA for Rs. 25bn in FY31–32E. "
  "About half the cargo is captive, 10–11 MTPA of Vijayanagar coking coal rising by 5 MTPA with expansion; the rest comes from hinterland power plants (5.4 MT of coal imports in FY26), "
  "cement, granite and agri, plus marine fees of Rs. 80–100/t from BPCL’s planned refinery."),
 ('Concerns', "Phase I earns a post-tax ROCE of about 5% at maturity against 13% at Keni, after the 10.08% revenue share. Adani’s Krishnapatnam, 90 km south in the same hinterland, "
  "pays a royalty of about 2.7% and can cut prices. Phase-I capex of Rs. 2.0bn/MTPA is also higher than Keni’s Rs. 1.4bn."),
 ('Why the deal works for both sides', "The state monetises a half-built port without more capital: Rs. 15bn upfront, 10.08% of revenue for 30–50 years (about 4x Krishnapatnam’s) and a 12% stake. "
  "JSW gets earnings three years before Keni, de-risked execution, land at Rs. 1/acre, cheaper debt and Phase II at Rs. 0.7bn/MTPA against Rs. 2.0bn for Phase I. In effect, JSW is paying for time and certainty."),
 ('Rs. 75bn out before the first tonne', "In FY30E, 18.7 MT at Rs. 550/t gives Rs. 10.3bn of revenue and Rs. 5.1bn of EBITDA after the revenue share (a 50% margin, with Rs. 55/t going to the state). "
  "Pre-tax ROCE on the Rs. 67bn project cost rises from 3% to 5% over FY30–32E. Project debt funds 80% of the spend (Rs. 59bn at COD, Rs. 72bn by FY32E with Phase II), and Keni capex moves out to FY30E. "
  "Group debt rises to Rs. 216bn by FY30E against Rs. 162bn before the deal, but higher EBITDA brings FY30E net debt/EBITDA down to 1.8x from 2.1x; the peak is 2.5x in FY29E."),
 ('Accretive from FY30E', "Against our pre-deal estimates, FY30E capacity rises by 34 MTPA, volumes by 18.7 MT, EBITDA by Rs. 5.1bn and EPS by 5%. FY30E value per share rises from Rs. 504 to Rs. 533 at 18x, "
  "and the gain ranges from Rs. 11 at 10x to Rs. 33 at 20x. Adjusting for Keni’s deferral and APMB’s 12%, the core gain is about Rs. 20/share, and it grows as Phase II fills, "
  "with Ramayapatnam EBITDA reaching Rs. 14bn by FY40E."),
]
para([(LEAD, True, False, False, 'accent1')], 0)
para([(HEAD, True, True, True, 'accent1')], 500)
for lead, body in PARAS:
    para([(lead, True, True, True, 'tx1'), (' – ', False, False, False, 'tx1'), (body, False, False, False, 'tx1')], 300)
# ---------------- CMP / TP / Rating boxes in place of Table 6
t6 = [x for x in fp.shapes if x.name == 'Table 6']
if t6:
    t6 = t6[0]; L, T, W, H = t6.left, t6.top, t6.width, t6.height
    t6._element.getparent().remove(t6._element)
    gap = Inches(0.06); bw = int((W - 2 * gap) / 3)
    for i, (lab, val, fill) in enumerate((('CMP', 'Rs. 322', None), ('Target Price', 'Rs. 360', None), ('Rating', 'ADD', RGBColor(0xFF, 0xC0, 0x00)))):
        b = fp.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, L + i * (bw + gap), T, bw, H); b.name = f'Reco box {lab}'
        b.adjustments[0] = 0.12
        if fill is None: b.fill.solid(); b.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        else: b.fill.solid(); b.fill.fore_color.rgb = fill
        b.line.color.rgb = RGBColor(0xD9, 0xD9, 0xD9); b.line.width = Pt(0.75)
        tf = b.text_frame; tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0; tf.vertical_anchor = MSO_ANCHOR.MIDDLE; tf.word_wrap = True
        for j, (t_, sz, bold) in enumerate(((lab, 8, False), (val, 12, True))):
            p = tf.paragraphs[0] if j == 0 else tf.add_paragraph(); p.alignment = PP_ALIGN.CENTER
            r = p.add_run(); r.text = t_; r.font.size = Pt(sz); r.font.bold = bold; r.font.name = 'Calibri'; r.font.color.rgb = RGBColor(0, 0, 0)
prs.save(sys.argv[1]); print('frontsum2 ok')
