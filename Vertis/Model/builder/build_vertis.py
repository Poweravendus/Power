"""Build the Vertis Infrastructure Trust model on top of the user's DRHP key sheet workbook.
Structure follows the New Energy Infra Trust model: FinSumm, Key (user's Asset Key), Asset Level - Estimate,
Consolidated, IRR."""
import json, sys, datetime as dt, os
import openpyxl
sys.path.insert(0, os.path.dirname(__file__))
from assets import build_assets
from consol import build_consolidated, build_consolidated_rest, R
from irr_fs import build_irr, build_finsumm
from fmt import format_consolidated, format_assets, format_irr
from consol import T0, FC, HSHEET
from assets import START, BLOCK, R as AR
from openpyxl.utils import column_index_from_string as CIX

SP = '/tmp/claude-0/-home-user-Power/562dd684-59fa-5b19-94f2-822ecbb92d34/scratchpad/vt'
KEYBOOK = sys.argv[1]
OUT = sys.argv[2]
HISTMAP = sys.argv[3] if len(sys.argv) > 3 else None

vr = json.load(open(f'{SP}/vr_sep26.json'))
if HISTMAP:
    hm = json.load(open(HISTMAP))
    hist, h1, units, assum_over = hm['hist'], hm['h1'], hm['units'], hm.get('assumptions', {})
else:   # placeholder history for mechanics testing (balanced FY26 BS)
    hist = {'rev': {'FY26': 38192.56}, 'opex': {'FY26': 7000}, 'mmr': {'FY26': 1500}, 'prem': {'FY26': 0}, 'imfee': {'FY26': 400},
            'trustexp': {'FY26': 100}, 'oi': {'FY26': 1700}, 'da': {'FY26': 9000}, 'fin': {'FY26': 7500}, 'ctax': {'FY26': 1500}, 'dtax': {'FY26': 0},
            'nci_pat': {'FY26': 300}, 'dpu': {'FY26': 12.0},
            'unitcap': {'FY26': 150000}, 'oeq': {'FY26': -20000}, 'nci': {'FY26': 6000}, 'debt': {'FY25': 48964, 'FY26': 115483},
            'oncl': {'FY26': 1000}, 'mmr_prov': {'FY26': 2000}, 'dtl': {'FY26': 3000},
            'intang': {'FY26': 160000}, 'ppe': {'FY26': 500}, 'hamfa': {'FY26': 70000}, 'goodwill': {'FY26': 5000}, 'otnca': {'FY26': 2483},
            'recv': {'FY26': 1000}, 'cash': {'FY26': 10000}, 'otca': {'FY26': 2000}, 'pay': {'FY26': 1500}, 'otcl': {'FY26': 3500},
            'ndcf': {'FY26': 18991.81}}
    q1, units = {}, {'FY26': 1600.0}
    assum_over = {}

MGMT_NDCF = {
    'FY25': dict(nd_toll=17049, nd_ann=3014, nd_opex=-3005, nd_tre=851, nd_oth=82, nd_tax=-1126, nd_mm=-3106, nd_spvdebt=-272,
                 nd_spvoth=4019, nd_ttre=142, nd_texp=-409, nd_tres=0, nd_tdebt=-3461),
    'FY26': dict(nd_toll=25249, nd_ann=14796, nd_opex=-4895, nd_tre=569, nd_oth=691, nd_tax=-2457, nd_mm=-1334, nd_spvdebt=-1611,
                 nd_spvoth=-1911, nd_ttre=271, nd_texp=-812, nd_tres=-256, nd_tdebt=-9615),
    'H1FY27': dict(nd_toll=14037, nd_ann=8158, nd_opex=-2417, nd_tre=275, nd_oth=121, nd_tax=-1160, nd_mm=-407, nd_spvdebt=-95,
                   nd_spvoth=-1817, nd_ttre=72, nd_texp=-461, nd_tres=519, nd_tdebt=-6697)}
