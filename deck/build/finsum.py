"""Slides 11-14 (imported from 2QFY27 Outlook Review): update headers and financial tables from the latest model.
Statements and most ratios from NewFinSumm; net debt, ND/E, ND/EBITDA, cash conversion and WC days from Consol."""
import sys, openpyxl
from pptx import Presentation
MODEL = '/root/.claude/uploads/2c0b58ce-5fd3-51e5-88c1-06a103f7e73a/6e3664f3-JSW_Infra_2.xlsx'
wb = openpyxl.load_workbook(MODEL, data_only=True); F = wb['NewFinSumm']; C = wb['Consol']
YRS = ['FY22', 'FY23', 'FY24', 'FY25', 'FY26', 'FY27E', 'FY28E', 'FY29E', 'FY30E']
FCOL = {y: 7 + i for i, y in enumerate(YRS)}          # NewFinSumm: FY22 = col 7 ... FY30E = col 15
CCOL = {y: 11 + i for i, y in enumerate(YRS)}         # Consol:     FY22 = col 11 ... FY30E = col 19
CMP, SH = 325.65, 2330
def f(r): return [F.cell(r, FCOL[y]).value for y in YRS]
def c(r): return [C.cell(r, CCOL[y]).value for y in YRS]
def num(v, d=0, mult=1, neg_paren=False):
    if v is None or v == '' or (isinstance(v, (int, float)) and v == 0 and d == 0 and mult == 1 and False): return '\xa0'
    if not isinstance(v, (int, float)): return '\xa0'
    x = v * mult
    return f'{x:,.{d}f}'
mcap = [SH * CMP if y >= 'FY26' else None for y in YRS]
rev = f(5)
# label -> (values, decimals, multiplier, from FY26 only)
M = {
 'Revenue': (rev, 0, 1), 'EBITDA': (f(7), 0, 1), 'Depreciation': (f(8), 0, 1), 'EBIT': (f(9), 0, 1),
 'Other Income': (f(10), 0, 1), 'Interest expense': (f(11), 0, 1), 'Exceptional items': (f(12), 0, 1), 'PBT': (f(13), 0, 1),
 'Reported PAT (after minority interest)': (f(14), 0, 1), 'Adj PAT': (f(15), 0, 1), 'EPS (Rs.)': (f(16), 1, 1),
 'Net Worth': (f(18), 0, 1), 'Total debt': (f(19), 0, 1), 'Other liabilities and provisions': (f(20), 0, 1),
 'Total Networth and liabilities': (f(21), 0, 1), 'Gross Fixed assets': (f(22), 0, 1), 'Net fixed assets': (f(23), 0, 1),
 'Capital work-in-progress': (f(24), 0, 1), 'Investments': (f(26), 0, 1), 'Cash and bank balances': (f(27), 0, 1),
 'Loans & advances and other assets': (f(28), 0, 1), 'Net working capital': (f(29), 0, 1), 'Total assets': (f(30), 0, 1),
 'Capital Employed': (f(31), 0, 1), 'Invested Capital (CE - cash - CWIP)': (f(32), 0, 1), 'Net debt': (c(233), 0, 1),
 'Cash flows from Operations (Pre-tax)': (f(35), 0, 1), 'Cash flows from Operations (post-tax)': (f(36), 0, 1),
 'Capex': (f(37), 0, 1), 'Free cashflows': (f(38), 0, 1), 'Free cashflows (post interest costs)': (f(39), 0, 1),
 'Cash flows from Investing': (f(40), 0, 1), 'Cash flows from Financing': (f(41), 0, 1), 'Total cash & liquid investments': (f(42), 0, 1),
}
G = {  # slide 12, section-aware (labels repeat: Revenue/EBITDA/Adj PAT)
 ('Growth ratios (%)', 'Revenue'): (f(52), 1, 100), ('Growth ratios (%)', 'EBITDA'): (f(53), 1, 100), ('Growth ratios (%)', 'Adj PAT'): (f(54), 1, 100),
 ('Margin ratios (%)', 'EBITDA'): (f(57), 1, 100), ('Margin ratios (%)', 'Adj PAT'): (f(58), 1, 100),
 ('Performance ratios', 'Pre-tax OCF/EBITDA (%)'): (f(60), 0, 100), ('Performance ratios', 'OCF/IC (%)'): (f(61), 0, 100),
 ('Performance ratios', 'RoE (%)'): (f(62), 0, 100), ('Performance ratios', 'RoCE (%)'): (f(63), 0, 100),
 ('Performance ratios', 'RoCE (Pre-tax) (%)'): (f(64), 0, 100), ('Performance ratios', 'Fixed asset turnover (x)'): (f(66), 1, 1),
 ('Performance ratios', 'Total asset turnover (x)'): (f(67), 1, 1),
 ('Financial stability ratios', 'Net Debt to Equity (x)'): (c(230), 1, 1), ('Financial stability ratios', 'Net Debt to EBITDA (x)'): (c(231), 1, 1),
 ('Financial stability ratios', 'Interest cover (x)'): (f(71), 1, 1), ('Financial stability ratios', 'Cash conversion days'): (c(216), 0, 1),
 ('Financial stability ratios', 'Total Working capital days'): (c(211), 0, 1),
 ('Valuation metrics', 'Fully Diluted Shares (mn)'): (f(75), 0, 1),
 ('Valuation metrics', 'Market cap (Rs.mn)'): (mcap, 0, 1),
 ('Valuation metrics', 'P/E (x)'): (f(77), 0, 1),
 ('Valuation metrics', 'P/Sales (x)'): ([m / r if m else None for m, r in zip(mcap, rev)], 1, 1),
 ('Valuation metrics', 'EV (Rs.mn) (ex-CWIP)'): (f(79), 0, 1), ('Valuation metrics', 'EV/ EBITDA (x)'): (f(80), 0, 1),
 ('Valuation metrics', 'EV/ OCF(x)'): (f(81), 0, 1), ('Valuation metrics', 'FCF Yield (%)'): (f(82), 1, 100),
 ('Valuation metrics', 'Price to BV (x)'): (f(83), 1, 1), ('Valuation metrics', 'Dividend yield (%)'): (f(86), 1, 100),
 ('Valuation metrics', 'Dividend pay-out (%)'): (f(85), 0, 100),
}
VAL_FROM_FY26 = True
import copy
def settext(cell, txt, ref=None):
    tf = cell.text_frame; p = tf.paragraphs[0]
    if p.runs:
        p.runs[0].text = txt
        for r in p.runs[1:]: r._r.getparent().remove(r._r)
    else:
        if ref is not None and ref.text_frame.paragraphs[0].runs:
            src = ref.text_frame.paragraphs[0]
            if src._p.pPr is not None and p._p.pPr is None: p._p.insert(0, copy.deepcopy(src._p.pPr))
            nr = copy.deepcopy(src.runs[0]._r); p._p.append(nr)
            ep = p._p.find('{http://schemas.openxmlformats.org/drawingml/2006/main}endParaRPr')
            if ep is not None: p._p.remove(ep); p._p.append(ep)
            p.runs[-1].text = txt
        else:
            p.add_run().text = txt
    for extra in tf.paragraphs[1:]: extra._p.getparent().remove(extra._p)
