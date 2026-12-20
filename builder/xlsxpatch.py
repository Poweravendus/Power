"""Minimal XML-level xlsx patcher: edits cells and adds sheets without touching charts, links or anything else.
openpyxl would drop the 69 charts in the user's database, so we edit the package directly."""
import zipfile, re, copy
from lxml import etree
from openpyxl.utils import column_index_from_string as ci, get_column_letter as gl

NS = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
RNS = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
PR = 'http://schemas.openxmlformats.org/package/2006/relationships'
CT = 'http://schemas.openxmlformats.org/package/2006/content-types'
q = lambda t: f'{{{NS}}}{t}'


def split_ref(ref):
    m = re.match(r'([A-Z]+)(\d+)$', ref); return m.group(1), int(m.group(2))


class Book:
    def __init__(self, path):
        self.src = path
        z = zipfile.ZipFile(path)
        self.files = {n: z.read(n) for n in z.namelist()}
        self.order = z.namelist()
        self.wb = etree.fromstring(self.files['xl/workbook.xml'])
        self.rels = etree.fromstring(self.files['xl/_rels/workbook.xml.rels'])
        self.ct = etree.fromstring(self.files['[Content_Types].xml'])
        self.styles = etree.fromstring(self.files['xl/styles.xml'])
        self.sheets = {}  # path -> etree
        self._style_cache = {}

    # ---------- sheet access ----------
    def sheet_path(self, name):
        for s in self.wb.find(q('sheets')):
            if s.get('name') == name:
                rid = s.get(f'{{{RNS}}}id')
                for r in self.rels:
                    if r.get('Id') == rid:
                        t = r.get('Target'); t = t.lstrip('/')
                        return t if t.startswith('xl/') else 'xl/' + t
        raise KeyError(name)

    def sheet(self, name):
        p = self.sheet_path(name)
        if p not in self.sheets: self.sheets[p] = etree.fromstring(self.files[p])
        return self.sheets[p]

    def _row(self, sd, r):
        rows = sd.findall(q('row'))
        for row in rows:
            rr = int(row.get('r'))
            if rr == r: return row
            if rr > r:
                new = etree.Element(q('row')); new.set('r', str(r)); row.addprevious(new); return new
        new = etree.SubElement(sd, q('row')); new.set('r', str(r)); return new

    def get_cell(self, name, ref):
        ws = self.sheet(name); sd = ws.find(q('sheetData'))
        for c in sd.iter(q('c')):
            if c.get('r') == ref: return c
        return None

    def set_cell(self, name, ref, value=None, formula=None, style=None, string=None):
        ws = self.sheet(name); sd = ws.find(q('sheetData'))
        col, r = split_ref(ref); row = self._row(sd, r)
        if 'spans' in row.attrib: del row.attrib['spans']
        cell = None
        for c in row.findall(q('c')):
            cc, _ = split_ref(c.get('r'))
            if cc == col: cell = c; break
            if ci(cc) > ci(col):
                cell = etree.Element(q('c')); cell.set('r', ref); c.addprevious(cell); break
        if cell is None:
            cell = etree.SubElement(row, q('c')); cell.set('r', ref)
        self._release_shared_master(sd, cell)
        for ch in list(cell): cell.remove(ch)
        for a in ('t',):
            if a in cell.attrib: del cell.attrib[a]
        if style is not None: cell.set('s', str(style))
        if formula is not None:
            f = etree.SubElement(cell, q('f')); f.text = formula.lstrip('=')
        elif string is not None:
            cell.set('t', 'inlineStr'); is_ = etree.SubElement(cell, q('is')); t = etree.SubElement(is_, q('t')); t.text = str(string)
            t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
        elif value is not None:
            v = etree.SubElement(cell, q('v')); v.text = repr(float(value)) if isinstance(value, float) else str(value)
        return cell

    def _release_shared_master(self, sd, cell):
        """If `cell` is the master of a shared formula, promote the next child to master
        (formula translated to its position) so the other cells keep their formulas."""
        f = cell.find(q('f'))
        if f is None or f.get('t') != 'shared' or not f.get('ref'): return
        from openpyxl.formula.translate import Translator
        si, rng, src = f.get('si'), f.get('ref'), cell.get('r')
        kids = [c for c in sd.iter(q('c')) if c is not cell and c.find(q('f')) is not None
                and c.find(q('f')).get('t') == 'shared' and c.find(q('f')).get('si') == si]
        if not kids: return
        def key(c):
            col, r = split_ref(c.get('r')); return (r, ci(col))
        kids.sort(key=key); nm = kids[0]; nf = nm.find(q('f'))
        nf.text = Translator('=' + f.text, origin=src).translate_formula(nm.get('r'))[1:]
        nf.set('ref', nm.get('r') + ':' + rng.split(':')[-1])

    def clear_cell(self, name, ref, keep_style=True):
        c = self.get_cell(name, ref)
        if c is None: return
        sd = self.sheet(name).find(q('sheetData'))
        self._release_shared_master(sd, c)
        for ch in list(c): c.remove(ch)
        if 't' in c.attrib: del c.attrib['t']
        if not keep_style and 's' in c.attrib: del c.attrib['s']

    # ---------- styles ----------
    def _append(self, tag, xml):
        parent = self.styles.find(q(tag))
        el = etree.fromstring(xml); parent.append(el)
        parent.set('count', str(len(parent))); return len(parent) - 1

    def numfmt(self, code):
        nfs = self.styles.find(q('numFmts'))
        for n in nfs:
            if n.get('formatCode') == code: return int(n.get('numFmtId'))
        nid = max(int(n.get('numFmtId')) for n in nfs) + 1
        el = etree.SubElement(nfs, q('numFmt')); el.set('numFmtId', str(nid)); el.set('formatCode', code)
        nfs.set('count', str(len(nfs))); return nid

    def style(self, bold=False, color='000000', size=9, italic=False, fill=None, fmt=None, wrap=False, halign=None, bottom=False):
        key = (bold, color, size, italic, fill, fmt, wrap, halign, bottom)
        if key in self._style_cache: return self._style_cache[key]
        font = self._append('fonts', f'<font xmlns="{NS}">' + ('<b/>' if bold else '') + ('<i/>' if italic else '') +
                            f'<sz val="{size}"/><color rgb="FF{color}"/><name val="Arial"/><family val="2"/></font>')
        fill_id = 0
        if fill:
            fill_id = self._append('fills', f'<fill xmlns="{NS}"><patternFill patternType="solid"><fgColor rgb="FF{fill}"/><bgColor indexed="64"/></patternFill></fill>')
        nid = self.numfmt(fmt) if fmt else 0
        bid = self._append('borders', f'<border xmlns="{NS}"><left/><right/><top/><bottom style="thin"><color auto="1"/></bottom><diagonal/></border>') if bottom else 0
        al = ''
        if wrap or halign:
            al = '<alignment' + (f' horizontal="{halign}"' if halign else '') + (' wrapText="1"' if wrap else '') + ' vertical="center"/>'
        xf = (f'<xf xmlns="{NS}" numFmtId="{nid}" fontId="{font}" fillId="{fill_id}" borderId="{bid}" xfId="0" applyFont="1"' + (' applyBorder="1"' if bottom else '') +
              (' applyFill="1"' if fill else '') + (' applyNumberFormat="1"' if fmt else '') + (' applyAlignment="1">' + al + '</xf>' if al else '/>'))
        idx = self._append('cellXfs', xf)
        self._style_cache[key] = idx; return idx

    # ---------- new sheet ----------
    def add_sheet(self, name, widths=None, gridlines=False, freeze=None):
        sheets = self.wb.find(q('sheets'))
        sid = max(int(s.get('sheetId')) for s in sheets) + 1
        n = 1
        while f'xl/worksheets/sheet{n}.xml' in self.files: n += 1
        path = f'xl/worksheets/sheet{n}.xml'
        rid = 'rId' + str(max(int(r.get('Id')[3:]) for r in self.rels if r.get('Id', '').startswith('rId')) + 1)
        cols = ''
        if widths:
            cols = '<cols>' + ''.join(f'<col min="{ci(c)}" max="{ci(c)}" width="{w}" customWidth="1"/>' for c, w in widths.items()) + '</cols>'
        pane = ''
        if freeze:
            fc, fr = split_ref(freeze)
            pane = (f'<pane xSplit="{ci(fc)-1}" ySplit="{fr-1}" topLeftCell="{freeze}" activePane="bottomRight" state="frozen"/>'
                    f'<selection pane="bottomRight" activeCell="{freeze}" sqref="{freeze}"/>')
        xml = (f'<worksheet xmlns="{NS}" xmlns:r="{RNS}"><sheetViews><sheetView workbookViewId="0"' + ('' if gridlines else ' showGridLines="0"') +
               f'>{pane}</sheetView></sheetViews><sheetFormatPr defaultColWidth="8.6640625" defaultRowHeight="12" customHeight="1"/>{cols}<sheetData/><pageMargins left="0.7" right="0.7" top="0.75" bottom="0.75" header="0.3" footer="0.3"/></worksheet>')
        self.files[path] = xml.encode(); self.order.append(path)
        el = etree.SubElement(sheets, q('sheet')); el.set('name', name); el.set('sheetId', str(sid)); el.set(f'{{{RNS}}}id', rid)
        r = etree.SubElement(self.rels, f'{{{PR}}}Relationship'); r.set('Id', rid)
        r.set('Type', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet'); r.set('Target', f'worksheets/sheet{n}.xml')
        o = etree.SubElement(self.ct, f'{{{CT}}}Override'); o.set('PartName', '/' + path)
        o.set('ContentType', 'application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml')
        return name

    # ---------- save ----------
    def save(self, out):
        # formulas were added without cached values: drop calcChain and force a full recalc on open
        if 'xl/calcChain.xml' in self.files:
            del self.files['xl/calcChain.xml']; self.order.remove('xl/calcChain.xml')
            for r in list(self.rels):
                if r.get('Target', '').endswith('calcChain.xml'): self.rels.remove(r)
            for o in list(self.ct):
                if o.get('PartName') == '/xl/calcChain.xml': self.ct.remove(o)
        cp = self.wb.find(q('calcPr'))
        if cp is not None: cp.set('fullCalcOnLoad', '1')
        self.files['xl/workbook.xml'] = etree.tostring(self.wb, xml_declaration=True, encoding='UTF-8', standalone=True)
        self.files['xl/_rels/workbook.xml.rels'] = etree.tostring(self.rels, xml_declaration=True, encoding='UTF-8', standalone=True)
        self.files['[Content_Types].xml'] = etree.tostring(self.ct, xml_declaration=True, encoding='UTF-8', standalone=True)
        self.files['xl/styles.xml'] = etree.tostring(self.styles, xml_declaration=True, encoding='UTF-8', standalone=True)
        for p, x in self.sheets.items():
            self.files[p] = etree.tostring(x, xml_declaration=True, encoding='UTF-8', standalone=True)
        with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
            for n in self.order:
                if n in self.files: z.writestr(n, self.files[n])
