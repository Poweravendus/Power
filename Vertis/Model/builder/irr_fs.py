"""IRR and FinSumm sheets for the Vertis model (layout as the New Energy Infra Trust model)."""
import datetime as dt
from vstyle import *
from consol import R, FC, HC, H1, FY0, FYN

CS = 'Consolidated'


def build_irr(ws, exit_fy=2031):
    sheet_setup(ws, {'A': 2.7, 'B': 44, 'C': 10, **{L(k): 9.9 for k in range(4, 80)}})
    AS = R['as_hdr']
    label(ws, 2, 'Vertis Infrastructure Trust – HTM Returns', bold=True)
    label(ws, 3, 'Rs mn unless stated', italic=True)
    label(ws, 4, 'No. of units, mn', note='Linked: FY27E units (post Offer)')
    put(ws, 'C4', f'={CS}!{FC[FY0]}{R["units"]}', fmt=NUM1)
    label(ws, 5, 'Entry price, Rs./ unit', note='Linked: issue price assumption (DRHP [●]; placeholder = reported FV NAV at 30-Sep-26)')
    put(ws, 'C5', f'={CS}!$C${AS + 9}', fmt=NUM2)
    label(ws, 6, 'Entry value, Rs. mn')
    put(ws, 'C6', '=C4*C5', fmt=NUM)
    # AUM & NAV table
    label(ws, 8, 'Assets Under Management & Net Asset Value', bold=True, border_b=True)
    for j, (fy, c) in enumerate(FC.items()):
        col = L(3 + j)
        put(ws, f'{col}8', f'={CS}!{c}$3', bold=True, border_b=True)
        put(ws, f'{col}9', f'={CS}!{c}{R["aum"]}', fmt=NUM)
        put(ws, f'{col}10', f'={CS}!{c}{R["nav"]}', fmt=NUM)
        put(ws, f'{col}11', f'={CS}!{c}{R["navpu"]}', fmt=NUM2)
    label(ws, 9, 'AUM, Rs. mn')
    label(ws, 10, 'NAV, Rs. mn')
    label(ws, 11, 'NAV, Rs./ unit')

    # quarters: entry at valuation date, then quarter ends Sep-26 .. Mar-44
    qd, d = [], dt.date(2026, 12, 31)
    while d <= dt.date(FYN, 3, 31):
        qd.append(d)
        m = d.month + 3
        y = d.year + (m - 1) // 12
        m = (m - 1) % 12 + 1
        d = dt.date(y, m, [31, 29 if y % 4 == 0 else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1])
    ncol = len(qd)
    lastq = L(4 + ncol - 1)
    fyl = lambda d: f'FY{(d.year + 1 if d.month >= 4 else d.year) % 100}E'

    def block(top, title, exit_col=None, per_unit=False):
        label(ws, top, title, bold=True, border_b=True)
        label(ws, top + 1, 'Financial year')
        label(ws, top + 2, 'Date', note='Entry at valuation date 30-Sep-26; quarter-end dates thereafter (as IndiGrid)')
        label(ws, top + 3, 'Entry Price, Rs. mn' if not per_unit else 'Entry Price, Rs./ unit')
        label(ws, top + 4, 'Distribution, Rs. mn' if not per_unit else 'Distribution, Rs./ unit', note='Annual distribution ÷ 4; FY27E = Q2–Q4 FY27 paid after 30-Sep-26 ÷ 2')
        label(ws, top + 5, 'Exit NAV' + (', Rs./ unit' if per_unit else ', Rs. mn'))
        label(ws, top + 6, 'Total Cash', bold=True)
        label(ws, top + 7, 'IRR', bold=True)
        put(ws, f'C{top + 2}', f'={CS}!$C${AS + 1}', fmt=DATE)
        put(ws, f'C{top + 3}', '=-C5' if per_unit else '=-C6', fmt=NUM2 if per_unit else NUM)
        put(ws, f'C{top + 4}', 0, fmt=NUM, color=BLACK)
        put(ws, f'C{top + 5}', 0, fmt=NUM, color=BLACK)
        put(ws, f'C{top + 6}', f'=C{top + 3}+C{top + 4}+C{top + 5}', fmt=NUM2 if per_unit else NUM, bold=True)
        for k, d in enumerate(qd):
            col = L(4 + k)
            put(ws, f'{col}{top + 1}', fyl(d), color=BLACK)
            put(ws, f'{col}{top + 2}', d, fmt=DATE, color=BLACK)
            put(ws, f'{col}{top + 3}', 0, fmt=NUM, color=BLACK)
            dist = f'HLOOKUP({col}{top + 1},{CS}!$F$3:${list(FC.values())[-1]}${R["di_post"]},{R["di_post"] - 2},0)/IF({col}{top + 1}="FY27E",2,4)'
            if per_unit:
                dist = f'{dist}/HLOOKUP({col}{top + 1},{CS}!$F$3:${list(FC.values())[-1]}${R["units"]},{R["units"] - 2},0)'
            in_hold = exit_col is None or k <= exit_col
            put(ws, f'{col}{top + 4}', f'={dist}' if in_hold else 0, fmt=NUM2 if per_unit else NUM)
            if exit_col is not None and k == exit_col:
                ex = f'HLOOKUP({col}{top + 1},{CS}!$F$3:${list(FC.values())[-1]}${R["navpu"] if per_unit else R["nav"]},{(R["navpu"] if per_unit else R["nav"]) - 2},0)'
                put(ws, f'{col}{top + 5}', f'={ex}', fmt=NUM2 if per_unit else NUM)
            else:
                put(ws, f'{col}{top + 5}', 0, fmt=NUM, color=BLACK)
            put(ws, f'{col}{top + 6}', f'={col}{top + 3}+{col}{top + 4}+{col}{top + 5}', fmt=NUM2 if per_unit else NUM, bold=True)
        put(ws, f'C{top + 7}', f'=XIRR(C{top + 6}:{lastq}{top + 6},C{top + 2}:{lastq}{top + 2})', fmt=PCT1, bold=True, fill=KEY_FILL)

    block(13, 'IRR based on Distributions – hold to maturity (no exit value)')
    block(23, 'IRR based on Distributions, on a per unit basis – hold to maturity', per_unit=True)
    ex = [k for k, d in enumerate(qd) if d == dt.date(exit_fy, 3, 31)][0]
    block(33, f'IRR based on Distributions – exit at NAV at end of FY{exit_fy % 100}', exit_col=ex)
    block(43, f'IRR based on Distributions, per unit – exit at NAV at end of FY{exit_fy % 100}', exit_col=ex, per_unit=True)
    ws.freeze_panes = 'C1'


