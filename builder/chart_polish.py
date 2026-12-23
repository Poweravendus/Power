"""Final polish of every chart in a built deck (run after the build, in place):
 1. smoothed lines (user preference)
 2. stacked charts: labels hidden on segments too thin to hold them (< MIN_SHARE of the largest bar total)
 3. bar + line combos (line on the secondary axis): bars use the lower ~55% of the plot, the line a band above
    them, line labels above the points - so line and bar labels never sit on each other
 4. every category label shown (no skipped years)
 5. month categories written Apr'24 (no wrapping at the hyphen)
Usage: python chart_polish.py deck.pptx [deck_out.pptx]"""
import re, sys
from pptx import Presentation
from lxml import etree

C = 'http://schemas.openxmlformats.org/drawingml/2006/chart'
NS = {'c': C, 'a': 'http://schemas.openxmlformats.org/drawingml/2006/main'}
q = lambda t: '{%s}%s' % (C, t.split(':')[1]) if t.startswith('c:') else t
MIN_SHARE = 0.07
MONTH = re.compile(r"^([A-Z][a-z]{2})-(\d\d)$")


def vals(ser):
    out = {}
    for pt in ser.findall('c:val//c:pt', NS):
        try: out[int(pt.get('idx'))] = float(pt.find('c:v', NS).text)
        except (TypeError, ValueError): pass
    return out


def ensure_ser_dlbls(ser, plot):
    d = ser.find('c:dLbls', NS)
    if d is not None: return d
    pd = plot.find('c:dLbls', NS)
    if pd is None: return None
    d = etree.fromstring(etree.tostring(pd))
    for e in d.findall('c:dLbl', NS): d.remove(e)
    # c:dLbls sits after c:spPr/c:invertIfNegative/c:pictureOptions/c:dPt and before c:trendline/c:errBars/c:cat/c:val
    anchor = None
    for tag in ('c:trendline', 'c:errBars', 'c:cat', 'c:val'):
        anchor = ser.find(tag, NS)
        if anchor is not None: break
    if anchor is not None: anchor.addprevious(d)
    else: ser.append(d)
    return d


def hide_point_label(dl, idx):
    for e in dl.findall('c:dLbl', NS):
        if e.find('c:idx', NS).get('val') == str(idx): dl.remove(e)
    e = etree.Element(q('c:dLbl')); i = etree.SubElement(e, q('c:idx')); i.set('val', str(idx))
    etree.SubElement(e, q('c:delete')).set('val', '1')
    first = next((x for x in dl if x.tag != q('c:dLbl')), None)
    (first.addprevious(e) if first is not None else dl.append(e))


def set_scale(ax, lo=None, hi=None):
    sc = ax.find('c:scaling', NS)
    for tag in ('c:max', 'c:min'):
        for e in sc.findall(tag, NS): sc.remove(e)
    orient = sc.find('c:orientation', NS)
    if hi is not None:
        e = etree.Element(q('c:max')); e.set('val', repr(hi)); orient.addnext(e); orient = e
    if lo is not None:
        e = etree.Element(q('c:min')); e.set('val', repr(lo)); orient.addnext(e)


