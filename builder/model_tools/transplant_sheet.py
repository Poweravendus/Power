"""Replace the contents of sheets in a target workbook with the same-named sheets from a source workbook,
copying cell values/formulas and cell formatting (fonts, fills, borders, number formats), column widths,
row heights and merged ranges. XML-level, so the rest of the target workbook is untouched."""
import sys, zipfile, copy
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/patch')
from lxml import etree
from xlsxpatch import Book
NS = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
q = lambda t: '{%s}%s' % (NS, t)

class StyleMap:
    def __init__(self, src_book, dst_book):
        self.s, self.d = src_book.styles, dst_book.styles; self.cache = {}
    def _coll(self, st, tag):
        return st.find(q(tag))
    def _copy_item(self, tag, child, idx):
        sc, dc = self._coll(self.s, tag), self._coll(self.d, tag)
        el = copy.deepcopy(sc.findall(q(child))[idx]); dc.append(el)
        n = len(dc.findall(q(child))); dc.set('count', str(n)); return n - 1
    def _numfmt(self, nid):
        nid = int(nid)
        if nid < 164: return nid
        sf = self._coll(self.s, 'numFmts'); code = next(e.get('formatCode') for e in sf if int(e.get('numFmtId')) == nid)
        df = self._coll(self.d, 'numFmts')
        if df is None:
            df = etree.Element(q('numFmts')); self.d.insert(0, df)
        for e in df:
            if e.get('formatCode') == code: return int(e.get('numFmtId'))
        new = max([int(e.get('numFmtId')) for e in df] + [163]) + 1
        e = etree.SubElement(df, q('numFmt')); e.set('numFmtId', str(new)); e.set('formatCode', code); df.set('count', str(len(df)))
        return new
    def map(self, sidx):
        sidx = int(sidx or 0)
        if sidx in self.cache: return self.cache[sidx]
        xf = copy.deepcopy(self._coll(self.s, 'cellXfs').findall(q('xf'))[sidx])
        xf.set('fontId', str(self._copy_item('fonts', 'font', int(xf.get('fontId', 0)))))
        xf.set('fillId', str(self._copy_item('fills', 'fill', int(xf.get('fillId', 0)))))
        xf.set('borderId', str(self._copy_item('borders', 'border', int(xf.get('borderId', 0)))))
        xf.set('numFmtId', str(self._numfmt(xf.get('numFmtId', 0))))
        xf.set('xfId', '0')
        dx = self._coll(self.d, 'cellXfs'); dx.append(xf); n = len(dx.findall(q('xf'))); dx.set('count', str(n))
        self.cache[sidx] = n - 1; return n - 1

def transplant(dst_path, src_path, sheets, out):
    d, s = Book(dst_path), Book(src_path)
    sst = [ ''.join(si.itertext()) for si in etree.fromstring(s.files['xl/sharedStrings.xml']).findall(q('si'))] if 'xl/sharedStrings.xml' in s.files else []
    sm = StyleMap(s, d)
    for name in sheets:
        sw, dw = s.sheet(name), d.sheet(name)
        # sheetData
        sd_src, sd_dst = sw.find(q('sheetData')), dw.find(q('sheetData'))
        for r in list(sd_dst): sd_dst.remove(r)
        for row in sd_src:
            nr = copy.deepcopy(row)
            if 's' in nr.attrib: nr.set('s', str(sm.map(nr.get('s'))))
            for c in nr.findall(q('c')):
                if 's' in c.attrib: c.set('s', str(sm.map(c.get('s'))))
                if c.get('t') == 's':
                    v = c.find(q('v')); txt = sst[int(v.text)]; c.remove(v); c.set('t', 'inlineStr')
                    is_ = etree.SubElement(c, q('is')); t = etree.SubElement(is_, q('t')); t.text = txt
                    t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
            sd_dst.append(nr)
        # cols, merges, dimension
        for tag in ('cols', 'mergeCells', 'dimension'):
            se, de = sw.find(q(tag)), dw.find(q(tag))
            if de is not None and se is not None: de.getparent().replace(de, copy.deepcopy(se))
            elif de is not None and se is None and tag == 'mergeCells': dw.remove(de)
            elif de is None and se is not None:
                anchor = dw.find(q('sheetData')) if tag != 'mergeCells' else dw.find(q('sheetData'))
                (anchor.addprevious if tag in ('cols', 'dimension') else anchor.addnext)(copy.deepcopy(se))
        cols = dw.find(q('cols'))
        if cols is not None:
            for c in cols:
                if 'style' in c.attrib: c.set('style', str(sm.map(c.get('style'))))
    d.save(out)

if __name__ == '__main__':
    transplant(sys.argv[1], sys.argv[2], ['Solar Module Sold (MW)', 'Solar Cell Sold (MW)'], sys.argv[3])
    print('ok', sys.argv[3])