a = dict(mgmt_ndcf=MGMT_NDCF, h1_adj={'hamfa': -2433.53, 'nhai': 181.72, 'prov_nc': 1088.78, 'oncl_oth': -3.23, 'ntax': 175.47, 'onca': -665.56, 'oca': -90.18,
                 'ocfl': -123.85, 'ocl': -110.91, 'prov_c': -848.91, 'ctl': -96.94, 'bank': 1991.70, 'cinv': -746.79,
                 'days': {'recv_d': 10.0, 'inv_d': 6.3, 'pay_d': 66.1},
                 'noncash_oi': 1063.05, 'tax_factor': 0.41, 'nci_div': 515.17, 'net_draw': 10724.30},
         facilities=[
    ('RTL-I / II (Trust)', 14097.39, 2041, 2027, 'RTL-II: 66 quarterly instalments to 30-Jun-2040'),
    ('RTL-III (Trust)', 35151.87, 2040, 2027, '60 structured quarterly instalments to 31-Mar-2040'),
    ('RTL-IV (Trust)', 29117.61, 2042, 2027, '69 structured quarterly instalments to 31-Mar-2042'),
    ('RTL-V (Trust)', 3960.46, 2042, 2027, '64 structured quarterly instalments to 31-Dec-2041'),
    ('NCD Series II (Trust, 8.25%)', 2353.49, 2030, 2027, '28 structured quarterly instalments to 22-Sep-2029'),
    ('NCD Series IV (Trust, 7.40%)', 8857.55, 2042, 2027, '67 structured quarterly instalments to 31-Dec-2041'),
    ('GRICL NCDs (9%)', 594.23, 2030, 2027, '28 half-yearly instalments to Mar-2030'),
    ('NCD Series III (Trust, bullet 18-Jan-27) – refinanced', 4994.96, 2042, 2028, 'Bullet Jan-27 assumed refinanced; new debt amortises FY28–FY42'),
    ('NCD Series V (Trust, bullet 26-Jun-28) – refinanced', 8000.00, 2042, 2030, 'Bullet Jun-28 (FY29) assumed refinanced; amortises FY30–FY42'),
    ('Commercial paper (Trust) – rolled / refinanced', 7163.71, 2042, 2028, 'Short-term, rolled; assumed termed out FY28–FY42'),
    ('Borrowings drawn Jul–Sep-26 (net, terms not disclosed)', None, 2042, 2027, 'Balancing to 30-Sep-26 reported borrowings; assumed amortising to FY42')],
         aum_hist={'FY24': dict(ev=96624, gricl_debt=1085.57, gricl_cash_attr=17100 - 12312),
                   'FY25': dict(ev=191501, gricl_debt=840.07, gricl_cash_attr=18480 - 16634),
                   'FY26': dict(ev=263514, gricl_debt=593.56, gricl_cash_attr=18475 - 17407)},
         val_date=dt.datetime(2026, 9, 30), gricl_debt=593.56, gricl_cash=2028.0, payout=1.0, payout_note='Assumption: 100% of NDCF (Trust has distributed ~all NDCF historically)',
         im_esc=0.05, cash_yield=0.06, int_rate=0.0732, offer=0, offer_debt=0, issue_price=106.43, aum_drhp=273391, debt_drhp=115483)
a.update(assum_over)

wb = openpyxl.load_workbook(KEYBOOK)
for n in ('FinSumm', 'Traffic', 'Assumptions', 'SegmentWise', 'Sensitivity', 'Asset Level - Estimate', 'Consolidated', 'IRR', 'H1 FY27 Actual', 'Qtrly'):
    if n in wb.sheetnames:
        del wb[n]
