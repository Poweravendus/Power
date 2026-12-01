"""Asset-wise line items (Assumptions sheet, sections 5+) and SegmentWise sheet – IndiGrid-model layout.
Every SPV line item from Asset Level – Estimate is listed asset by asset with a total; SegmentWise splits the totals into
Toll / HAM / Annuity and holds the Trust-share (GRICL 56.8%) totals used in the NDCF. Consolidated links only to these totals."""
from vstyle import *
from openpyxl.utils import column_index_from_string as CIX
from fmt import _fill_row, _box
from assets import COL as ACOL, block_row, FY0

AL = "'Asset Level - Estimate'"
SEGS = ['Toll', 'HAM', 'Annuity']
LINES = [('rev', 'Revenue (toll revenue; HAM finance + O&M income)'),
         ('opex', 'Operating expenses (excl. major maintenance)'),
         ('prem', 'Premium payable to authority'),
         ('ebitda', 'EBITDA (before premium)'),
         ('mmr', 'Major maintenance (MMR) expense'),
         ('capex', 'Capex'),
         ('principal', 'Principal recovered on HAM receivable'),
         ('wc', 'Changes in WC'),
         ('tax', 'Taxation'),
         ('fcff', 'FCFF'),
         ('ev_fy', 'EV at FY end (100%)')]


def build_asset_lines(ws, info, r0, TC):
    """Append asset-wise sections to the Assumptions sheet from row r0. TC: {fy: column} of the Assumptions forecast columns."""
    rows = {}
    r = r0
    n = len(info)
    fc_cols = [CIX(c) for c in TC.values()]
    for j, (key, title) in enumerate(LINES):
        h = r
        label(ws, h, f'{5 + j}. {title.split(" (")[0]}, Rs mn', bold=True, border_b=True, note=f'{title} – linked from Asset Level – Estimate; totals feed SegmentWise → Consolidated')
        put(ws, f'C{h}', 'Segment', bold=True, border_b=True, color=BLACK, align='center')
        put(ws, f'D{h}', 'Trust share', bold=True, border_b=True, color=BLACK, align='center')
        for fy, c in TC.items():
            put(ws, f'{c}{h}', '6MFY27' if fy == FY0 else f'FY{fy % 100}E', bold=True, border_b=True, color=BLACK)
        a = h + 1
        for k, x in enumerate(info):
            rr = a + k
            label(ws, rr, x['code'])
            put(ws, f'C{rr}', x['cls'], color=BLACK, align='center')
            put(ws, f'D{rr}', f"={AL}!$C${block_row(x['i'], 'interest')}", fmt='0.0%', color=BLACK, align='center')
            for fy, c in TC.items():
                put(ws, f'{c}{rr}', f"={AL}!{ACOL[fy]}{block_row(x['i'], key)}", fmt=NUM)
        b = a + n - 1
        t = b + 1
        label(ws, t, 'Total (100%)', bold=True)
        ts = t + 1
        label(ws, ts, 'Total – Trust share (GRICL 56.8%)', bold=True)
        for fy, c in TC.items():
            put(ws, f'{c}{t}', f'=SUM({c}{a}:{c}{b})', fmt=NUM, bold=True)
            put(ws, f'{c}{ts}', f'=SUMPRODUCT($D{a}:$D{b},{c}{a}:{c}{b})', fmt=NUM, bold=True)
        for x in range(h, ts + 1):
            _fill_row(ws, x, list(range(2, 5)) + list(range(5, fc_cols[0])), fc_cols, hist_black=False)
        _box(ws, h, range(2, fc_cols[-1] + 1))
        _box(ws, t, range(2, fc_cols[-1] + 1))
        rows[key] = dict(a=a, b=b, tot=t, trust=ts)
        r = ts + 2
    return rows


