"""Left-half asset factsheet table + headline + source for slide1."""
import sys
from lxml import etree
from xml.sax.saxutils import escape

D = sys.argv[1]
NSP = 'http://schemas.openxmlformats.org/presentationml/2006/main'
NSA = 'http://schemas.openxmlformats.org/drawingml/2006/main'
NS = {'p': NSP, 'a': NSA}
EMU = 914400
path = f'{D}/ppt/slides/slide1.xml'
t = etree.parse(path)
tree = t.find('.//p:spTree', NS)

BLUE, GREY = '336699', 'A6A6A6'
SZ = 900

def run(txt, b=False):
    return (f'<a:r><a:rPr lang="en-US" sz="{SZ}"{" b=\"1\"" if b else ""} dirty="0"><a:solidFill><a:srgbClr val="000000"/></a:solidFill>'
            f'<a:latin typeface="Calibri"/></a:rPr><a:t>{escape(txt)}</a:t></a:r>')

def bullet(lead, body):
    return ('<a:p><a:pPr marL="114300" indent="-114300"><a:buFont typeface="Wingdings" pitchFamily="2" charset="2"/><a:buChar char="&#167;"/></a:pPr>'
            + (run(lead + ' ', True) if lead else '') + run(body) + '</a:p>')

def plain(txt, b=True, algn='l'):
    return f'<a:p><a:pPr algn="{algn}"><a:buNone/></a:pPr>{run(txt, b)}</a:p>'

def borders(l=True, r=True):
    L = f'<a:lnL w="6350"><a:solidFill><a:srgbClr val="{BLUE}"/></a:solidFill></a:lnL>' if l else '<a:lnL w="0"><a:noFill/></a:lnL>'
    R = (f'<a:lnR w="6350"><a:solidFill><a:srgbClr val="{BLUE}"/></a:solidFill></a:lnR>' if r is True else
         '<a:lnR w="6350"><a:solidFill><a:srgbClr val="BFBFBF"/></a:solidFill><a:prstDash val="sysDot"/></a:lnR>' if r == 'dot'
         else '<a:lnR w="0"><a:noFill/></a:lnR>')
    T = f'<a:lnT w="12700"><a:solidFill><a:srgbClr val="{GREY}"/></a:solidFill></a:lnT>'
    B = f'<a:lnB w="12700"><a:solidFill><a:srgbClr val="{GREY}"/></a:solidFill></a:lnB>'
    return L + R + T + B

def tc(paras, fill=None, span=1, l=False, r=True, anchor='ctr'):
    f = (f'<a:solidFill><a:srgbClr val="{fill}"/></a:solidFill>' if fill and fill != 'tint' else
         '<a:solidFill><a:schemeClr val="accent6"><a:lumMod val="20000"/><a:lumOff val="80000"/></a:schemeClr></a:solidFill>' if fill == 'tint'
         else '<a:noFill/>')
    gs = f' gridSpan="{span}"' if span > 1 else ''
    out = (f'<a:tc{gs}><a:txBody><a:bodyPr/><a:lstStyle/>{"".join(paras)}</a:txBody>'
           f'<a:tcPr marL="45720" marR="45720" marT="18288" marB="18288" anchor="{anchor}">{borders(l, r)}{f}</a:tcPr></a:tc>')
    for _ in range(span - 1):
        out += '<a:tc hMerge="1"><a:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr lang="en-US"/></a:p></a:txBody><a:tcPr/></a:tc>'
    return out

def label_cell(txt):
    return tc([f'<a:p><a:pPr algn="ctr"><a:buNone/></a:pPr>{run(txt, True)}</a:p>'], fill='DCE6F1', l=True, r=False)

def row(h, cells):
    return f'<a:tr h="{int(h * EMU)}">{"".join(cells)}</a:tr>'