fs = wb.create_sheet('FinSumm', 0)
wt = wb.create_sheet('Assumptions')
wa = wb.create_sheet('Asset Level - Estimate')
wsg = wb.create_sheet('SegmentWise')
wc = wb.create_sheet('Consolidated')
wi = wb.create_sheet('IRR')
wq = wb.create_sheet('Qtrly')
from qtrly import merge as _qmerge, build_qtrly
_Q = _qmerge([f'{SP}/qtr/qA.json', f'{SP}/qtr/qB.json', f'{SP}/qtr/qC.json'], json.load(open(f'{SP}/hist.json'))['other']['distributions_declared_by_quarter'])
_tq = json.load(open(f'{SP}/traffic/traffic.json')) if os.path.exists(f'{SP}/traffic/traffic.json') else None
QBS = dict(nci_div=515.17, lines=[
    ('unitcap', 'Unit capital', 128610.63, 128610.63), ('oeq', 'Other equity (retained earnings)', -47446.16, -50600.94),
    ('roc', 'Distribution – repayment of capital', -16993.34, -18257.95), ('nci', 'Non-controlling interest (GRICL)', 3559.85, 3535.23),
    ('sub', 'bs_teq', 'Total equity', ['bs_unitcap', 'bs_oeq', 'bs_roc', 'bs_nci']),
    ('debt_lt', 'Long-term borrowings', 100163.40, 97868.71), ('debt_st', 'Short-term borrowings (incl. current maturities, CP)', 15576.41, 28595.40),
    ('sub', 'bs_debt', 'Total borrowings', ['bs_debt_lt', 'bs_debt_st']),
    ('nhai', 'Other financial liabilities – NC (NHAI / PWD deferred payments)', 1631.88, 1813.60),
    ('prov_nc', 'Provisions – non-current (major maintenance)', 1717.63, 2806.41), ('dtl', 'Deferred tax liabilities (net)', 5721.91, 6343.77),
    ('oncl_oth', 'Other non-current liabilities', 30.16, 26.93),
    ('pay', 'Trade payables', 1681.48, 1433.94), ('ocfl', 'Other financial liabilities – current', 1923.03, 1799.18),
    ('ocl', 'Other current liabilities', 521.48, 410.57), ('prov_c', 'Provisions – current (incl. major maintenance)', 3684.02, 2835.11),
    ('ctl', 'Current tax liabilities (net)', 111.67, 14.73),
    ('sub', 'bs_tel', 'Total equity and liabilities', ['bs_teq', 'bs_debt', 'bs_nhai', 'bs_prov_nc', 'bs_dtl', 'bs_oncl_oth', 'bs_pay', 'bs_ocfl', 'bs_ocl', 'bs_prov_c', 'bs_ctl']),
    ('intang', 'Intangible assets – toll concession rights (net)', 113676.06, 108249.45), ('ppe', 'Property, plant & equipment (incl. CWIP)', 791.18, 751.06),
    ('hamfa', 'Receivable under service concession – HAM / annuity', 63775.25, 61341.72),
    ('onfa', 'Other financial assets – NC (excl. SCA receivable)', 669.44, 669.44), ('dta', 'Deferred tax assets (net)', 1014.83, 1014.70),
    ('ntax', 'Non-current tax assets (net)', 1243.77, 1419.24), ('onca', 'Other non-current assets', 1461.52, 795.96),
    ('inv', 'Inventories', 114.13, 137.59), ('recv', 'Trade receivables', 886.82, 1134.14),
    ('cash_ce', 'Cash and cash equivalents', 7670.48, 21376.72), ('bank', 'Bank balances other than cash (deposits)', 4966.00, 6957.70),
    ('cinv', 'Current investments (liquid funds)', 1863.28, 1116.49), ('ocfa', 'Other financial assets – current (excl. SCA receivable)', 294.09, 294.09),
    ('oca', 'Other current assets', 2067.20, 1977.02),
    ('sub', 'bs_ta', 'Total assets', ['bs_intang', 'bs_ppe', 'bs_hamfa', 'bs_onfa', 'bs_dta', 'bs_ntax', 'bs_onca', 'bs_inv', 'bs_recv', 'bs_cash_ce', 'bs_bank', 'bs_cinv', 'bs_ocfa', 'bs_oca']),
    ('chk', 'bs_chk', 'Check (equity & liabilities − assets)', 'bs_tel', 'bs_ta')])
qx = build_qtrly(wq, _Q, _tq, QBS)
from assumptions import build_assumptions
_vrmap = {k: {r['fy']: (r.get('revenue', 0.0), r.get('premium', 0.0)) for r in vv['rows']} for k, vv in vr.items() if isinstance(vv, dict) and 'rows' in vv}
_th = json.load(open(f'{SP}/traffic/traffic_model.json')) if os.path.exists(f'{SP}/traffic/traffic_model.json') else {}
trows, tinp = build_assumptions(wt, vr, _th)
from traffic import LASTFY as _LF
for _k, _d in trows.items():
    _d['lastfy'], _d['lastm'] = _LF[_k][0], _LF[_k][1]
_alrev = {}
info, meta = build_assets(wa, vr, f'=Consolidated!$C${R["as_hdr"] + 1}', trows, tinp, _alrev)
from assumptions import link_revenue
link_revenue(wt, trows, _alrev)
from seg import build_asset_lines, build_segment
from assumptions import TC as _TC
_lines = build_asset_lines(wt, info, wt.max_row + 3, _TC)
import consol as _cs
_cs.QX['cols'], _cs.QX['rows'] = qx
_cs.SEG.update(build_segment(wsg, _lines))
build_consolidated(wc, hist, {}, info, units, a, None)
rng = build_consolidated_rest(wc, hist, {}, info, a, qx)
wc.freeze_panes = 'C4'
build_irr(wi)
build_finsumm(fs)
format_consolidated(wc, R, T0, 3, CIX(FC[max(FC)]))
format_assets(wa, info, START, BLOCK, AR, meta['sum_first'], meta['sum_total'])
format_irr(wi, [13, 23, 33, 43], wi.max_column)
wb.save(OUT)
print('saved', OUT, meta, rng)
