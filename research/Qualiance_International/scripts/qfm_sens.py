"""Sensitivities behind the questions-for-management list: change one assumption at a time in a
copy of QUALIANCE_Model_v3.xlsx, recalculate, read FY27E/FY29E EPS, target and FY29E net debt.
Run: python3 -I qfm_sens.py  -> notes/qfm_sensitivities.json"""
import json, os, shutil, subprocess, openpyxl
BASE = '/home/user/Power/research/Qualiance_International'
SRC = f'{BASE}/QUALIANCE_Model_v3.xlsx'
TMP = '/tmp/claude-0/-home-user-Power/3f292454-b7ac-5d62-87ca-be08012785a4/scratchpad/qfm'
RECALC = '/root/.claude/skills/synced/593953b5-e569-4bc3-b4b6-3872b98e3292_8cf91ca0-2d35-4644-8101-30affa8a602c/xlsx/scripts/recalc.py'
os.makedirs(TMP, exist_ok=True)
A = 'Assumptions'
TESTS = {
    'base': {},
    'newpx_1300': {(A, 'I18'): 1300}, 'newpx_1960': {(A, 'I18'): 1960}, 'newpx_800': {(A, 'I18'): 800},
    'fill_mgmt_35_60_90': {(A, 'I16'): .35, (A, 'J16'): .60, (A, 'K16'): .90},
    'fill_slow_20_35_55': {(A, 'I16'): .20, (A, 'J16'): .35, (A, 'K16'): .55},
    'start_oct27': {(A, 'I15'): 6, (A, 'I16'): .20},
    'oldpx_1700': {(A, 'H9'): 1700}, 'oldpx_1936': {(A, 'H9'): 1936},
    'util_80': {(A, c): .80 for c in 'HIJK'}, 'util_90': {(A, c): .90 for c in 'HIJK'},
    'mat_old_49': {(A, c): .49 for c in 'HIJK'}, 'mat_old_44': {(A, c): .44 for c in 'HIJK'},
    'mat_new_54': {(A, c.replace('x', '')): .54 for c in ['H31x', 'I31x', 'J31x', 'K31x']},
    'mat_new_46': {(A, c): .46 for c in ['H31', 'I31', 'J31', 'K31']},
    'lab_new_27': {(A, c): .27 for c in ['H34', 'I34', 'J34', 'K34']},
    'lab_new_21': {(A, c): .21 for c in ['H34', 'I34', 'J34', 'K34']},
    'lab_old_460': {(A, 'H32'): 460},
    'newfixed_70': {(A, c): 70 for c in ['I38', 'J38', 'K38']},
    'fx_0': {(A, c): 0 for c in ['H41', 'I41', 'J41', 'K41']}, 'fx_25': {(A, c): .025 for c in ['H41', 'I41', 'J41', 'K41']},
    'inv_flat_110': {(A, c): 110 for c in ['I51', 'J51', 'K51']},
    'rec_flat_70': {(A, c): 70 for c in ['H52', 'I52', 'J52', 'K52']},
    'capex_plus60': {(A, 'I58'): 131},
}
for k in list(TESTS):  # fix the mat_new_54 helper keys
    TESTS[k] = {(s, c if not c.endswith('x') else c[:-1]): v for (s, c), v in TESTS[k].items()}
TESTS['mat_new_54'] = {(A, c): .54 for c in ['H31', 'I31', 'J31', 'K31']}
TESTS['mat_old_49'] = {(A, f'{c}30'): .49 for c in 'HIJK'}
TESTS['mat_old_44'] = {(A, f'{c}30'): .44 for c in 'HIJK'}
TESTS['util_80'] = {(A, f'{c}7'): .80 for c in 'HIJK'}
TESTS['util_90'] = {(A, f'{c}7'): .90 for c in 'HIJK'}
out = {}
for name, chg in TESTS.items():
    f = f'{TMP}/{name}.xlsx'; shutil.copy(SRC, f)
    wb = openpyxl.load_workbook(f)
    for (s, c), v in chg.items():
        wb[s][c] = v
    wb.save(f)
    r = subprocess.run(['python3', RECALC, f, '90'], capture_output=True, text=True)
    v = openpyxl.load_workbook(f, data_only=True)
    fs, va = v['Financials'], v['Valuation']
    out[name] = dict(eps27=fs['H125'].value, eps29=fs['J125'].value, tp=va['C35'].value,
                     rev29=fs['J6'].value, ebm29=fs['J15'].value, nd29=fs['J108'].value, bs=fs['J56'].value,
                     err='errors' in r.stdout and '"total_errors": 0' not in r.stdout)
    print(name, {k: (round(x, 2) if isinstance(x, float) else x) for k, x in out[name].items()}, flush=True)
json.dump(out, open(f'{BASE}/notes/qfm_sensitivities.json', 'w'), indent=1)
