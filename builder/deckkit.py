"""Slide builder that reproduces the Avendus Spark Dec-25 power deck format.

Every content slide = layout '3_2x2 layout' + chrome copied from Dec-25 slide 32
(left section strip with label + icon, 'Data' panel, 'Comments' panel, source line,
page number), headline in the text placeholder, and native (editable) charts.
"""
import copy
from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.oxml.ns import qn
from pptx.enum.shapes import MSO_SHAPE_TYPE

PALETTE = ['336699', 'FFC000', '0EAFE2', '92D050', 'A5A5A5', 'ED7D31', '75A3D1', '0A83A9', '4D4D4D', 'C00000']
NAVY, LIGHT = '336699', '0EAFE2'
PROTO = 31                       # slide 32 (0-based)
ICON_SRC = {'Demand': 13, 'Capacity': 17, 'Renewables': 20, 'Auctions': 25,
            'Transmission': 35, 'Distribution': 38}


class Deck:
    def __init__(self, template, report_title=None):
        self.prs = Presentation(template)
        self.W, self.H = self.prs.slide_width, self.prs.slide_height
        self.n_orig = len(self.prs.slides)
        self.comment_size = 11
        self.proto = self.prs.slides[PROTO]
        self.layout = self.proto.slide_layout
        if report_title:
            for sh in self.layout.shapes:
                if sh.has_text_frame and 'Power Sector Update' in sh.text_frame.text:
                    r = sh.text_frame.paragraphs[0].runs
                    r[0].text = report_title
                    for x in r[1:]:
                        x.text = ''

    # ---------- geometry helpers (fractions of slide) ----------
    def E(self, fx, fy, fw, fh):
        return Emu(int(fx * self.W)), Emu(int(fy * self.H)), Emu(int(fw * self.W)), Emu(int(fh * self.H))

    # ---------- copy shapes with image relationships ----------
    def _copy_shape(self, src_slide, shape, dst_slide):
        el = copy.deepcopy(shape._element)
        for node in el.iter():
            rid = node.get(qn('r:embed'))
            if rid:
                part = src_slide.part.related_part(rid)
                node.set(qn('r:embed'), dst_slide.part.relate_to(part, src_slide.part.rels[rid].reltype))
        dst_slide.shapes._spTree.insert_element_before(el, 'p:extLst')
        return el

    def _chrome(self, slide, section, icon):
        for sh in self.proto.shapes:
            if sh.has_chart or sh.shape_type == MSO_SHAPE_TYPE.LINE:
                continue
            if sh.is_placeholder:
                continue
            fx, fy = sh.left / self.W, sh.top / self.H
            if 0.02 < fx < 0.065 and 0.45 < fy < 0.56:       # icon group: taken from section slide
                continue
            el = self._copy_shape(self.proto, sh, slide)
            if sh.shape_type == MSO_SHAPE_TYPE.GROUP and fx < 0.05:   # section label
                for t in el.iter(qn('a:t')):
                    t.text = ''
                ts = list(el.iter(qn('a:t')))
                if ts:
                    ts[0].text = {'Renewable Auctions': 'RE Auctions'}.get(section, section)
        # section-specific icons from the template: storage/water for hydro & storage, value chain for manufacturing, network for markets
        custom = {'Solar': 'solar', 'Nuclear': 'nuclear', 'Thermal': 'thermal', 'Renewable Auctions': 'auctions',
                  'Manufacturing': 'manufacturing', 'Outlook': 'outlook'}
        if section in custom:
            # template oval (white circle) from slide 36, with our own line icon in place of its picture
            src = self.prs.slides[35]
            for sh in src.shapes:
                fx, fy = sh.left / self.W, sh.top / self.H
                if 0.02 < fx < 0.065 and 0.45 < fy < 0.56:
                    if sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
                        sz = min(sh.width, sh.height)
                        slide.shapes.add_picture(f'/home/user/Power/builder/icons/{custom[section]}.png',
                                                 sh.left + (sh.width - sz) // 2, sh.top + (sh.height - sz) // 2, sz, sz)
                    else:
                        self._copy_shape(src, sh, slide)
            return
        sec_icon = {'Hydro': 29, 'Storage': 29, 'Power Markets': 38}
        src = self.prs.slides[sec_icon.get(section, ICON_SRC.get(icon, 31))]
        for sh in src.shapes:
            fx, fy = sh.left / self.W, sh.top / self.H
            if 0.02 < fx < 0.065 and 0.45 < fy < 0.56:
                self._copy_shape(src, sh, slide)

    def _named(self, slide, name_start, fx=None):
        for sh in slide.shapes:
            if sh.name.startswith(name_start) and (fx is None or abs(sh.left / self.W - fx) < 0.02):
                return sh

    @staticmethod
    def _set_text(shape, lines, size=None, bold=None, bullets=False):
        tf = shape.text_frame
        p0 = tf.paragraphs[0]
        ppr = copy.deepcopy(p0._p.pPr) if p0._p.pPr is not None else None
        rpr0 = p0.runs[0]._r.rPr if p0.runs else None
        rpr = copy.deepcopy(rpr0) if rpr0 is not None else None
        for p in list(tf.paragraphs)[1:]:
            p._p.getparent().remove(p._p)
        for r in list(p0.runs):
            r._r.getparent().remove(r._r)
        for i, line in enumerate(lines):
            p = p0 if i == 0 else tf.add_paragraph()
            if i and ppr is not None:
                p._p.insert(0, copy.deepcopy(ppr))
            r = p.add_run()
            if rpr is not None:
                r._r.insert(0, copy.deepcopy(rpr))
            r.text = line
            if size: r.font.size = Pt(size)
            if bold is not None: r.font.bold = bold

    # ---------- section divider (Dec-25 'Section_Header' layout) ----------
    def divider(self, title):
        lay = [l for l in self.prs.slide_layouts if l.name == 'Section_Header'][0]
        s = self.prs.slides.add_slide(lay)
        s.shapes.title.text = title
        return s

    # ---------- topic-wise summary slide (Sep-23 'Summary of Thoughts' format) ----------
    def thoughts(self, headline, rows, source):
        """rows: list of (label, icon, [bullets]); grey home-plate label with icon on the left, bordered bullet box on the right."""
        from pptx.enum.shapes import MSO_SHAPE
        s = self.prs.slides.add_slide(self.layout)
        for ph in list(s.placeholders):
            ph._element.getparent().remove(ph._element)
        for sh in self.proto.shapes:
            if sh.is_placeholder: self._copy_shape(self.proto, sh, s)
        head = [sh for sh in s.shapes if sh.name.startswith('Text Placeholder')][0]
        self._set_text(head, [headline])
        top, bottom = 0.165, 0.925
        n = len(rows); gap = 0.012; h = (bottom - top - gap * (n - 1)) / n
        for i, (label, icon, bullets) in enumerate(rows):
            y = top + i * (h + gap)
            x, y_, w, hh = self.E(0.015, y, 0.165, h)
            chev = s.shapes.add_shape(MSO_SHAPE.PENTAGON, x, y_, w, hh)
            chev.fill.solid(); chev.fill.fore_color.rgb = RGBColor.from_string('7F7F7F'); chev.line.fill.background()
            tf = chev.text_frame; tf.word_wrap = True
            tf.margin_left = Emu(45720); tf.margin_right = Emu(int(hh * 0.45)); tf.margin_bottom = Emu(36000)
            from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
            tf.vertical_anchor = MSO_ANCHOR.BOTTOM
            p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
            r = p.add_run(); r.text = label; r.font.size = Pt(9); r.font.bold = True; r.font.color.rgb = RGBColor(255, 255, 255)
            # icon from the section slides, scaled into the top of the label
            src = self.prs.slides[ICON_SRC.get(icon, 31)]
            for sh in src.shapes:
                fx, fy = sh.left / self.W, sh.top / self.H
                if 0.02 < fx < 0.065 and 0.45 < fy < 0.56:
                    self._copy_shape(src, sh, s)
                    ic = s.shapes[-1]
                    side = int(min(hh * 0.5, w * 0.4))
                    ic.width = ic.height = Emu(side)
                    ic.left = Emu(int(x + (w * 0.9 - side) / 2)); ic.top = Emu(int(y_ + hh * 0.06))
            bx, by, bw, bh = self.E(0.19, y, 0.795, h)
            box = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, bx, by, bw, bh)
            box.fill.solid(); box.fill.fore_color.rgb = RGBColor.from_string('E4ECF5')
            box.line.color.rgb = RGBColor.from_string(NAVY); box.line.width = Pt(1)
            tf = box.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf.margin_left = Emu(91440); tf.margin_right = Emu(91440); tf.margin_top = tf.margin_bottom = Emu(27432)
            for j, b in enumerate(bullets):
                p = tf.paragraphs[0] if j == 0 else tf.add_paragraph()
                pPr = p._p.get_or_add_pPr(); pPr.set('marL', '171450'); pPr.set('indent', '-171450')
                bu = etree.SubElement(pPr, qn('a:buFont')); bu.set('typeface', 'Wingdings')
                ch = etree.SubElement(pPr, qn('a:buChar')); ch.set('char', '\u00a7')
                r = p.add_run(); r.text = b; r.font.size = Pt(11); r.font.color.rgb = RGBColor(0, 0, 0)
                p.alignment = PP_ALIGN.LEFT; p.space_after = Pt(3)
        src_tb = [sh for sh in self.proto.shapes if sh.name.startswith('TextBox') and sh.top / self.H > 0.9]
        if src_tb:
            el = self._copy_shape(self.proto, src_tb[0], s)
            tb = [sh for sh in s.shapes if sh.name.startswith('TextBox') and sh.top / self.H > 0.9][-1]
            self._set_text(tb, [source])
        return s

    # ---------- matrix summary (Sep-23 'Recent Developments and the beneficiaries' format) ----------
    def matrix(self, headline, rows, source, headers=('Theme', 'Recent Developments', 'Comments', 'Relevant names / potential beneficiaries')):
        """rows: (theme, icon, [developments], [comments], [names]). Columns reuse the template's panels and tabs."""
        from pptx.enum.shapes import MSO_CONNECTOR
        from pptx.enum.dml import MSO_LINE
        from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
        s = self.prs.slides.add_slide(self.layout)
        for ph in list(s.placeholders): ph._element.getparent().remove(ph._element)
        for sh in self.proto.shapes:
            if sh.is_placeholder: self._copy_shape(self.proto, sh, s)
        self._set_text([sh for sh in s.shapes if sh.name.startswith('Text Placeholder')][0], [headline])
        P = {sh.name + ('L' if sh.left / self.W < 0.5 else 'R'): sh for sh in self.proto.shapes}
        cols = [(0.013, 0.138), (0.160, 0.255), (0.421, 0.360), (0.787, 0.200)]
        top, bot = 0.199, 0.955
        def place(src, fx, fy, fw, fh):
            self._copy_shape(self.proto, src, s); sh = s.shapes[-1]
            sh.left, sh.top, sh.width, sh.height = self.E(fx, fy, fw, fh); return sh
        # column panels
        place(P['Rectangle 24L'], cols[0][0], top, cols[0][1], bot - top)
        for x, w in cols[1:]:
            panel = place(P['Rectangle 19L'], x, top, w, bot - top)
            if panel.has_text_frame: panel.text_frame.text = ''
        # header tabs
        g = place(P['Group 35L'], cols[0][0], 0.171, cols[0][1], 0.054)
        ts = list(g._element.iter(qn('a:t')))
        for t in ts: t.text = ''
        if ts: ts[0].text = headers[0]
        for (x, w), h in zip(cols[1:], headers[1:]):
            tab = place(P['Parallelogram 47L'], x + 0.008, 0.166, w - 0.016, 0.058)
            self._set_text(tab, [h]); tab.text_frame.word_wrap = True
            for r in tab.text_frame.paragraphs[0].runs: r.font.size = Pt(11 if len(h) < 25 else 10)
        n = len(rows); rh = (bot - 0.235) / n
        def bullets(fx, fy, fw, fh, items, size=11):
            x, y, w, h = self.E(fx, fy, fw, fh)
            tb = s.shapes.add_textbox(x, y, w, h); tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf.margin_left = Emu(54864); tf.margin_right = Emu(36576); tf.margin_top = tf.margin_bottom = Emu(18288)
            for j, b in enumerate(items):
                p = tf.paragraphs[0] if j == 0 else tf.add_paragraph()
                pPr = p._p.get_or_add_pPr(); pPr.set('marL', '128016'); pPr.set('indent', '-128016')
                bf = etree.SubElement(pPr, qn('a:buFont')); bf.set('typeface', 'Wingdings')
                bc = etree.SubElement(pPr, qn('a:buChar')); bc.set('char', '\u00a7')
                r = p.add_run(); r.text = b; r.font.size = Pt(size); r.font.color.rgb = RGBColor(0, 0, 0)
                p.alignment = PP_ALIGN.LEFT; p.space_after = Pt(2)
        for i, (theme, icon, dev, com, names) in enumerate(rows):
            y = 0.235 + i * rh
            # icon + theme name
            theme_icon = {'Battery Storage': 29, 'Solar Manufacturing': 27, 'Power Markets': 38, 'Transmission': 35, 'Demand–Supply Outlook': 13}
            src = self.prs.slides[theme_icon.get(theme, ICON_SRC.get(icon, 31))]
            for sh in src.shapes:
                fx, fy = sh.left / self.W, sh.top / self.H
                if 0.02 < fx < 0.065 and 0.45 < fy < 0.56:
                    self._copy_shape(src, sh, s); ic = s.shapes[-1]
                    side = int(min(rh * self.H * 0.5, 0.04 * self.W))
                    ic.width = ic.height = Emu(side); ic.left = Emu(int(0.017 * self.W)); ic.top = Emu(int((y + rh / 2) * self.H - side / 2))
            x, yy, w, h = self.E(0.053, y, 0.097, rh)
            tb = s.shapes.add_textbox(x, yy, w, h); tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER; r = p.add_run(); r.text = theme; r.font.size = Pt(10); r.font.bold = True
            bullets(cols[1][0], y, cols[1][1], rh, dev); bullets(cols[2][0], y, cols[2][1], rh, com); bullets(cols[3][0], y, cols[3][1], rh, names)
            if i < n - 1:
                x1, y1, _, _ = self.E(0.013, y + rh, 0, 0); x2, _, _, _ = self.E(0.987, 0, 0, 0)
                ln = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x1, y1, x2, y1)
                ln.line.color.rgb = RGBColor(0, 0, 0); ln.line.width = Pt(1); ln.line.dash_style = MSO_LINE.DASH
        src_tb = [sh for sh in self.proto.shapes if sh.name.startswith('TextBox') and sh.top / self.H > 0.9]
        if src_tb:
            self._copy_shape(self.proto, src_tb[0], s)
            self._set_text([sh for sh in s.shapes if sh.name.startswith('TextBox') and sh.top / self.H > 0.9][-1], [source])
        return s

    # ---------- import ready-made slides (e.g. the user's comps pages) ----------
    def import_slides(self, path):
        """Copy every slide of another deck built on the same template: shapes, tables and pictures.
        Leftover hidden charts and the stray 'SECI 2022' label are dropped. Returns the number of slides added."""
        import io
        src = Presentation(path)
        lay = [l for l in self.prs.slide_layouts if l.name == src.slides[0].slide_layout.name][0]
        n = 0
        for ss in src.slides:
            s = self.prs.slides.add_slide(lay)
            for ph in list(s.placeholders): ph._element.getparent().remove(ph._element)
            for sh in ss.shapes:
                if sh.has_chart: continue
                if sh.has_text_frame and sh.text_frame.text.strip() == 'SECI 2022': continue
                el = copy.deepcopy(sh._element)
                for node in el.iter():
                    rid = node.get(qn('r:embed'))
                    if rid:
                        blob = ss.part.related_part(rid).blob
                        _, new = s.part.get_or_add_image_part(io.BytesIO(blob))
                        node.set(qn('r:embed'), new)
                s.shapes._spTree.insert_element_before(el, 'p:extLst')
            n += 1
        return n

    # ---------- public: add a content slide ----------
    def add(self, section, icon, headline, charts, comments, source, layout='2stack'):
        s = self.prs.slides.add_slide(self.layout)
        for ph in list(s.placeholders):
            ph._element.getparent().remove(ph._element)
        self._chrome(s, section, icon)
        for sh in self.proto.shapes:                     # headline + page number placeholders
            if sh.is_placeholder:
                el = self._copy_shape(self.proto, sh, s)
        head = [sh for sh in s.shapes if sh.name.startswith('Text Placeholder')][0]
        self._set_text(head, [headline])
        src = [sh for sh in s.shapes if sh.name.startswith('TextBox') and sh.top / self.H > 0.9][0]
        src.width = int(self.W * 0.85 - src.left)          # run up to the page number, so footnotes are not clipped
        self._set_text(src, [source])
        if len(source) > 230:
            for p_ in src.text_frame.paragraphs:
                for r_ in p_.runs: r_.font.size = Pt(7)
        com = [sh for sh in s.shapes if sh.name.startswith('Rectangle') and abs(sh.left / self.W - 0.78) < 0.02][0]
        if comments:
            self._set_text(com, comments, size=self.comment_size)
            gap = []
            # blank paragraph between bullets, as in the reference deck
            tf = com.text_frame
            for p in list(tf.paragraphs)[:-1]:
                blank = copy.deepcopy(p._p)
                for r in blank.findall(qn('a:r')):
                    blank.remove(r)
                for x in blank.findall(qn('a:pPr')):
                    x.set('marL', '0'); x.set('indent', '0')
                    for b in list(x): 
                        if b.tag.endswith('}buFont') or b.tag.endswith('}buChar') or b.tag.endswith('}buAutoNum'): x.remove(b)
                    etree.SubElement(x, qn('a:buNone'))
                epr = etree.SubElement(blank, qn('a:endParaRPr')); epr.set('sz', '600')
                p._p.addnext(blank)
        else:
            self._set_text(com, [''])
        boxes = {'2stack': [(0.17, 0.225, 0.59, 0.35), (0.17, 0.59, 0.59, 0.355)],
                 '1': [(0.17, 0.235, 0.59, 0.70)],
                 '2side': [(0.165, 0.235, 0.295, 0.70), (0.465, 0.235, 0.295, 0.70)],
                 'tbl3pie': [(0.165, 0.228, 0.255, 0.715), (0.425, 0.235, 0.112, 0.33), (0.537, 0.235, 0.112, 0.33), (0.649, 0.235, 0.112, 0.33),
                             (0.425, 0.585, 0.336, 0.355)],
                 'top2b1': [(0.165, 0.225, 0.295, 0.35), (0.465, 0.225, 0.295, 0.35), (0.17, 0.59, 0.59, 0.355)],
                 '4grid': [(0.165, 0.225, 0.295, 0.35), (0.465, 0.225, 0.295, 0.35),
                           (0.165, 0.59, 0.295, 0.355), (0.465, 0.59, 0.295, 0.355)]}[layout]
        for spec, box in zip(charts, boxes):
            if spec is None:
                continue
            box = spec.get('box', box)          # optional explicit (x, y, w, h) in slide fractions
            if spec.get('kind') == 'table':
                self.table(s, spec, box)
            elif spec.get('kind') == 'scatter':
                self.scatter(s, spec, box)
            elif spec.get('kind') == 'bubble':
                self.bubble(s, spec, box)
            else:
                self.chart(s, spec, box)
                if spec.get('overlay'):                 # second chart drawn on top, same frame, transparent
                    self.chart(s, spec['overlay'], box)
        return s

    # ---------- charts ----------
    def scatter(self, slide, spec, box):
        """XY scatter with a text label (e.g. state name) next to each point."""
        from pptx.chart.data import XyChartData
        from pptx.enum.chart import XL_TICK_LABEL_POSITION as _TLP
        cd = XyChartData(); ser = cd.add_series(spec.get('series_name', 'Points'))
        for x, y, _ in spec['points']: ser.add_data_point(x, y)
        x0, y0, w, h = self.E(*box)
        ch = slide.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER, x0, y0, w, h, cd).chart
        ch.font.size = Pt(8); ch.font.name = 'Calibri'; ch.has_legend = False
        ch.has_title = True; ch.chart_title.text_frame.text = spec['title']
        r = ch.chart_title.text_frame.paragraphs[0].runs[0]; r.font.size = Pt(9); r.font.bold = True
        pl = ch.plots[0]; s0 = pl.series[0]
        s0.format.line.fill.background()
        from pptx.enum.chart import XL_MARKER_STYLE
        s0.marker.style = XL_MARKER_STYLE.CIRCLE; s0.marker.size = 8
        s0.marker.format.fill.solid(); s0.marker.format.fill.fore_color.rgb = RGBColor.from_string(NAVY)
        s0.marker.format.line.fill.background()
        for i, (_, _, lab) in enumerate(spec['points']):
            dl = s0.points[i].data_label
            dl.has_text_frame = True; dl.text_frame.text = lab
            dl.text_frame.paragraphs[0].runs[0].font.size = Pt(7)
            dl.position = {'left': XL_LABEL_POSITION.LEFT, 'above': XL_LABEL_POSITION.ABOVE, 'below': XL_LABEL_POSITION.BELOW}.get(spec.get('label_pos', {}).get(lab), XL_LABEL_POSITION.RIGHT)
        for ax, t, f in ((ch.value_axis, spec['ytitle'], spec.get('yfmt', '0%')), (ch.category_axis, spec['xtitle'], spec.get('xfmt', '0%'))):
            ax.has_major_gridlines = True
            ax.major_gridlines.format.line.color.rgb = RGBColor(0xD9, 0xD9, 0xD9); ax.major_gridlines.format.line.width = Pt(0.5)
            ax.tick_labels.font.size = Pt(8); ax.tick_labels.number_format = f; ax.tick_labels.number_format_is_linked = False
            ax.tick_label_position = _TLP.LOW
            ax.has_title = True; ax.axis_title.text_frame.text = t
            ax.axis_title.text_frame.paragraphs[0].runs[0].font.size = Pt(8)
            ax.format.line.color.rgb = RGBColor(0xBF, 0xBF, 0xBF)
        if spec.get('xmin') is not None: ch.category_axis.minimum_scale = spec['xmin']
        if spec.get('xmajor'): ch.category_axis.major_unit = spec['xmajor']
        if spec.get('xmax') is not None: ch.category_axis.maximum_scale = spec['xmax']
        if spec.get('ymin') is not None: ch.value_axis.minimum_scale = spec['ymin']
        if spec.get('ymax') is not None: ch.value_axis.maximum_scale = spec['ymax']
        self._normalise_axes(ch)
        return ch

    def bubble(self, slide, spec, box):
        """Bubble chart. spec['groups'] = [(series name, colour hex, [(x, y, size, label, pos), ...])]."""
        from pptx.chart.data import BubbleChartData, XyChartData
        from pptx.enum.chart import XL_TICK_LABEL_POSITION as _TLP, XL_LEGEND_POSITION, XL_MARKER_STYLE
        sc = spec.get('scatter')                     # plain XY scatter (no size variable)
        cd = XyChartData() if sc else BubbleChartData()
        for name, _, pts in spec['groups']:
            se = cd.add_series(name)
            for x, y, z, _, _ in pts: (se.add_data_point(x, y) if sc else se.add_data_point(x, y, z))
        x0, y0, w, h = self.E(*box)
        ch = slide.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER if sc else XL_CHART_TYPE.BUBBLE, x0, y0, w, h, cd).chart
        ch.font.size = Pt(8); ch.font.name = 'Calibri'
        ch.has_title = True; ch.chart_title.text_frame.text = spec['title']
        r = ch.chart_title.text_frame.paragraphs[0].runs[0]; r.font.size = Pt(9); r.font.bold = True
        ch.has_legend = True; ch.legend.position = XL_LEGEND_POSITION.TOP; ch.legend.include_in_layout = False; ch.legend.font.size = Pt(8)
        pl = ch.plots[0]
        try: pl.bubble_scale = spec.get('bubble_scale', 60)
        except Exception: pass
        pos = {'left': XL_LABEL_POSITION.LEFT, 'above': XL_LABEL_POSITION.ABOVE, 'below': XL_LABEL_POSITION.BELOW, 'right': XL_LABEL_POSITION.RIGHT, 'center': XL_LABEL_POSITION.CENTER}
        for se, (_, col, pts) in zip(pl.series, spec['groups']):
            if sc:
                se.format.line.fill.background()
                se.marker.style = XL_MARKER_STYLE.CIRCLE; se.marker.size = 11
                se.marker.format.fill.solid(); se.marker.format.fill.fore_color.rgb = RGBColor.from_string(col)
                se.marker.format.line.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            else:
                se.format.fill.solid(); se.format.fill.fore_color.rgb = RGBColor.from_string(col)
                se.format.line.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            for i, (_, _, _, lab, p) in enumerate(pts):
                dl = se.points[i].data_label
                dl.has_text_frame = True; dl.text_frame.text = lab
                rr = dl.text_frame.paragraphs[0].runs[0]; rr.font.size = Pt(7.5); rr.font.bold = True
                dl.position = pos.get(p, XL_LABEL_POSITION.RIGHT)
        for ax, t, f in ((ch.value_axis, spec['ytitle'], spec.get('yfmt', '0')), (ch.category_axis, spec['xtitle'], spec.get('xfmt', '0'))):
            ax.has_major_gridlines = True
            ax.major_gridlines.format.line.color.rgb = RGBColor(0xD9, 0xD9, 0xD9); ax.major_gridlines.format.line.width = Pt(0.5)
            ax.tick_labels.font.size = Pt(8); ax.tick_labels.number_format = f; ax.tick_labels.number_format_is_linked = False
            ax.tick_label_position = _TLP.LOW
            ax.has_title = True; ax.axis_title.text_frame.text = t
            ax.axis_title.text_frame.paragraphs[0].runs[0].font.size = Pt(8)
            ax.format.line.color.rgb = RGBColor(0xBF, 0xBF, 0xBF)
        for ax, a, b, u in ((ch.category_axis, 'xmin', 'xmax', 'xmajor'), (ch.value_axis, 'ymin', 'ymax', 'ymajor')):
            if spec.get(a) is not None: ax.minimum_scale = spec[a]
            if spec.get(b) is not None: ax.maximum_scale = spec[b]
            if spec.get(u): ax.major_unit = spec[u]
        return ch

    def chart(self, slide, spec, box):
        """spec: kind in {'bar','stacked','stacked100','line','barline','hbar','hstacked'}
        cats, series=[(name, values, 'bar'|'line')], title, fmt (number format),
        line_fmt, labels (bool), legend (bool), colors (list)."""
        kind = spec['kind']
        if kind == 'pie':
            return self._pie(slide, spec, box)
        cd = CategoryChartData()
        cd.categories = spec['cats']
        bar_series = [s for s in spec['series'] if len(s) < 3 or s[2] != 'line']
        line_series = [s for s in spec['series'] if len(s) == 3 and s[2] == 'line']
        base = {'bar': XL_CHART_TYPE.COLUMN_CLUSTERED, 'barline': XL_CHART_TYPE.COLUMN_CLUSTERED,
                'stacked': XL_CHART_TYPE.COLUMN_STACKED, 'stacked100': XL_CHART_TYPE.COLUMN_STACKED_100,
                'line': XL_CHART_TYPE.LINE_MARKERS, 'hbar': XL_CHART_TYPE.BAR_CLUSTERED,
                'hstacked': XL_CHART_TYPE.BAR_STACKED}[kind]
        first = spec['series'] if kind == 'line' else bar_series
        for s in first:
            cd.add_series(s[0], s[1], number_format=spec.get('fmt', '#,##0'))
        x, y, w, h = self.E(*box)
        gf = slide.shapes.add_chart(base, x, y, w, h, cd)
        ch = gf.chart
        colors = spec.get('colors', PALETTE)
        ch.font.size = Pt(8); ch.font.name = 'Calibri'
        ch.has_title = bool(spec.get('title'))
        if ch.has_title:
            ch.chart_title.text_frame.text = spec['title']
            r = ch.chart_title.text_frame.paragraphs[0].runs[0]
            r.font.size = Pt(9); r.font.bold = True
        plot = ch.plots[0]
        if kind not in ('line',):
            plot.gap_width = spec.get('gap', 50)
            if kind in ('stacked', 'stacked100', 'hstacked'):
                plot.overlap = 100
        for i, ser in enumerate(plot.series):
            col = RGBColor.from_string(colors[i % len(colors)])
            if kind == 'line':
                ser.format.line.color.rgb = col; ser.format.line.width = Pt(2)
                ser.marker.format.fill.solid(); ser.marker.format.fill.fore_color.rgb = col
                ser.smooth = False
            else:
                ser.format.fill.solid(); ser.format.fill.fore_color.rgb = col
        if spec.get('label_series'):
            for i, ser in enumerate(plot.series):
                if ser.name not in spec['label_series']: continue
                dl = ser.data_labels
                dl.show_value = True
                dl.number_format = spec.get('fmt', '#,##0'); dl.number_format_is_linked = False
                dl.font.size = Pt(7)
                if kind in ('stacked', 'stacked100', 'hstacked') and colors[i % len(colors)] in ('336699', '0A83A9', '4D4D4D', 'C00000', '1F4E79'):
                    dl.font.color.rgb = RGBColor(255, 255, 255)
                dl.position = XL_LABEL_POSITION.CENTER if kind in ('stacked', 'stacked100', 'hstacked') else (XL_LABEL_POSITION.ABOVE if kind == 'line' else XL_LABEL_POSITION.OUTSIDE_END)
        elif spec.get('labels', True):
            plot.has_data_labels = True
            dl = plot.data_labels
            dl.number_format = spec.get('fmt', '#,##0'); dl.number_format_is_linked = False
            dl.font.size = Pt(7)
            if kind in ('stacked', 'stacked100', 'hstacked'):
                dl.position = XL_LABEL_POSITION.CENTER
                for i, ser in enumerate(plot.series):
                    if colors[i % len(colors)] in ('336699', '0A83A9', '4D4D4D', 'C00000', '4D4D4D'):
                        ser.data_labels.font.color.rgb = RGBColor(255, 255, 255)
                        ser.data_labels.font.size = Pt(7)
                        ser.data_labels.number_format = spec.get('fmt', '#,##0')
                        ser.data_labels.number_format_is_linked = False
                        ser.data_labels.position = XL_LABEL_POSITION.CENTER
                        ser.data_labels.show_value = True
            elif kind == 'line':
                dl.position = XL_LABEL_POSITION.ABOVE
            else:
                dl.position = XL_LABEL_POSITION.OUTSIDE_END if kind != 'hbar' else XL_LABEL_POSITION.OUTSIDE_END
        va = ch.value_axis
        va.visible = True                       # never delete the axis: PowerPoint then mis-maps series
        if not spec.get('show_vaxis', False):
            from pptx.enum.chart import XL_TICK_LABEL_POSITION as _TLP, XL_TICK_MARK as _TM
            va.tick_label_position = _TLP.NONE
            va.major_tick_mark = _TM.NONE; va.minor_tick_mark = _TM.NONE
            va.format.line.fill.background()
        # explicit primary scale so every renderer draws the bars the same way
        if kind in ('bar', 'barline', 'stacked', 'hbar', 'hstacked') and spec.get('vmax') is None:
            vals = []
            if kind in ('stacked', 'hstacked'):
                n = len(spec['cats'])
                for i in range(n):
                    pos = sum(max(0, (s[1][i] or 0)) for s in bar_series); neg = sum(min(0, (s[1][i] or 0)) for s in bar_series)
                    vals += [pos, neg]
            else:
                vals = [v for s in bar_series for v in s[1] if v is not None]
            if vals:
                hi, lo = max(vals), min(vals)
                va.maximum_scale = hi * 1.18 if hi > 0 else 0
                va.minimum_scale = lo * 1.25 if lo < 0 else 0
        va.has_major_gridlines = False
        if spec.get('vmax') is not None: va.maximum_scale = spec['vmax']
        if spec.get('vmin') is not None: va.minimum_scale = spec['vmin']
        va.tick_labels.font.size = Pt(8)
        ca = ch.category_axis
        ca.tick_labels.font.size = Pt(8)
        from pptx.enum.chart import XL_TICK_LABEL_POSITION
        ca.tick_label_position = XL_TICK_LABEL_POSITION.LOW
        ca.format.line.color.rgb = RGBColor(0xBF, 0xBF, 0xBF)
        ca.has_major_gridlines = False
        nser = len(spec['series'])
        ch.has_legend = spec.get('legend', nser > 1)
        if ch.has_legend:
            ch.legend.position = XL_LEGEND_POSITION.TOP if spec.get('legend_top') else XL_LEGEND_POSITION.BOTTOM
            ch.legend.include_in_layout = False
            ch.legend.font.size = Pt(8)
        if kind in ('bar', 'hbar', 'barline') and spec.get('neg_red', len(bar_series) == 1):
            # de-growth / negative bars in red
            for i, ser in enumerate(plot.series):
                for j, v in enumerate(bar_series[i][1] if i < len(bar_series) else []):
                    if v is not None and v < 0:
                        pt = ser.points[j]
                        pt.format.fill.solid(); pt.format.fill.fore_color.rgb = RGBColor.from_string('C00000')
        if kind == 'barline' and line_series:
            self._add_line_overlay(ch, line_series, spec, len(bar_series))
        if spec.get('clean'):
            # analyst-style line chart: visible y-axis, light grey gridlines, no data labels, smooth lines
            plot.has_data_labels = False
            for ser in plot.series:
                ser.smooth = True
                ser.marker.style = None
                from pptx.enum.chart import XL_MARKER_STYLE
                ser.marker.style = XL_MARKER_STYLE.NONE
                ser.format.line.width = Pt(2.25)
            va.has_major_gridlines = True
            gl = va.major_gridlines.format.line
            gl.color.rgb = RGBColor(0xD9, 0xD9, 0xD9); gl.width = Pt(0.5)
            from pptx.enum.chart import XL_TICK_LABEL_POSITION as _TLP
            va.tick_label_position = _TLP.NEXT_TO_AXIS
            va.tick_labels.number_format = spec.get('axis_fmt', spec.get('fmt', '0')); va.tick_labels.number_format_is_linked = False
            va.tick_labels.font.size = Pt(8)
            va.format.line.fill.background()
            ca.tick_label_position = _TLP.LOW
        if spec.get('totals'):
            n = len(spec['cats'])
            tots = [sum((s_[1][i] or 0) for s_ in bar_series) for i in range(n)]
            self._add_totals(ch, spec, tots, len(bar_series))
        self._normalise_axes(ch)
        if spec.get('date_major'):
            dax = ch._chartSpace.find('.//' + qn('c:dateAx'))
            if dax is not None:
                for tag in ('c:baseTimeUnit', 'c:majorUnit', 'c:majorTimeUnit'):
                    old_ = dax.find(qn(tag))
                    if old_ is not None: dax.remove(old_)
                anchor = dax.find(qn('c:lblOffset'))
                els = []
                for tag, val in (('c:baseTimeUnit', 'months'), ('c:majorUnit', str(spec['date_major'])), ('c:majorTimeUnit', 'months')):
                    e_ = etree.Element(qn(tag)); e_.set('val', val); els.append(e_)
                for e_ in reversed(els): anchor.addnext(e_)
                ca.tick_labels.number_format = spec.get('date_fmt', "mmm\\'yy"); ca.tick_labels.number_format_is_linked = False
        if spec.get('no_rotate'):
            cax = ch._chartSpace.find('.//' + qn('c:catAx'))
            if cax is None: cax = ch._chartSpace.find('.//' + qn('c:dateAx'))
            bp = cax.find('.//' + qn('a:bodyPr'))
            if bp is not None: bp.set('rot', '0'); bp.set('vert', 'horz')
        if spec.get('tick_skip'):
            cax = ch._chartSpace.find('.//' + qn('c:catAx'))
            nm = cax.find(qn('c:noMultiLvlLbl'))
            for tag in ('c:tickLblSkip', 'c:tickMarkSkip'):
                el = etree.Element(qn(tag)); el.set('val', str(spec['tick_skip']))
                (nm.addprevious(el) if nm is not None else cax.append(el))
        if spec.get('both_lines'):
            self._bars_to_line(ch, spec.get('colors', PALETTE), spec.get('label_pos'), spec.get('fmt', '#,##0'))
        if spec.get('transparent'):
            self._make_transparent(ch)
        if spec.get('keep_scale'):                     # opt out of chart_polish re-banding (it keys on secondary axis id 50001)
            for e in ch._chartSpace.iter(qn('c:axId'), qn('c:crossAx')):
                if e.get('val') in ('50001', '50002'): e.set('val', '6' + e.get('val'))
        if spec.get('bar_text'):                       # custom label text on the first bar series, e.g. value + growth
            s0 = ch.plots[0].series[0]
            for i, t in enumerate(spec['bar_text']):
                if t is None: continue
                dl = s0.points[i].data_label; dl.has_text_frame = True; dl.text_frame.text = t
                for r_ in dl.text_frame.paragraphs[0].runs: r_.font.size = Pt(8); r_.font.bold = True; r_.font.color.rgb = RGBColor(0x26, 0x26, 0x26)
                dl.position = XL_LABEL_POSITION.INSIDE_BASE if spec.get('bar_text_base') else XL_LABEL_POSITION.INSIDE_END
        if spec.get('highlight'):
            self._highlight(slide, ch, spec, (x, y, w, h))
            if spec.get('arrow'): self._arrow(slide, spec, (x, y, w, h), ch.has_legend)
        return ch

    def _make_transparent(self, ch):
        """No fill on chart and plot area; axes, tick labels and gridlines hidden (for a chart laid over another)."""
        A_ = 'http://schemas.openxmlformats.org/drawingml/2006/main'
        cs = ch._chartSpace
        for parent in (cs, cs.find('.//' + qn('c:plotArea'))):
            old = parent.find(qn('c:spPr'))
            if old is not None: parent.remove(old)
            sp = etree.fromstring(f'<c:spPr xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart" xmlns:a="{A_}"><a:noFill/><a:ln><a:noFill/></a:ln></c:spPr>')
            if parent is cs:
                anchor = cs.find(qn('c:chart')); anchor.addnext(sp)
            else:
                ext = parent.find(qn('c:extLst')); (ext.addprevious(sp) if ext is not None else parent.append(sp))
        for ax in cs.iter(qn('c:valAx'), qn('c:catAx'), qn('c:dateAx')):
            for g in ax.findall(qn('c:majorGridlines')) + ax.findall(qn('c:minorGridlines')): ax.remove(g)
            d = ax.find(qn('c:delete'))
            if d is None:
                d = etree.Element(qn('c:delete')); (ax.find(qn('c:scaling')) if ax.find(qn('c:scaling')) is not None else ax.find(qn('c:axId'))).addnext(d)
            d.set('val', '1')

    def _bars_to_line(self, ch, colors, label_pos=None, fmt='#,##0'):
        """Turn the bar plot of a barline chart into a line (both series lines, on two axes)."""
        pa = ch._chartSpace.find('.//' + qn('c:plotArea')); bc = pa.find(qn('c:barChart'))
        if bc is None: return
        lc = etree.Element(qn('c:lineChart'))
        g = etree.SubElement(lc, qn('c:grouping')); g.set('val', 'standard')
        vc = etree.SubElement(lc, qn('c:varyColors')); vc.set('val', '0')
        for k, ser in enumerate(bc.findall(qn('c:ser'))):
            for t in ('c:invertIfNegative', 'c:spPr', 'c:shape'):
                for e_ in ser.findall(qn(t)): ser.remove(e_)
            col = colors[k % len(colors)]
            sp = etree.fromstring(f'<c:spPr xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:ln w="28575" cap="rnd"><a:solidFill><a:srgbClr val="{col}"/></a:solidFill><a:round/></a:ln></c:spPr>')
            tx = ser.find(qn('c:tx')); (tx if tx is not None else ser.find(qn('c:order'))).addnext(sp)
            mk = etree.fromstring('<c:marker xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart"><c:symbol val="none"/></c:marker>'); sp.addnext(mk)
            for pos in ser.iter(qn('c:dLblPos')): pos.set('val', 't')
            if label_pos and k < len(label_pos) and label_pos[k]:     # per-series label position, e.g. ['t', 'b']
                for old in ser.findall(qn('c:dLbls')): ser.remove(old)
                col_ = colors[k % len(colors)]
                dls = etree.fromstring(f'<c:dLbls xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><c:numFmt formatCode="{fmt.replace(chr(34), "&quot;")}" sourceLinked="0"/><c:spPr><a:noFill/><a:ln><a:noFill/></a:ln></c:spPr><c:txPr><a:bodyPr/><a:lstStyle/><a:p><a:pPr><a:defRPr sz="750" b="1"><a:solidFill><a:srgbClr val="{"1F3864" if k == 0 else "0A6E8F"}"/></a:solidFill></a:defRPr></a:pPr><a:endParaRPr lang="en-US"/></a:p></c:txPr><c:dLblPos val="{label_pos[k]}"/><c:showLegendKey val="0"/><c:showVal val="1"/><c:showCatName val="0"/><c:showSerName val="0"/><c:showPercent val="0"/><c:showBubbleSize val="0"/></c:dLbls>')
                ser.find(qn('c:cat')).addprevious(dls)
            sm = etree.SubElement(ser, qn('c:smooth')); sm.set('val', '1')
            lc.append(ser)
        dl = bc.find(qn('c:dLbls'))
        if dl is not None:
            for pos in dl.iter(qn('c:dLblPos')): pos.set('val', 't')
            lc.append(dl)
        m = etree.SubElement(lc, qn('c:marker')); m.set('val', '1')
        for ax in bc.findall(qn('c:axId')): lc.append(ax)
        bc.addprevious(lc); pa.remove(bc)

    def _arrow(self, slide, spec, frame, legend):
        """Growth arrow from one category to another, above the bars, with its label on top (uses the highlight's fixed plot layout)."""
        from pptx.enum.shapes import MSO_CONNECTOR
        from pptx.enum.text import PP_ALIGN
        x, y, w, h = frame; px, py, pw = 0.035, 0.25, 0.93; ph = 0.50 if legend else 0.62
        cats = [str(c) for c in spec['cats']]; n = len(cats); cw = pw * w / n; ar = spec['arrow']
        cx = lambda i: x + px * w + (i + 0.5) * cw
        x0, x1 = cx(cats.index(ar['from'])) + cw * 0.12, cx(cats.index(ar['to'])) - cw * 0.12
        ya = y + (py + ph * 0.30) * h
        ln = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, int(x0), int(ya), int(x1), int(ya))
        ln.line.color.rgb = RGBColor.from_string('C00000'); ln.line.width = Pt(2)
        tail = etree.SubElement(ln.line._get_or_add_ln(), qn('a:tailEnd')); tail.set('type', 'triangle'); tail.set('w', 'med'); tail.set('len', 'med')
        tb = slide.shapes.add_textbox(int(x0 - cw * 0.3), int(ya - Pt(17)), int(x1 - x0 + cw * 0.6), int(Pt(14)))
        p_ = tb.text_frame.paragraphs[0]; p_.alignment = PP_ALIGN.CENTER
        r = p_.add_run(); r.text = ar['label']; r.font.size = Pt(10); r.font.bold = True; r.font.color.rgb = RGBColor.from_string('C00000')

    @staticmethod
    def _check_highlight(cats, i0, i1, label, title):
        """Fail the build if a callout label names a period outside its dashed box, or if the box does not
        start at the period a 'from'/'since' statement starts from."""
        import re
        norm = lambda t: re.sub(r"^([A-Z][a-z]{2})'(\d\d)$", r'\1-\2', t)
        toks = [norm(t) for t in re.findall(r"\d?M?FY\d\d|[A-Z][a-z]{2}['-]\d\d", label)]
        named = [t for t in toks if t in cats]
        bad = [t for t in named if not (i0 <= cats.index(t) <= i1)]
        if bad:
            raise ValueError(f'Highlight "{label}" on "{title}" names {bad} outside its box {cats[i0]}..{cats[i1]}')
        if named and re.search(r'\b(from|since)\b', label) and not re.search(r'\d+%?\s*[–-]\s*\d+%? of', label):
            first = min(cats.index(t) for t in named)
            if first != i0 and 'since' not in label.lower():
                raise ValueError(f'Highlight "{label}" on "{title}" starts from {cats[first]} but its box starts at {cats[i0]}')
            if 'since' in label.lower() and first != i0:
                raise ValueError(f'Highlight "{label}" on "{title}" says since {cats[first]} but its box starts at {cats[i0]}')

    def _highlight(self, slide, ch, spec, frame):
        """Dashed box around a run of categories with a label tab on top (analyst 'movement' callout).
        Fixes the plot area with a manual layout so category positions are known."""
        from pptx.enum.shapes import MSO_SHAPE
        from pptx.enum.dml import MSO_LINE
        from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
        C = 'http://schemas.openxmlformats.org/drawingml/2006/chart'
        legend = ch.has_legend
        px, py, pw = 0.035, spec.get('plot_y', 0.25), 0.93
        ph = spec.get('plot_h', 0.50 if legend else 0.62)
        pa = ch._chartSpace.find('.//' + qn('c:plotArea'))
        old = pa.find(qn('c:layout'))
        if old is not None: pa.remove(old)
        pa.insert(0, etree.fromstring(
            f'<c:layout xmlns:c="{C}"><c:manualLayout><c:layoutTarget val="inner"/><c:xMode val="edge"/><c:yMode val="edge"/>'
            f'<c:x val="{px}"/><c:y val="{py}"/><c:w val="{pw}"/><c:h val="{ph}"/></c:manualLayout></c:layout>'))
        if spec.get('hl_invisible'): return              # overlay chart: same plot layout, no boxes
        x, y, w, h = frame
        cats = [str(c) for c in spec['cats']]; n = len(cats)
        hls = spec['highlight'] if isinstance(spec['highlight'], list) else [spec['highlight']]
        for hl in hls:
            i0, i1 = cats.index(str(hl['from'])), cats.index(str(hl['to']))
            self._check_highlight(cats, i0, i1, hl.get('label') or '', spec.get('title'))
            cw = pw * w / n
            bx0 = x + px * w + i0 * cw + cw * 0.06
            bx1 = x + px * w + (i1 + 1) * cw - cw * 0.06
            by0 = y + (py - 0.06) * h
            by1 = y + (spec['box_bottom'] if spec.get('box_bottom') else (py + ph + (0.20 if spec.get('tall_labels') else 0.105))) * h
            box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, int(bx0), int(by0), int(bx1 - bx0), int(by1 - by0))
            if hl.get('notes'):                      # call-out text inside the box, under the axis labels
                ny0 = y + (py + ph + 0.075) * h
                nb = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, int(bx0 + cw * 0.06), int(ny0), int(bx1 - bx0 - cw * 0.12), int(by1 - ny0 - 0.02 * h))
                if hl.get('notes_plain'):
                    nb.fill.background()
                else:
                    nb.fill.solid(); nb.fill.fore_color.rgb = RGBColor(255, 255, 255)
                nb.line.fill.background(); nb.shadow.inherit = False
                tf = nb.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.TOP
                tf.margin_left = tf.margin_right = Pt(4); tf.margin_top = Pt(3); tf.margin_bottom = Pt(2)
                fs = Pt(hl.get('notes_size', 8))
                for k, line in enumerate(hl['notes']):
                    p_ = tf.paragraphs[0] if k == 0 else tf.add_paragraph(); p_.alignment = PP_ALIGN.LEFT; p_.space_after = Pt(2)
                    if k == 0 and hl.get('notes_head', True):      # heading: what the multiple did
                        r_ = p_.add_run(); r_.text = line; r_.font.size = fs; r_.font.bold = True; r_.font.color.rgb = RGBColor.from_string('1F3864')
                        continue
                    val, lab = (line if isinstance(line, (tuple, list)) else ('', line))
                    if hl.get('notes_plain'):
                        r_ = p_.add_run(); r_.text = lab; r_.font.size = fs; r_.font.italic = True; r_.font.color.rgb = RGBColor.from_string('262626')
                        continue
                    if val:
                        r_ = p_.add_run(); r_.text = val + ' '; r_.font.size = fs; r_.font.bold = True; r_.font.color.rgb = RGBColor.from_string('336699')
                    r_ = p_.add_run(); r_.text = lab; r_.font.size = fs; r_.font.color.rgb = RGBColor.from_string('404040')
            box.fill.background()
            box.line.color.rgb = RGBColor.from_string(hl.get('box_col', getattr(self, 'hl_col', '1F3864'))); box.line.width = Pt(hl.get('box_w', getattr(self, 'hl_w', 1.25))); box.line.dash_style = MSO_LINE.DASH
            box.shadow.inherit = False
            lab = hl.get('label')
            if lab:
                tw = min(max(len(lab) * Pt(4.6), Pt(60)), int(w * 0.9))
                th = Pt(15)
                tx = int(min(max((bx0 + bx1) / 2 - tw / 2, x + w * 0.01), x + w * 0.99 - tw))
                t = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, tx, int(by0 - th / 2), int(tw), int(th))
                t.fill.solid(); t.fill.fore_color.rgb = RGBColor.from_string('1F3864'); t.line.fill.background(); t.shadow.inherit = False
                tf = t.text_frame; tf.margin_left = tf.margin_right = Pt(3); tf.margin_top = tf.margin_bottom = 0
                tf.vertical_anchor = MSO_ANCHOR.MIDDLE; tf.word_wrap = True
                p_ = tf.paragraphs[0]; p_.alignment = PP_ALIGN.CENTER
                r = p_.add_run(); r.text = lab; r.font.size = Pt(8); r.font.bold = True; r.font.color.rgb = RGBColor(255, 255, 255)

    def _pie(self, slide, spec, box):
        cd = CategoryChartData(); cd.categories = spec['cats']
        cd.add_series(spec['series'][0][0], spec['series'][0][1])
        x, y, w, h = self.E(*box)
        ch = slide.shapes.add_chart(XL_CHART_TYPE.DOUGHNUT if spec.get('donut') else XL_CHART_TYPE.PIE, x, y, w, h, cd).chart
        ch.font.size = Pt(7); ch.font.name = 'Calibri'
        ch.has_title = bool(spec.get('title'))
        if ch.has_title:
            ch.chart_title.text_frame.text = spec['title']
            r = ch.chart_title.text_frame.paragraphs[0].runs[0]; r.font.size = Pt(8); r.font.bold = True
        colors = spec.get('colors', PALETTE)
        plot = ch.plots[0]
        for i, pt in enumerate(plot.series[0].points):
            pt.format.fill.solid(); pt.format.fill.fore_color.rgb = RGBColor.from_string(colors[i % len(colors)])
            pt.format.line.color.rgb = RGBColor(255, 255, 255)
        plot.has_data_labels = True
        dl = plot.data_labels; dl.show_percentage = True; dl.show_value = False; dl.number_format = '0%'; dl.number_format_is_linked = False
        dl.font.size = Pt(7); dl.font.color.rgb = RGBColor(255, 255, 255); dl.font.bold = True
        for i_, pt_ in enumerate(plot.series[0].points):     # dark labels on light slices
            if colors[i_ % len(colors)].upper() in ('FFC000', 'A5A5A5', 'D9D9D9', '0EAFE2', 'BDD7EE', 'F2F2F2'):
                tf_ = pt_.data_label.font; tf_.color.rgb = RGBColor(0x26, 0x26, 0x26); tf_.size = Pt(7); tf_.bold = True
        ch.has_legend = True; ch.legend.position = XL_LEGEND_POSITION.BOTTOM; ch.legend.include_in_layout = False; ch.legend.font.size = Pt(6.5)
        if spec.get('fixed_plot'):   # same pie size regardless of legend length
            from lxml import etree as _et
            pa = ch._chartSpace.find('.//' + qn('c:plotArea'))
            old = pa.find(qn('c:layout'))
            if old is not None: pa.remove(old)
            lay = _et.SubElement(pa, qn('c:layout')); pa.remove(lay); pa.insert(0, lay)
            ml = _et.SubElement(lay, qn('c:manualLayout'))
            for tag, val in (('c:layoutTarget', 'inner'), ('c:xMode', 'edge'), ('c:yMode', 'edge'), ('c:x', '0.12'), ('c:y', '0.14'), ('c:w', '0.76'), ('c:h', '0.50')):
                e = _et.SubElement(ml, qn(tag)); e.set('val', val)
        return ch

    @staticmethod
    def _normalise_axes(ch):
        """Write axes the way Excel/PowerPoint do: scaling always has orientation first,
        value axes carry crossBetween, and no axis is left with an implicit delete."""
        pa = ch._chartSpace.find('.//' + qn('c:plotArea'))
        for ax in pa.findall(qn('c:valAx')) + pa.findall(qn('c:catAx')):
            sc = ax.find(qn('c:scaling'))
            if sc.find(qn('c:orientation')) is None:
                o = etree.Element(qn('c:orientation')); o.set('val', 'minMax'); sc.insert(0, o)
            d = ax.find(qn('c:delete'))
            if d is not None and d.get('val') is None:
                d.set('val', '1')
            if ax.tag == qn('c:valAx') and ax.find(qn('c:crossBetween')) is None:
                cb = etree.Element(qn('c:crossBetween')); cb.set('val', 'between')
                anchor = ax.find(qn('c:crosses')) if ax.find(qn('c:crosses')) is not None else ax.find(qn('c:crossesAt'))
                anchor.addnext(cb)

    def _add_totals(self, ch, spec, tots, n_bar):
        """Invisible line on the bar chart's own axes, carrying bold total labels above each stack."""
        C = 'http://schemas.openxmlformats.org/drawingml/2006/chart'
        A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
        pa = ch._chartSpace.find('.//' + qn('c:plotArea'))
        bar = pa.find(qn('c:barChart'))
        ax = [a.get('val') for a in bar.findall(qn('c:axId'))]
        fmt = spec.get('total_fmt', spec.get('fmt', '#,##0')).replace('"', '&quot;')
        cats = spec['cats']; idx = n_bar
        pts_c = ''.join(f'<c:pt idx="{i}"><c:v>{c}</c:v></c:pt>' for i, c in enumerate(cats))
        pts_v = ''.join(f'<c:pt idx="{i}"><c:v>{float(v)!r}</c:v></c:pt>' for i, v in enumerate(tots))
        xml = (f'<c:lineChart xmlns:c="{C}" xmlns:a="{A}"><c:grouping val="standard"/><c:varyColors val="0"/>'
               f'<c:ser><c:idx val="{idx}"/><c:order val="{idx}"/><c:tx><c:v>Total</c:v></c:tx>'
               f'<c:spPr><a:ln><a:noFill/></a:ln></c:spPr><c:marker><c:symbol val="none"/></c:marker>'
               f'<c:dLbls><c:numFmt formatCode="{fmt}" sourceLinked="0"/><c:spPr><a:noFill/><a:ln><a:noFill/></a:ln></c:spPr>'
               f'<c:txPr><a:bodyPr/><a:lstStyle/><a:p><a:pPr><a:defRPr sz="800" b="1"><a:solidFill><a:srgbClr val="000000"/></a:solidFill></a:defRPr></a:pPr><a:endParaRPr lang="en-US"/></a:p></c:txPr>'
               f'<c:dLblPos val="t"/><c:showLegendKey val="0"/><c:showVal val="1"/><c:showCatName val="0"/><c:showSerName val="0"/><c:showPercent val="0"/><c:showBubbleSize val="0"/></c:dLbls>'
               f'<c:cat><c:strLit><c:ptCount val="{len(cats)}"/>{pts_c}</c:strLit></c:cat>'
               f'<c:val><c:numLit><c:formatCode>General</c:formatCode><c:ptCount val="{len(tots)}"/>{pts_v}</c:numLit></c:val><c:smooth val="0"/></c:ser>'
               f'<c:marker val="1"/><c:axId val="{ax[0]}"/><c:axId val="{ax[1]}"/></c:lineChart>')
        bar.addnext(etree.fromstring(xml))
        # keep 'Total' out of the legend
        leg = ch._chartSpace.find('.//' + qn('c:legend'))
        if leg is not None:
            le = etree.fromstring(f'<c:legendEntry xmlns:c="{C}"><c:idx val="{idx}"/><c:delete val="1"/></c:legendEntry>')
            leg.find(qn('c:legendPos')).addnext(le)

    def _add_line_overlay(self, ch, line_series, spec, n_bar):
        """Add line series on a secondary (hidden) axis to an existing bar chart (combo)."""
        cs = ch._chartSpace
        plotArea = cs.find('.//' + qn('c:plotArea'))
        bar = plotArea.find(qn('c:barChart'))
        cats = spec['cats']
        C = 'http://schemas.openxmlformats.org/drawingml/2006/chart'
        A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
        nsmap = {'c': C, 'a': A}
        lc = etree.SubElement(plotArea, qn('c:lineChart'))
        plotArea.remove(lc); bar.addnext(lc)
        etree.SubElement(lc, qn('c:grouping')).set('val', 'standard')
        etree.SubElement(lc, qn('c:varyColors')).set('val', '0')
        lfmt = spec.get('line_fmt', '0%').replace('"', '&quot;')
        lcolors = spec.get('line_colors', [LIGHT, 'FFC000', 'ED7D31'])
        wb_cols = 'BCDEFGHIJKLMNOPQRSTUVWXYZ'
        for k, (name, vals, _) in enumerate(line_series):
            idx = n_bar + k
            ser = etree.SubElement(lc, qn('c:ser'))
            etree.SubElement(ser, qn('c:idx')).set('val', str(idx))
            etree.SubElement(ser, qn('c:order')).set('val', str(idx))
            tx = etree.SubElement(ser, qn('c:tx')); sv = etree.SubElement(tx, qn('c:v')); sv.text = name
            sppr = etree.fromstring(
                f'<c:spPr xmlns:c="{C}" xmlns:a="{A}"><a:ln w="28575" cap="rnd"><a:solidFill><a:srgbClr val="{lcolors[k % len(lcolors)]}"/></a:solidFill><a:round/></a:ln></c:spPr>')
            ser.append(sppr)
            mk = etree.fromstring(
                f'<c:marker xmlns:c="{C}" xmlns:a="{A}"><c:symbol val="circle"/><c:size val="4"/><c:spPr><a:solidFill><a:srgbClr val="{lcolors[k % len(lcolors)]}"/></a:solidFill><a:ln><a:noFill/></a:ln></c:spPr></c:marker>')
            ser.append(mk)
            if spec.get('line_labels', True):
                dl = etree.fromstring(
                    f'<c:dLbls xmlns:c="{C}" xmlns:a="{A}"><c:numFmt formatCode="{lfmt}" sourceLinked="0"/><c:spPr><a:noFill/><a:ln><a:noFill/></a:ln></c:spPr><c:txPr><a:bodyPr/><a:lstStyle/><a:p><a:pPr><a:defRPr sz="{spec.get('line_label_sz', 700)}" b="1"><a:solidFill><a:srgbClr val="{spec.get('line_label_color', '1F3864')}"/></a:solidFill></a:defRPr></a:pPr><a:endParaRPr lang="en-US"/></a:p></c:txPr><c:dLblPos val="{spec.get('line_label_pos', 'ctr')}"/><c:showLegendKey val="0"/><c:showVal val="1"/><c:showCatName val="0"/><c:showSerName val="0"/><c:showPercent val="0"/><c:showBubbleSize val="0"/></c:dLbls>')
                ser.append(dl)
            cat = etree.SubElement(ser, qn('c:cat'))
            sr = etree.SubElement(cat, qn('c:strRef')); etree.SubElement(sr, qn('c:f')).text = f"Sheet1!$A$2:$A${len(cats)+1}"
            sc = etree.SubElement(sr, qn('c:strCache')); etree.SubElement(sc, qn('c:ptCount')).set('val', str(len(cats)))
            for i, c in enumerate(cats):
                pt = etree.SubElement(sc, qn('c:pt')); pt.set('idx', str(i)); etree.SubElement(pt, qn('c:v')).text = str(c)
            val = etree.SubElement(ser, qn('c:val'))
            nr = etree.SubElement(val, qn('c:numRef')); etree.SubElement(nr, qn('c:f')).text = f"Sheet1!${wb_cols[idx]}$2:${wb_cols[idx]}${len(cats)+1}"
            nc = etree.SubElement(nr, qn('c:numCache')); etree.SubElement(nc, qn('c:formatCode')).text = 'General'
            etree.SubElement(nc, qn('c:ptCount')).set('val', str(len(cats)))
            for i, v in enumerate(vals):
                if v is None: continue
                pt = etree.SubElement(nc, qn('c:pt')); pt.set('idx', str(i)); etree.SubElement(pt, qn('c:v')).text = repr(float(v))
            etree.SubElement(ser, qn('c:smooth')).set('val', '0')
        etree.SubElement(lc, qn('c:marker')).set('val', '1')
        etree.SubElement(lc, qn('c:axId')).set('val', '50001')
        etree.SubElement(lc, qn('c:axId')).set('val', '50002')
        # secondary axes (hidden)
        last_ax = plotArea.findall(qn('c:valAx'))[-1]
        cat_ax = etree.fromstring(f'<c:catAx xmlns:c="{C}"><c:axId val="50001"/><c:scaling><c:orientation val="minMax"/></c:scaling><c:delete val="1"/><c:axPos val="b"/><c:majorTickMark val="none"/><c:minorTickMark val="none"/><c:tickLblPos val="nextTo"/><c:crossAx val="50002"/><c:crosses val="autoZero"/><c:auto val="1"/><c:lblAlgn val="ctr"/><c:lblOffset val="100"/><c:noMultiLvlLbl val="0"/></c:catAx>')
        lo = spec.get('line_min'); hi = spec.get('line_max')
        scal = '<c:scaling><c:orientation val="minMax"/>' + (f'<c:max val="{hi}"/>' if hi is not None else '') + (f'<c:min val="{lo}"/>' if lo is not None else '') + '</c:scaling>'
        val_ax = etree.fromstring(f'<c:valAx xmlns:c="{C}"><c:axId val="50002"/>{scal}<c:delete val="0"/><c:axPos val="r"/><c:numFmt formatCode="0%" sourceLinked="0"/><c:majorTickMark val="none"/><c:minorTickMark val="none"/><c:tickLblPos val="none"/><c:spPr><a:ln xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:noFill/></a:ln></c:spPr><c:crossAx val="50001"/><c:crosses val="max"/><c:crossBetween val="between"/></c:valAx>')
        last_ax.addnext(val_ax); val_ax.addnext(cat_ax)   # same order as PowerPoint writes it
        if bar.find(qn('c:varyColors')) is None:
            vc = etree.Element(qn('c:varyColors')); vc.set('val', '0'); bar.find(qn('c:grouping')).addnext(vc)
        # embed the line data in the chart's workbook so 'Edit Data' shows it
        try:
            import openpyxl, io
            wbpart = ch.part.chart_workbook.xlsx_part
            wb = openpyxl.load_workbook(io.BytesIO(wbpart.blob))
            ws = wb.active
            for k, (name, vals, _) in enumerate(line_series):
                col = n_bar + k + 2
                ws.cell(1, col, name)
                for i, v in enumerate(vals):
                    ws.cell(i + 2, col, v)
            bio = io.BytesIO(); wb.save(bio); wbpart._blob = bio.getvalue()
        except Exception as e:  # chart still renders from cache
            print('warn: workbook embed failed', e)

    # ---------- tables ----------
    def table(self, slide, spec, box):
        rows = spec['rows']; header = spec['header']
        x, y, w, h = self.E(*box)
        if spec.get('title'):
            tb = slide.shapes.add_textbox(x, y, w, Emu(int(0.03 * self.H)))
            tb.text_frame.text = spec['title']
            r = tb.text_frame.paragraphs[0].runs[0]; r.font.size = Pt(9); r.font.bold = True
            tb.text_frame.paragraphs[0].alignment = 2
            y = Emu(y + int(0.035 * self.H)); h = Emu(h - int(0.035 * self.H))
        nr, nc = len(rows) + 1, len(header)
        rh = min(int(h / nr), int(spec.get('max_row', 0.038) * self.H))
        hh = min(rh, int(0.05 * self.H))                    # header never taller than two lines
        if nr > 1 and hh < rh:
            rh = min(int((h - hh) / (nr - 1)), int(spec.get('max_row', 0.038) * self.H))
        gt = slide.shapes.add_table(nr, nc, x, y, w, Emu(hh + rh * (nr - 1)))
        t = gt.table
        tblPr = t._tbl.tblPr
        sid = tblPr.find(qn('a:tableStyleId'))
        if sid is not None: sid.text = '{2D5ABB26-0587-4C30-8999-92F81FD0307C}'   # No style, no grid
        for k in ('firstRow', 'bandRow'): tblPr.set(k, '0')
        widths = spec.get('widths')
        if widths:
            tot = sum(widths)
            for i, wd in enumerate(widths): t.columns[i].width = Emu(int(w * wd / tot))
        # readable tables: at least 9pt, but never more than the row height allows on one line
        fs = max(spec.get('font', 7), 9)
        fs = round(min(fs, max(7.5, rh / 12700 * 0.6)) * 2) / 2
        for r in range(nr):
            t.rows[r].height = Emu(hh if r == 0 else rh)
            for c in range(nc):
                cell = t.cell(r, c)
                v = header[c] if r == 0 else rows[r - 1][c]
                cell.text = ' ' if v in (None, '') else str(v)   # a run keeps the small font, so empty cells don't grow the row
                cell.margin_left = cell.margin_right = Emu(36000); cell.margin_top = cell.margin_bottom = Emu(9000)
                p = cell.text_frame.paragraphs[0]
                al = spec.get('align')
                p.alignment = (al[c] if al else (1 if c == 0 else 3))
                for run in p.runs:
                    run.font.size = Pt(fs)
                    run.font.bold = (r == 0) or (spec.get('bold_last') and r == nr - 1) or (r - 1) in spec.get('bold_rows', ())
                    if r == 0: run.font.color.rgb = RGBColor(255, 255, 255)
                tcPr = cell._tc.get_or_add_tcPr()
                for side in ('a:lnL', 'a:lnR', 'a:lnT', 'a:lnB'):
                    for e in tcPr.findall(qn(side)): tcPr.remove(e)
                    show = side == 'a:lnB'
                    ln = etree.SubElement(tcPr, qn(side)); ln.set('w', '6350' if show else '0')
                    if show:
                        sf = etree.SubElement(ln, qn('a:solidFill')); etree.SubElement(sf, qn('a:srgbClr')).set('val', 'FFFFFF')
                    else:
                        etree.SubElement(ln, qn('a:noFill'))
                # border elements must precede the fill in tcPr
                cell.anchor = 3
                cell.fill.solid()
                if r == 0:
                    cell.fill.fore_color.rgb = RGBColor.from_string(NAVY)
                elif spec.get('bold_last') and r == nr - 1:
                    cell.fill.fore_color.rgb = RGBColor.from_string(NAVY)            # total row: theme accent 1
                    for run in p.runs: run.font.color.rgb = RGBColor(255, 255, 255)
                elif (r - 1) in spec.get('fill_rows', {}):
                    cell.fill.fore_color.rgb = RGBColor.from_string(spec['fill_rows'][r - 1])
                else:
                    # body rows banded in theme accent-1 tints (lighter 80% / 90%) instead of white
                    cell.fill.fore_color.rgb = RGBColor.from_string('C9D7E8' if r % 2 else 'E4ECF5')
        return gt

    def save(self, path):
        # drop the original 78 slides
        sldIdLst = self.prs.slides._sldIdLst
        for sldId in list(sldIdLst)[:self.n_orig]:
            self.prs.part.drop_rel(sldId.rId)
            sldIdLst.remove(sldId)
        self.prs.save(path)