prs = Presentation(sys.argv[1])
HDR = 'JSW Infrastructure | Company Update| Rating: ADD | TP: Rs. xx'
for idx in (15, 16, 17, 18):
    for sh in prs.slides[idx].shapes:
        if sh.name == 'COMPANY_DETAILS':
            settext(sh.text_frame.paragraphs[0] and sh, HDR) if False else None
            p = sh.text_frame.paragraphs[0]; p.runs[0].text = HDR
            for r in p.runs[1:]: r._r.getparent().remove(r._r)
miss = []
for idx in (15, 16):
    t = [sh for sh in prs.slides[idx].shapes if getattr(sh, 'has_table', False)][0].table
    sec = None
    for ri, row in enumerate(t.rows):
        cells = list(row.cells); lab = ' '.join(cells[0].text.split())
        if ri == 1:
            for j, y in enumerate(YRS): settext(cells[j + 1], y)
            continue
        if all(cc.text.strip() in ('', '\xa0') for cc in cells[1:]) and lab and ri > 1:
            # section row unless the label is a data row we know (values may be blank in source)
            if (idx == 15 and lab not in M) or (idx == 16 and (sec, lab) not in G and lab.endswith(('ratios', 'ratios (%)', 'metrics'))):
                sec = lab; continue
        if idx == 15:
            if lab not in M: (miss.append(lab) if lab not in ('Financial Statements', 'Profit & Loss', 'Balance Sheet', 'Cash Flow') else None); continue
            vals, d, mul = M[lab]
        else:
            if (sec, lab) not in G: (miss.append((sec, lab)) if lab else None); continue
            vals, d, mul = G[(sec, lab)]
        for j, v in enumerate(vals):
            blank = v is None or (lab == 'Exceptional items' and not v)
            if idx == 16 and sec == 'Valuation metrics' and lab != 'Fully Diluted Shares (mn)' and YRS[j] < 'FY26': blank = True
            settext(cells[j + 1], '\xa0' if blank else num(v, d, mul), cells[-1])
prs.save(sys.argv[1]); print('finsum ok; unmatched:', miss)