def build_segment(ws, lines):
    """SegmentWise sheet. Columns C.. = 6MFY27, FY28 … (same as Asset Level). Returns {key: row} of the cells Consolidated links to."""
    cols = dict(ACOL)
    sheet_setup(ws, {'A': 2.7, 'B': 52, **{c: 9.1 for c in cols.values()}})
    label(ws, 2, 'Vertis Infrastructure Trust – Segment-wise (Rs. mn)', bold=True, fill=None)
    label(ws, 3, 'Σ of the asset-wise sections on Assumptions (5–15). Toll / HAM / Annuity at 100% (as consolidated); '
                 'Trust-share block (GRICL at 56.8%) feeds the NDCF.', italic=True, fill=None)
    out = {}
    r = 5

    def hdr(r, title):
        label(ws, r, title, bold=True, border_b=True)
        for fy, c in cols.items():
            put(ws, f'{c}{r}', '6MFY27' if fy == FY0 else f'FY{fy % 100}E', bold=True, border_b=True, color=BLACK)

    def rng(key, c):
        L_ = lines[key]
        return (f"Assumptions!$C${L_['a']}:$C${L_['b']}", f"Assumptions!$D${L_['a']}:$D${L_['b']}",
                f"Assumptions!{c}${L_['a']}:{c}${L_['b']}")

    from assumptions import TC
    blocks = []
    for key, title in LINES:
        if key == 'ev_fy':
            continue
        s = r
        hdr(r, title)
        r += 1
        first = r
        for sg in SEGS:
            label(ws, r, sg)
            for fy, c in cols.items():
                sc, _, vc = rng(key, TC[fy])
                put(ws, f'{c}{r}', f'=SUMIF({sc},$B{r},{vc})', fmt=NUM)
            r += 1
        label(ws, r, 'Total', bold=True)
        for fy, c in cols.items():
            put(ws, f'{c}{r}', f'=SUM({c}{first}:{c}{r - 1})', fmt=NUM, bold=True)
        out[key] = r
        r += 1
        if key == 'ebitda':
            for k, sg in enumerate(SEGS):
                label(ws, r, f'{sg} EBITDA margin, %', italic=True)
                for fy, c in cols.items():
                    put(ws, f'{c}{r}', f'=IFERROR({c}{first + k}/{c}{out["rev"] - 3 + k},"")', fmt=PCT1, color=RED, italic=True)
                r += 1
        blocks.append((s, r - 1))
        r += 1

    # Trust share block (NDCF, management presentation format)
    s = r
    hdr(r, 'Trust share (GRICL 56.8%) – used in NDCF (management presentation format)')
    r += 1

    def sp(keys, cond, c):
        parts = []
        for k in keys:
            sc, dc, vc = rng(k, c)
            parts.append(f'SUMPRODUCT(({sc}{cond})*{dc}*{vc})')
        return '=' + '+'.join(parts)

    trust = [('t_toll', 'Toll revenue', ['rev'], '="Toll"'),
             ('t_ann', 'Annuity revenue (HAM / annuity cash: finance + O&M income + principal)', ['rev', 'principal'], '<>"Toll"'),
             ('t_opex', 'Operating expenses incl. premium', ['opex', 'prem'], '<>""'),
             ('t_tax', 'Income tax', ['tax'], '<>""'),
             ('t_mm', 'Major maintenance, capex & WC changes', ['mmr', 'capex', 'wc'], '<>""'),
             ('t_fcff', 'FCFF (check: = toll + annuity − opex − tax − MM/capex/WC)', ['fcff'], '<>""'),
             ('t_aum', 'AUM – EV at FY end attributable to the Trust', ['ev_fy'], '<>""')]
    for key, title, keys, cond in trust:
        label(ws, r, title, bold=key in ('t_fcff', 't_aum'))
        for fy, c in cols.items():
            put(ws, f'{c}{r}', sp(keys, cond, TC[fy]), fmt=NUM, bold=key in ('t_fcff', 't_aum'))
        out[key] = r
        r += 1
    label(ws, r, 'Check: FCFF build − FCFF', italic=True)
    for fy, c in cols.items():
        put(ws, f'{c}{r}', f'=ROUND({c}{out["t_toll"]}+{c}{out["t_ann"]}-{c}{out["t_opex"]}-{c}{out["t_tax"]}-{c}{out["t_mm"]}-{c}{out["t_fcff"]},0)',
            fmt=NUM, color=RED, bold=True)
    out['t_chk'] = r
    blocks.append((s, r))
    last = CIX(cols[max(cols)])
    for a, b in blocks:
        for x in range(a, b + 1):
            _fill_row(ws, x, [2], list(range(3, last + 1)), hist_black=False)
        _box(ws, a, range(2, last + 1))
    ws.freeze_panes = 'C6'
    return out