def build_finsumm(ws):
    """Abridged financials + ratios, laid out and formatted as the New Energy Infra Trust model FinSumm."""
    from openpyxl.styles import PatternFill, Border, Side, Alignment
    BAR = PatternFill('solid', fgColor='FF336699')
    HDR = PatternFill('solid', fgColor='FF4D4D4D')
    WHITE = PatternFill('solid', fgColor='FFFFFFFF')
    G = Side(style='thin', color='FFBFBFBF')
    W = Side(style='thin', color='FFFFFFFF')
    cols = list(HC.values()) + [H1] + list(FC.values())
    lastc = cols[-1]
    nc = len(cols) + 1                       # B + data columns
    NOTE = L(3 + len(cols) + 1)              # notes column after a spacer
    sheet_setup(ws, {'A': 2.86, 'B': 40, **{c: 10.86 for c in cols}, L(3 + len(cols)): 2.86, NOTE: 70})
    FY27 = FC[FY0]
    AS = R['as_hdr']
    prevc = {c: (None if j == 0 else ('E' if c == FY27 else cols[j - 1])) for j, c in enumerate(cols)}
    allcols = ['B'] + cols

    def bar(r, text=None):
        for c in allcols:
            x = ws[f'{c}{r}']
            x.fill = BAR
            x.font = font(True, 'FFFFFFFF')
        if text:
            ws[f'B{r}'] = text

    def header(r, with_years=True, sub=None):
        for c in allcols:
            x = ws[f'{c}{r}']
            x.fill = HDR
            x.font = font(True, 'FFFFFFFF')
            x.alignment = Alignment(horizontal='left' if c == 'B' else 'right')
            x.border = Border(left=W if c != 'B' else None, right=W)
            if with_years and c != 'B':
                x.value = f'={CS}!{c}$3'
        if sub:
            ws[f'B{r}'] = sub

    def section(r, title):
        for c in allcols:
            x = ws[f'{c}{r}']
            x.fill = GREY_LAB
            x.font = font(True)
            x.border = Border(top=G, bottom=G)
        ws[f'B{r}'] = title

    def lines(r0, items):
        """items: (label, fn(c)->formula or None, fmt, bold, note, skip_cols)"""
        for k, (t, fn, fmt, bold, note, skip) in enumerate(items):
            r = r0 + k
            band = GREY_DAT if k % 2 == 0 else WHITE
            brd = Border(top=G if k > 0 else None, bottom=G if k == len(items) - 1 else None)
            for c in allcols:
                x = ws[f'{c}{r}']
                x.fill = band
                x.border = brd
                x.font = font(bold)
                if c == 'B':
                    x.value = t
                    continue
                x.number_format = fmt
                x.alignment = Alignment(horizontal='right')
                if c in skip:
                    continue
                v = fn(c, r)
                if v is not None:
                    x.value = v
            if note:
                n = ws[f'{NOTE}{r}']
                n.value = note
                n.font = font(False, 'FF808080', True, size=8)
        return r0 + len(items)

    C_ = lambda key: (lambda c, r: f'={CS}!{c}{R[key]}')
    hist = list(HC.values())
    h1 = [H1]
    act = hist + h1
    prior_needed = [cols[0], H1]                      # no prior period for FY24; H1 is a half year
    NUMf, NUM1f, NUM2f, PCTf = '#,##0_);\\(#,##0\\);"–"_)', '#,##0.0_);\\(#,##0.0\\);"–"_)', '#,##0.00_);\\(#,##0.00\\);"–"_)', '0.0%;\\(0.0%\\);"–"'

    bar(1, 'Abridged Financial Statements – Consolidated (Vertis Infrastructure Trust)')
    header(2, sub='Rs. mn')
    ws[f'{NOTE}2'] = 'Source / logic'
    ws[f'{NOTE}2'].font = font(True)
    header(3, with_years=False)
    ws[f'{H1}3'] = 'Apr–Sep 26'
    r = 4
    section(r, 'Profit & Loss'); r += 1
    pl0 = r
    pl = [('Revenue', C_('rev'), NUMf, True, 'Linked: Consolidated P&L', []),
          ('EBITDA', C_('ebitda'), NUMf, False, 'Linked: Consolidated P&L', []),
          ('Depreciation', C_('da'), NUMf, False, 'Linked: Consolidated P&L (incl. exceptional items in history)', []),
          ('EBIT', lambda c, r: f'={c}{pl0 + 1}-{c}{pl0 + 2}', NUMf, False, 'EBITDA − depreciation', []),
          ('Other Income', C_('oi'), NUMf, False, 'Linked: Consolidated P&L', []),
          ('Interest expense', C_('fin'), NUMf, False, 'Linked: Consolidated P&L', []),
          ('PBT', lambda c, r: f'={c}{pl0 + 3}+{c}{pl0 + 4}-{c}{pl0 + 5}', NUMf, False, 'EBIT + other income − interest', []),
          ('Tax', C_('ttax'), NUMf, False, 'Linked: Consolidated P&L', []),
          ('Reported PAT', lambda c, r: f'={c}{pl0 + 6}-{c}{pl0 + 7}', NUMf, True, 'PBT − tax; ties to Consolidated PAT', []),
          ('Less: non-controlling interest (GRICL 43.2%)', C_('nci_pat'), NUMf, False, 'Linked: Consolidated P&L', []),
          ('PAT attributable to unitholders', lambda c, r: f'={c}{pl0 + 8}-{c}{pl0 + 9}', NUMf, True, 'Reported PAT − NCI', []),
          ('No. of units, mn', C_('units'), NUM1f, False, 'Linked: Consolidated', []),
          ('EPU (Rs./ unit)', lambda c, r: f'=IFERROR({c}{pl0 + 10}/{c}{pl0 + 11},0)', NUM2f, False, 'PAT attributable ÷ units', []),
          ('Distribution, Rs. mn', C_('dist'), NUMf, False, 'Linked: Consolidated (H1 declared + H2 in FY27E)', hist),
          ('DPU, Rs./ unit', C_('dpu'), NUM2f, True, 'Linked: Consolidated (declared DPU)', [])]
    r = lines(r, pl)
    P = {k: pl0 + i for i, k in enumerate(['rev', 'ebitda', 'da', 'ebit', 'oi', 'fin', 'pbt', 'tax', 'pat', 'nci', 'patu', 'units', 'epu', 'dist', 'dpu'])}
    r += 1
    section(r, 'Balance Sheet'); r += 1
    b0 = r
    bs = [('Net Worth (incl. NCI)', C_('teq'), NUMf, False, 'Linked: Consolidated total equity', []),
          ('Total debt', C_('debt'), NUMf, False, 'Linked: Consolidated borrowings', []),
          ('Other liabilities and provisions', lambda c, r: f'={CS}!{c}{R["tncl"]}+{CS}!{c}{R["tcl"]}', NUMf, False, 'Non-current liabilities (excl. debt) + current liabilities', []),
          ('Total Networth and liabilities', lambda c, r: f'=SUM({c}{b0}:{c}{b0 + 2})', NUMf, True, None, []),
          ('Toll concession intangibles & PPE (net)', lambda c, r: f'={CS}!{c}{R["intang"]}+{CS}!{c}{R["ppe"]}', NUMf, False, 'Linked: Consolidated', []),
          ('HAM / annuity financial assets', C_('hamfa'), NUMf, False, 'Linked: Consolidated (service concession receivable)', []),
          ('Goodwill & other non-current assets', lambda c, r: f'={CS}!{c}{R["goodwill"]}+{CS}!{c}{R["otnca"]}', NUMf, False, 'Linked: Consolidated', []),
          ('Cash and bank balances', C_('cash'), NUMf, False, 'Incl. bank deposits and liquid investments', []),
          ('Receivables & other current assets', lambda c, r: f'={CS}!{c}{R["recv"]}+{CS}!{c}{R["otca"]}', NUMf, False, 'Linked: Consolidated', []),
          ('Total assets', lambda c, r: f'=SUM({c}{b0 + 4}:{c}{b0 + 8})', NUMf, True, None, []),
          ('Capital Employed', lambda c, r: f'={c}{b0 + 9}-{c}{b0 + 2}', NUMf, False, 'Total assets − other liabilities', []),
          ('Invested Capital (CE − cash)', lambda c, r: f'={c}{b0 + 10}-{c}{b0 + 7}', NUMf, False, None, []),
          ('Net debt', lambda c, r: f'={c}{b0 + 1}-{c}{b0 + 7}', NUMf, True, 'Total debt − cash', [])]
    r = lines(r, bs)
    B = {k: b0 + i for i, k in enumerate(['nw', 'debt', 'othl', 'tl', 'fa', 'ham', 'gw', 'cash', 'oca', 'ta', 'ce', 'ic', 'nd'])}
    label(ws, r, 'Check (liabilities − assets)', fill=None)
    ws[f'B{r}'].font = font(False, 'FFFF0000')
    for c in cols:
        put(ws, f'{c}{r}', f'=ROUND({c}{B["tl"]}-{c}{B["ta"]},0)', fmt=NUMf, color='FFFF0000', fill=None)
    r += 2
    section(r, 'Cash Flow'); r += 1
    c0 = r
    cf = [('Cash flows from Operations (Pre-tax)', C_('cf_opwc'), NUMf, False, 'Linked: Consolidated CFS (FY27E = H1 actual + H2)', []),
          ('Cash flows from Operations (post-tax)', C_('cfo'), NUMf, False, 'Linked: Consolidated CFS', []),
          ('Capex', C_('cf_capex'), NUMf, False, 'Linked: Consolidated CFS', []),
          ('Free cashflows', lambda c, r: f'={c}{c0 + 1}+{c}{c0 + 2}', NUMf, False, 'OCF (post-tax) + capex', []),
          ('Free cashflows (post interest costs)', lambda c, r: f'={c}{c0 + 3}+{CS}!{c}{R["cf_finpaid"]}', NUMf, False, 'FCF − finance cost paid', []),
          ('Cash flows from Investing', C_('cfi'), NUMf, False, 'Linked: Consolidated CFS', []),
          ('Cash flows from Financing', C_('cff'), NUMf, False, 'Linked: Consolidated CFS', []),
          ('NDCF (Trust)', C_('ndcf'), NUMf, True, 'History: reported NDCF; forecast: Consolidated NDCF build-up', []),
          ('Total cash & liquid investments', lambda c, r: f'={c}{B["cash"]}', NUMf, False, None, [])]
    r = lines(r, cf)
    CF = {k: c0 + i for i, k in enumerate(['ocfp', 'ocf', 'capex', 'fcf', 'fcfi', 'cfi', 'cff', 'ndcf', 'cash'])}
    r += 1
    bar(r); r += 1
    header(r); r += 1

    def ratio_block(r, title, items):
        section(r, title)
        return lines(r + 1, items)

    pv = lambda c: prevc[c]
    noprior = [cols[0], H1]
    r = ratio_block(r, 'Key variables (InvIT specific)', [
        ('AUM – EV attributable to the Trust, Rs. mn', C_('aum'), NUMf, False, 'H1FY27A: valuation report 30-Sep-26; forecast: NPV of remaining SPV FCFF', hist),
        ('NAV, Rs. mn', C_('nav'), NUMf, False, 'AUM − attributable net debt', hist),
        ('NAV, Rs./ unit (model)', C_('navpu'), NUM2f, True, 'Linked: Consolidated', hist),
        ('NAV, Rs./ unit (reported, fair value)', C_('navpu_rep'), NUM2f, False, 'Reported Statement of Net Assets at Fair Value', list(FC.values())),
        ('Net debt (attributable) / AUM', C_('ndaum'), PCTf, False, 'SEBI leverage reference (AUM excl. cash)', hist),
        ('Distribution / NDCF', lambda c, r: f'=IFERROR({c}{P["dist"]}/{c}{CF["ndcf"]},0)', PCTf, False, None, hist)])
    r += 1
    r = ratio_block(r, 'Growth ratios', [
        ('Revenue', lambda c, r: f'=IFERROR({c}{P["rev"]}/{pv(c)}{P["rev"]}-1,0)', PCTf, False, 'FY27E vs FY26 (H1 not compared)', noprior),
        ('EBITDA', lambda c, r: f'=IFERROR({c}{P["ebitda"]}/{pv(c)}{P["ebitda"]}-1,0)', PCTf, False, None, noprior),
        ('Adj PAT (attributable)', lambda c, r: f'=IFERROR({c}{P["patu"]}/{pv(c)}{P["patu"]}-1,0)', PCTf, False, None, noprior),
        ('DPU', lambda c, r: f'=IFERROR({c}{P["dpu"]}/{pv(c)}{P["dpu"]}-1,0)', PCTf, False, None, noprior)])
    r += 1
    r = ratio_block(r, 'Margin ratios', [
        ('EBITDA', lambda c, r: f'=IFERROR({c}{P["ebitda"]}/{c}{P["rev"]},0)', PCTf, False, None, []),
        ('Adj PAT (attributable)', lambda c, r: f'=IFERROR({c}{P["patu"]}/{c}{P["rev"]},0)', PCTf, False, None, [])])
    r += 1
    avg = lambda c, row: f'AVERAGE({pv(c)}{row},{c}{row})'
    r = ratio_block(r, 'Performance ratios', [
        ('Pre-tax OCF/EBITDA (%)', lambda c, r: f'=IFERROR({c}{CF["ocfp"]}/{c}{P["ebitda"]},0)', PCTf, False, None, []),
        ('OCF/IC (%)', lambda c, r: f'=IFERROR({c}{CF["ocf"]}/{c}{B["ic"]},0)', PCTf, False, None, h1),
        ('RoE (%)', lambda c, r: f'=IFERROR({c}{P["pat"]}/{avg(c, B["nw"])},0)', PCTf, False, None, noprior),
        ('RoCE (%)', lambda c, r: f'=IFERROR(({c}{P["ebit"]}-{c}{P["tax"]})/{avg(c, B["ce"])},0)', PCTf, False, None, noprior),
        ('RoCE (Pre-tax)', lambda c, r: f'=IFERROR(({c}{P["ebit"]}+{c}{P["oi"]})/{avg(c, B["ce"])},0)', PCTf, False, None, noprior),
        ('RoIC (Pre-tax)', lambda c, r: f'=IFERROR({c}{P["ebit"]}/{avg(c, B["ic"])},0)', PCTf, False, None, noprior),
        ('Fixed asset turnover (x)', lambda c, r: f'=IFERROR({c}{P["rev"]}/{avg(c, B["fa"])},0)', NUM2f, False, None, noprior),
        ('Total asset turnover (x)', lambda c, r: f'=IFERROR({c}{P["rev"]}/{avg(c, B["ta"])},0)', NUM2f, False, None, noprior)])
    r += 1
    r = ratio_block(r, 'Financial stability ratios', [
        ('Net Debt to Equity (x)', lambda c, r: f'=IFERROR({c}{B["nd"]}/{c}{B["nw"]},0)', NUM2f, False, None, []),
        ('Net Debt to EBITDA (x)', lambda c, r: f'=IFERROR({c}{B["nd"]}/{c}{P["ebitda"]},0)', NUM1f, False, 'H1 not shown (half-year EBITDA)', h1),
        ('Interest cover (x)', lambda c, r: f'=IFERROR({c}{CF["ocf"]}/{c}{P["fin"]},0)', NUM1f, False, 'OCF (post-tax) ÷ interest', []),
        ('Receivable days', lambda c, r: f'={CS}!{c}{R["recv_d"]}', NUMf, False, 'H1 annualised', []),
        ('Payable days', lambda c, r: f'={CS}!{c}{R["pay_d"]}', NUMf, False, 'H1 annualised', [])])
    r += 1
    price = f'{CS}!$C${AS + 9}'
    vr = r + 1
    r = ratio_block(r, 'Valuation metrics', [
        ('Price per unit (Rs.)', lambda c, r: f'={price}', NUM2f, False, 'Issue price assumption (DRHP [●])', act),
        ('Fully Diluted Units (mn)', lambda c, r: f'={c}{P["units"]}', NUMf, False, None, act),
        ('Market cap (Rs.mn)', lambda c, r: f'={c}{vr}*{c}{vr + 1}', NUMf, False, None, act),
        ('P/E (x)', lambda c, r: f'=IFERROR({c}{vr}/{c}{P["epu"]},0)', NUM1f, False, None, act),
        ('P/OCF (x)', lambda c, r: f'=IFERROR({c}{vr + 2}/{c}{CF["ocf"]},0)', NUM1f, False, None, act),
        ('EV (Rs.mn)', lambda c, r: f'={c}{vr + 2}+{c}{B["debt"]}-{c}{B["cash"]}', NUMf, False, 'Market cap + debt − cash', act),
        ('EV/ EBITDA (x)', lambda c, r: f'=IFERROR({c}{vr + 5}/{c}{P["ebitda"]},0)', NUM1f, False, None, act),
        ('EV/ OCF (x)', lambda c, r: f'=IFERROR({c}{vr + 5}/{c}{CF["ocf"]},0)', NUM1f, False, None, act),
        ('FCF Yield (%)', lambda c, r: f'=IFERROR({c}{CF["fcf"]}/{c}{vr + 2},0)', PCTf, False, None, act),
        ('NAV, Rs./ unit', lambda c, r: f'={CS}!{c}{R["navpu"]}', NUM2f, False, None, act),
        ('Price to NAV (x)', lambda c, r: f'=IFERROR({c}{vr}/{c}{vr + 9},0)', NUM2f, False, None, act),
        ('DPU (Rs.)', lambda c, r: f'={c}{P["dpu"]}', NUM2f, False, None, act),
        ('Distribution yield (%)', lambda c, r: f'=IFERROR({c}{vr + 11}/{c}{vr},0)', PCTf, False, 'DPU ÷ issue price', act),
        ('Distribution / OCF (%)', lambda c, r: f'=IFERROR({c}{P["dist"]}/{c}{CF["ocf"]},0)', PCTf, False, None, act)])
    for rr in range(1, r + 1):
        ws.row_dimensions[rr].height = 12.75
    ws.freeze_panes = 'C4'