B = bullet
rows = [
    row(0.2, [label_cell('Asset Overview'), tc([
        B('Type:', 'greenfield non-major port under APMB on DBFOT, like Mundra and Keni (not a major-port PPP terminal): full tariff freedom, own berth design, adjacencies (marine services, storage, blending)'),
        B('Location:', 'Prakasam district, AP; ~90 km north of Krishnapatnam (Adani; ~75 MTPA, same hinterland)'),
        B('Pre-built by GoAP:', '~Rs. 40 bn spent; 60–70% of civil works (breakwater, dredging, jetty) done'),
    ], span=2)]),
    row(0.2, [label_cell('Concession Terms'),
        tc([B('LoA:', '8-Dec-26 (APMB)'),
            B('Tenure:', '30 yrs + 20 yrs if minimum guaranteed tonnage is met'),
            B('Revenue share:', '10.08% of gross revenue'),
            B('APMB stake:', '12% sweat equity (no cash)')], r='dot'),
        tc([B('Upfront premium:', 'Rs. 15.0 bn: 7.5 on signing (by Mar-27), 7.5 at COD'),
            B('Bids*:', 'JSW 10.08% | Bothra–KSPL 5.51% | Vishwa Samudra 4.50%'),
            B('COD:', 'FY29E (~27 months); interim operations possible pre-COD')])]),
    row(0.18, [label_cell(''), tc([plain('Phase I')], fill='tint', r='dot'), tc([plain('Master plan')], fill='tint')]),
    row(0.2, [label_cell('Capacity'),
        tc([B('Capacity:', '34 MTPA, largely bulk; 4 berths'),
            B('Vessel / draft:', '80,000 DWT; -16 m CD'),
            B('Land:', '850 acres')], r='dot'),
        tc([B('Capacity:', '138.5 MTPA, multi-purpose'),
            B('Phase II:', '+30–34 MTPA for ~Rs. 25 bn; next phase triggered at ~50% utilisation'),
            B('Vessel / draft:', '2,00,000 DWT; -20.2 m CD')])]),
    row(0.2, [label_cell('JSW Phase I Capex & Funding (Rs. bn)'),
        tc([B('Total outlay:', '75.0, incl. 15.0 premium, 8.0 GST credit, IDC and 5–7% contingency'),
            B('Net gross block:', '67.0 (ex-GST credit, which unwinds over 2–3 yrs)'),
            B('Scope:', 'mechanisation (loaders, stackers, reclaimers, cranes), covered coal sheds, 7 km rail siding to Tettu')], r='dot'),
        tc([B('Funding:', '80:20 debt:equity: ~59 debt (incl. ~6 on GST credit), ~13 equity; premium from internal cash'),
            B('Total asset cost:', '~115 (GoAP ~40 + JSW 75)'),
            B('Leverage:', 'consolidated net debt/EBITDA capped at ≤2.5x')])]),
    row(0.2, [label_cell('Cargo & Unit Economics'),
        tc([B('Mix:', '50% group / 50% third party'),
            B('Anchor:', '10–11 MTPA JSW Steel Vijayanagar coking coal now via Krishnapatnam (+5 MTPA with expansion)'),
            B('Third party:', 'thermal coal, cement, granite, agri'),
            B('BPCL refinery (~2031):', '9 MTPA; own berth, zero JSW capex; VRC Rs. 80–100/t')], r='dot'),
        tc([B('Realisation (FY30E):', '~Rs. 550/t'),
            B('EBITDA margin:', '~50% after revenue share (~Rs. 275/t)'),
            B('Krishnapatnam:', 'Rs. 400–530/t; 60–61% margin')])]),
    row(0.2, [label_cell('Execution Status'), tc([
        B('Civil:', '60–70% done (Dec-26); 77.9% as of Apr-26 (APMB)'),
        B('Connectivity:', 'road ~90–95% done; rail ~30–35% done'),
        B('Why now vs Keni:', 'Keni (100% owned, no revenue share) awaits environmental clearance; we assume COD Dec-31E. Ramayapatnam brings operations forward to Mar-29E'),
    ], span=2)]),
]

X, Y = int(0.18 * EMU), int(1.5 * EMU)
cols = [1.12, 2.6, 2.6]
W = int(sum(cols) * EMU)
grid = ''.join(f'<a:gridCol w="{int(c * EMU)}"/>' for c in cols)
gf = etree.fromstring(f'''<p:graphicFrame xmlns:p="{NSP}" xmlns:a="{NSA}"><p:nvGraphicFramePr><p:cNvPr id="4001" name="Asset Factsheet Table"/><p:cNvGraphicFramePr><a:graphicFrameLocks noGrp="1"/></p:cNvGraphicFramePr><p:nvPr/></p:nvGraphicFramePr>
<p:xfrm><a:off x="{X}" y="{Y}"/><a:ext cx="{W}" cy="{int(5.6 * EMU)}"/></p:xfrm><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/table"><a:tbl><a:tblPr/><a:tblGrid>{grid}</a:tblGrid>{''.join(rows)}</a:tbl></a:graphicData></a:graphic></p:graphicFrame>''')
tree.append(gf)

# small title above table (NEIT style)
title = etree.fromstring(f'''<p:sp xmlns:p="{NSP}" xmlns:a="{NSA}"><p:nvSpPr><p:cNvPr id="4002" name="Factsheet Title"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>
<p:spPr><a:xfrm><a:off x="{X}" y="{int(1.27 * EMU)}"/><a:ext cx="{W}" cy="{int(0.22 * EMU)}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>
<p:txBody><a:bodyPr wrap="square" lIns="0" tIns="0" rIns="0" bIns="0" anchor="b"><a:noAutofit/></a:bodyPr><a:lstStyle/><a:p><a:r><a:rPr lang="en-US" sz="1200" b="1" dirty="0"><a:solidFill><a:srgbClr val="000000"/></a:solidFill></a:rPr><a:t>Ramayapatnam Port – Asset Factsheet</a:t></a:r></a:p></p:txBody></p:sp>''')
tree.append(title)

# headline (placeholder with 'xxx') and source line
for sp in tree.iter(f'{{{NSP}}}sp'):
    for tnode in sp.iter(f'{{{NSA}}}t'):
        if tnode.text == 'xxx':
            tnode.text = "Ramayapatnam: 60–70% pre-built by the state; JSW's Rs. 75 bn Phase-I outlay targets a 34 MTPA, coal-led port by FY29"
        elif tnode.text and tnode.text.startswith('Source:'):
            tnode.text = ("Source: Company (exchange filing, 9-Dec-26; investor presentation, Nov-26), APMB, Avendus Spark Research. "
                          "*As per media reports")

t.write(path, xml_declaration=True, encoding='UTF-8', standalone=True)
print('factsheet ok')
