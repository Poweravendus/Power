"""Shared helpers for the investor's report format (see REPORT_FORMAT.md).
Usage:
    import sys; sys.path.insert(0, '/home/user/Power/research/_briefs')
    from report_style import Report
    r = Report(); r.title('Company'); r.heading('Company Overview'); r.bullet('Lead:', 'text'); r.save(path)
"""
import docx
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

TPL = '/home/user/Power/research/_briefs/report_template.docx'
BLUE = RGBColor(0x0F, 0x47, 0x61)
GREY = RGBColor(0x59, 0x59, 0x59)


def font(r, size=10, bold=False, italic=False, color=None, underline=False):
    r.font.name = 'Calibri'; r.font.size = Pt(size); r.bold = bold; r.italic = italic; r.underline = underline
    rpr = r._r.get_or_add_rPr(); rf = rpr.find(qn('w:rFonts'))
    for k in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rf.set(qn(k), 'Calibri')
    if color is not None:
        r.font.color.rgb = color


def pfmt(p, before=0, after=4, just=True, keep=False, indent=None):
    f = p.paragraph_format; f.space_before = Pt(before); f.space_after = Pt(after); f.line_spacing = 1.08
    if just:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if keep:
        f.keep_with_next = True
    if indent is not None:
        f.left_indent = Cm(indent)


def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr(); s = OxmlElement('w:shd')
    s.set(qn('w:val'), 'clear'); s.set(qn('w:color'), 'auto'); s.set(qn('w:fill'), fill); tcPr.append(s)


class Report:
    def __init__(self):
        self.d = docx.Document(TPL)

    def title(self, text):
        p = self.d.add_paragraph(); font(p.add_run(text), 12, bold=True); pfmt(p, 0, 10, just=False)

    def heading(self, text):
        p = self.d.add_paragraph(); font(p.add_run(text), 11, bold=True, color=BLUE); pfmt(p, 10, 3, keep=True)

    def sub(self, text):
        p = self.d.add_paragraph(); font(p.add_run(text), 10, bold=True); pfmt(p, 4, 2, keep=True)

    def caption(self, text):
        p = self.d.add_paragraph(); font(p.add_run(text), 10, bold=True, underline=True); pfmt(p, 4, 2, just=False, keep=True)

    def para(self, text, after=4, size=10):
        p = self.d.add_paragraph(); font(p.add_run(text), size); pfmt(p, 0, after); return p

    def labelled(self, parts, indent=0.63, size=9.5, after=1, keep=False):
        """Indented line made of (text, bold) parts, aligned with bullet text."""
        p = self.d.add_paragraph()
        for t, b in parts:
            font(p.add_run(t), size, bold=b)
        pfmt(p, 0, after, indent=indent, keep=keep); return p

    def _num(self, p, numid, ilvl=0):
        pPr = p._p.get_or_add_pPr(); n = OxmlElement('w:numPr')
        a = OxmlElement('w:ilvl'); a.set(qn('w:val'), str(ilvl)); b = OxmlElement('w:numId'); b.set(qn('w:val'), str(numid))
        n.append(a); n.append(b); pPr.append(n)

    def bullet(self, lead, text='', tick=False, keep=False, after=3):
        p = self.d.add_paragraph(style='List Bullet'); self._num(p, 20 if tick else 9)
        if lead:
            font(p.add_run(lead + (' ' if text else '')), 10, bold=True)
        if text:
            font(p.add_run(text), 10)
        pfmt(p, 0, after, keep=keep); return p

    def note(self, text):
        p = self.d.add_paragraph(); font(p.add_run(text), 8, italic=True, color=GREY); pfmt(p, 1, 6, just=False)

    def table(self, rows, widths, bold_rows=(), size=9, left_cols=(0,)):
        t = self.d.add_table(rows=len(rows), cols=len(rows[0])); t.style = 'Table Grid'
        t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
        lay = OxmlElement('w:tblLayout'); lay.set(qn('w:type'), 'fixed'); t._tbl.tblPr.append(lay)
        for j, w in enumerate(widths):
            t.columns[j].width = Cm(w)
        for i, row in enumerate(rows):
            for j, val in enumerate(row):
                c = t.cell(i, j); c.width = Cm(widths[j]); p = c.paragraphs[0]
                font(p.add_run(str(val)), size, bold=(i == 0 or i in bold_rows))
                f = p.paragraph_format; f.space_after = Pt(0); f.space_before = Pt(0); f.line_spacing = 1.0
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i == 0 else (WD_ALIGN_PARAGRAPH.LEFT if j in left_cols else WD_ALIGN_PARAGRAPH.RIGHT)
                if i == 0:
                    shade(c, 'DDEBF7')
                elif i in bold_rows:
                    shade(c, 'F2F2F2')
                f.keep_with_next = True
            t.rows[i]._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
            if i == 0:  # repeat header row on a new page
                t.rows[0]._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
        return t

    def save(self, path):
        self.d.save(path)
