"""Ratnaveer: one-input-at-a-time sensitivities on RATNAVEER_Model_v3.xlsx (FY29E EPS, target at 27x, FY29E net debt).
Run: python3 -I qfm_sens.py -> ../notes/qfm_sensitivities.json"""
import json, os, shutil, subprocess, openpyxl
BASE = '/home/user/Power/research/Ratnaveer_Precision'
SRC = f'{BASE}/RATNAVEER_Model_v3.xlsx'
TMP = '/tmp/claude-0/-home-user-Power/3f292454-b7ac-5d62-87ca-be08012785a4/scratchpad/ratnaveer/sens3'
RECALC = '/root/.claude/skills/synced/593953b5-e569-4bc3-b4b6-3872b98e3292_8cf91ca0-2d35-4644-8101-30affa8a602c/xlsx/scripts/recalc.py'
os.makedirs(TMP, exist_ok=True)
A = 'Assumptions'
# Assumptions rows (from build_model_v1.py output)
ROW = dict(t_fin=6, t_wash=7, t_tube=8, t_fast=9, real=13, real_g=14, lines=21, ccl_util=24, ccl_price=26, m_ss=34, m_ccl=36,
           rd_pct=42, tax=48, rec_d=52, capex_ccl=60, subsidy=61)
EST = 'GHIJ'
base_wb = openpyxl.load_workbook(SRC)
bv = lambda k, c: base_wb[A][f'{c}{ROW[k]}'].value
row = lambda k, cols, vals: {(A, f'{c}{ROW[k]}'): v for c, v in zip(cols, vals)}
same = lambda k, cols, v: row(k, cols, [v] * len(cols))
scale_t = lambda cols, m: {(A, f'{c}{ROW[k]}'): bv(k, c) * m for k in ('t_fin', 't_wash', 't_tube', 't_fast') for c in cols}

T = {
    'base': {},
    'ss_vol_minus5': scale_t('HIJ', 0.95),
    'ss_vol_plus5': scale_t('HIJ', 1.05),
    'ss_real_flat': same('real_g', 'HIJ', 0.0),
    'ss_margin_minus1': row('m_ss', EST, [bv('m_ss', c) - 0.01 for c in EST]),
    'ss_margin_plus1': row('m_ss', EST, [bv('m_ss', c) + 0.01 for c in EST]),
    'ss_margin_mgmt': row('m_ss', EST, [0.1225, 0.1293, 0.1342, 0.1342]),
    'ccl_price_low_947': same('ccl_price', EST, 947),
    'ccl_price_1200': same('ccl_price', EST, 1200),
    'ccl_price_mgmt_2531': same('ccl_price', EST, 2531),
    'ccl_util_low': row('ccl_util', EST, [0.30, 0.40, 0.50, 0.60]),
    'ccl_margin_10': row('m_ccl', EST, [0.0, 0.08, 0.10, 0.10]),
    'ccl_margin_mgmt': same('m_ccl', EST, 0.2589),
    'ccl_delay_1yr': row('lines', EST, [0.0, 0.1, 1.42, 3.92]),
    'ccl_fails': same('lines', EST, 0.0),
    'ccl_mgmt_case': {**row('lines', EST, [0.17, 2.0, 5.0, 5.0]), **row('ccl_util', EST, [0.726, 0.815, 1.0, 1.0]),
                      **same('ccl_price', EST, 2531), **same('m_ccl', EST, 0.2589)},
    'rec_days_75': same('rec_d', EST, 75),
    'tax_25': same('tax', EST, 0.2517),
    'capex_ccl_plus25': row('capex_ccl', EST, [bv('capex_ccl', c) * 1.25 for c in EST]),
    'no_subsidy': same('subsidy', EST, 0),
}
T['mgmt_all'] = {**T['ccl_mgmt_case'], **T['ss_margin_mgmt'], **scale_t('HIJ', 1.12), **same('real_g', 'HIJ', 0.04)}
out = {}
for name, chg in T.items():
    fpath = f'{TMP}/{name}.xlsx'; shutil.copy(SRC, fpath)
    wb = openpyxl.load_workbook(fpath)
    for (s, c), val in chg.items():
        wb[s][c] = val
    wb.save(fpath)
    r = subprocess.run(['python3', RECALC, fpath, '90'], capture_output=True, text=True)
    w = openpyxl.load_workbook(fpath, data_only=True); fs, va = w['Financials'], w['Valuation']
    out[name] = dict(eps29=fs['I75'].value, adj_eps29=fs['I89'].value, tp=va['C35'].value, up=va['C37'].value, rev29=fs['I6'].value,
                     ccl_rev29=fs['I9'].value, ebitda29=fs['I14'].value, ebm29=fs['I15'].value, nd29=fs['I67'].value,
                     revolver29=fs['I93'].value, bs=max(abs(fs.cell(46, c).value or 0) for c in range(4, 11)),
                     ok='"total_errors": 0' in r.stdout)
    print(name, {k: (round(x, 2) if isinstance(x, float) else x) for k, x in out[name].items()}, flush=True)
b = out['base']
out['pe_plus1x'] = dict(tp=b['tp'] + b['eps29'], note='28x instead of 27x')
out['pe_minus1x'] = dict(tp=b['tp'] - b['eps29'], note='26x instead of 27x')
out['own_median_19_3x'] = dict(tp=19.3 * b['eps29'])
out['rd_expensed_27x'] = dict(tp=27 * b['adj_eps29'], eps29=b['adj_eps29'])
json.dump(out, open(f'{BASE}/notes/qfm_sensitivities.json', 'w'), indent=1)
