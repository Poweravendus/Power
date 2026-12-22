import sys
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/patch')
from lxml import etree
NS = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'; RNS = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
q = lambda t: '{%s}%s' % (NS, t)

def add_ext_link(b, target, sheets):
    n = 1 + sum(1 for k in b.files if k.startswith('xl/externalLinks/externalLink'))
    p = f'xl/externalLinks/externalLink{n}.xml'; rp = f'xl/externalLinks/_rels/externalLink{n}.xml.rels'
    names = ''.join(f'<sheetName val="{s}"/>' for s in sheets)
    b.files[p] = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><externalLink xmlns="{NS}" xmlns:r="{RNS}"><externalBook r:id="rId1">'
                  f'<sheetNames>{names}</sheetNames><sheetDataSet/></externalBook></externalLink>').encode()
    b.files[rp] = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   f'<Relationship Id="rId1" Type="{RNS}/externalLinkPath" Target="{target}" TargetMode="External"/></Relationships>').encode()
    b.order += [p, rp]
    rid = 'rId' + str(max(int(r.get('Id')[3:]) for r in b.rels if r.get('Id', '')[3:].isdigit()) + 1)
    r = etree.SubElement(b.rels, '{http://schemas.openxmlformats.org/package/2006/relationships}Relationship')
    r.set('Id', rid); r.set('Type', f'{RNS}/externalLink'); r.set('Target', f'externalLinks/externalLink{n}.xml')
    o = etree.SubElement(b.ct, '{http://schemas.openxmlformats.org/package/2006/content-types}Override')
    o.set('PartName', '/' + p); o.set('ContentType', 'application/vnd.openxmlformats-officedocument.spreadsheetml.externalLink+xml')
    refs = b.wb.find(q('externalReferences'))
    if refs is None:
        refs = etree.Element(q('externalReferences'))
        anchor = b.wb.find(q('sheets')); nxt = anchor.getnext()
        # externalReferences goes after sheets/functionGroups, before definedNames/calcPr
        while nxt is not None and etree.QName(nxt).localname == 'functionGroups': anchor = nxt; nxt = nxt.getnext()
        anchor.addnext(refs)
    e = etree.SubElement(refs, q('externalReference')); e.set('{%s}id' % RNS, rid)
    return len(refs)