def polish_chart(cs):
    n = {'smooth': 0, 'hidden': 0, 'band': 0, 'skip': 0, 'month': 0}
    for sm in cs.iter(q('c:smooth')):          # user preference: smoothed lines
        if sm.get('val') != '1': sm.set('val', '1'); n['smooth'] += 1
    for ser in cs.iter(q('c:ser')):
        if ser.getparent().tag in (q('c:lineChart'), q('c:scatterChart')) and ser.find('c:smooth', NS) is None:
            e = etree.SubElement(ser, q('c:smooth')); e.set('val', '1')
    # no markers on line series (user: data labels only, no dots)
    for lc_ in cs.iter(q('c:lineChart')):
        for ser in lc_.findall('c:ser', NS):
            mk = ser.find('c:marker', NS)
            if mk is None:
                mk = etree.Element(q('c:marker'))
                anchor = ser.find('c:dLbls', NS) or ser.find('c:cat', NS) or ser.find('c:val', NS)
                (anchor.addprevious(mk) if anchor is not None else ser.append(mk))
            for ch_ in list(mk): mk.remove(ch_)
            etree.SubElement(mk, q('c:symbol')).set('val', 'none')
            n['nomark'] = n.get('nomark', 0) + 1
    # month labels
    for pt in cs.iter(q('c:pt')):
        v = pt.find('c:v', NS)
        if v is not None and v.text and MONTH.match(v.text) and pt.getparent().tag == q('c:strCache'):
            v.text = MONTH.sub(r"\1'\2", v.text); n['month'] += 1
    pa = cs.find('.//c:plotArea', NS)
    if pa is None: return n
    # stacked: hide thin-segment labels
    for bc in pa.findall('c:barChart', NS):
        grp = bc.find('c:grouping', NS).get('val')
        if grp not in ('stacked', 'percentStacked'): continue
        sname = lambda s: (s.find('c:tx//c:v', NS).text if s.find('c:tx//c:v', NS) is not None else '') or ''
        sers = [s for s in bc.findall('c:ser', NS) if sname(s).strip()]   # unnamed series = total labels
        V = [vals(s) for s in sers]
        idxs = sorted({i for v in V for i in v})
        if grp == 'percentStacked':
            tot = {i: sum(abs(v.get(i, 0)) for v in V) or 1 for i in idxs}
            share = lambda v, i: abs(v) / tot[i]
            thr = 0.05
        else:
            mx = max((sum(max(0, v.get(i, 0)) for v in V) for i in idxs), default=0) or 1
            share = lambda v, i: abs(v) / mx
            thr = MIN_SHARE
        for s, v in zip(sers, V):
            small = [i for i, x in v.items() if x != 0 and share(x, i) < thr]
            zero = [i for i, x in v.items() if x == 0]
            if not small and not zero: continue
            dl = ensure_ser_dlbls(s, bc)
            if dl is None: continue
            for i in small + zero: hide_point_label(dl, i); n['hidden'] += 1
    # bar + line on the secondary axis: separate bands
    bc = next((b for b in pa.findall('c:barChart', NS) if b.find('c:grouping', NS).get('val') == 'clustered'), None)
    lc = pa.find('c:lineChart', NS)
    if bc is not None and lc is not None and lc.find('c:axId', NS).get('val') == '50001':
        bv = [x for s in bc.findall('c:ser', NS) for x in vals(s).values()]
        lv = [x for s in lc.findall('c:ser', NS) for x in vals(s).values()]
        has_lbl = any(e.get('val') == '1' for d in lc.iter(q('c:dLbls')) for e in d.findall('c:showVal', NS))
        if bv and lv and min(bv) >= 0 and has_lbl:
            prim_id = bc.findall('c:axId', NS)[1].get('val')
            pax = next(a for a in pa.findall('c:valAx', NS) if a.find('c:axId', NS).get('val') == prim_id)
            sax = next(a for a in pa.findall('c:valAx', NS) if a.find('c:axId', NS).get('val') == '50002')
            set_scale(pax, 0, max(bv) * 2.0)
            lo, hi = min(lv), max(lv); rng = (hi - lo) or abs(hi) or 1
            set_scale(sax, lo - rng * 1.9, hi + rng * 0.22)
            for p in lc.iter(q('c:dLblPos')): p.set('val', 't')
            n['band'] += 1
    # every category label
    for ax in pa.findall('c:catAx', NS):
        if ax.find('c:delete', NS) is not None and ax.find('c:delete', NS).get('val') == '1': continue
        for tag in ('c:tickLblSkip', 'c:tickMarkSkip'):
            e = ax.find(tag, NS)
            if e is None:
                e = etree.Element(q(tag)); nm = ax.find('c:noMultiLvlLbl', NS)
                (nm.addprevious(e) if nm is not None else ax.append(e))
            if e.get('val') != '1': e.set('val', '1'); n['skip'] += 1
    return n


def main(src, out):
    p = Presentation(src); tot = {}
    for s in p.slides:
        for sh in s.shapes:
            if getattr(sh, 'has_chart', False):
                for k, v in polish_chart(sh.chart._chartSpace).items(): tot[k] = tot.get(k, 0) + v
    p.save(out); print('chart polish:', tot)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else sys.argv[1])
