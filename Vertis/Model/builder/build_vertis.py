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
from consol import T0, FC, H1
from assets import START, BLOCK, R as AR
from openpyxl.utils import column_index_from_string as CIX

SP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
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

a = dict(val_date=dt.datetime(2026, 9, 30), gricl_debt=593.56, gricl_cash=2028.0, payout=1.0, payout_note='Assumption: 100% of NDCF (Trust has distributed ~all NDCF historically)',
         im_esc=0.05, cash_yield=0.06, int_rate=0.0732, offer=0, offer_debt=0, issue_price=106.43, aum_drhp=273391, debt_drhp=115483)
a.update(assum_over)

wb = openpyxl.load_workbook(KEYBOOK)
for n in ('FinSumm', 'Asset Level - Estimate', 'Consolidated', 'IRR'):
    if n in wb.sheetnames:
        del wb[n]
fs = wb.create_sheet('FinSumm', 0)
wa = wb.create_sheet('Asset Level - Estimate')
wc = wb.create_sheet('Consolidated')
wi = wb.create_sheet('IRR')
info, meta = build_assets(wa, vr, f'=Consolidated!$C${R["as_hdr"] + 1}')
build_consolidated(wc, hist, h1, info, units, a)
rng = build_consolidated_rest(wc, hist, h1, info, a)
wc.freeze_panes = 'C4'
build_irr(wi)
build_finsumm(fs)
format_consolidated(wc, R, T0, 4, CIX(FC[max(FC)]))
format_assets(wa, info, START, BLOCK, AR, meta['sum_first'], meta['sum_total'])
format_irr(wi, [13, 23, 33, 43], wi.max_column)
wb.save(OUT)
print('saved', OUT, meta, rng)
