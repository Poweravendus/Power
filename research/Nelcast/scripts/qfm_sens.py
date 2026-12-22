"""Nelcast: one-input-at-a-time sensitivities on NELCAST_Model_v1.xlsx (FY29E EPS, target at 36x, FY29E net debt).
Run: python3 -I qfm_sens.py -> ../notes/qfm_sensitivities.json"""
import json, os, shutil, subprocess, openpyxl
BASE = '/home/user/Power/research/Nelcast'
SRC = f'{BASE}/NELCAST_Model_v1.xlsx'
TMP = '/tmp/claude-0/-home-user-Power/3f292454-b7ac-5d62-87ca-be08012785a4/scratchpad/nelcast/sens'
RECALC = '/root/.claude/skills/synced/593953b5-e569-4bc3-b4b6-3872b98e3292_8cf91ca0-2d35-4644-8101-30affa8a602c/xlsx/scripts/recalc.py'
os.makedirs(TMP, exist_ok=True)
A = 'Assumptions'
row = lambda r, cols, v: {(A, f'{c}{r}'): v for c in cols}
ton = lambda g, h, i, j: {(A, 'G6'): g, (A, 'H6'): h, (A, 'I6'): i, (A, 'J6'): j}
T = {
    'base': {},
    'volume_mgmt': ton(100000, 115000, 130000, 140000),
    'volume_low': ton(95000, 100000, 105000, 110000),
    'exports_flat': ton(98000, 101800, 106000, 109600),
    'real_flat': row(9, 'HIJ', 0.0),
    'real_plus': row(9, 'HIJ', 0.04),
    'mat_plus1': row(19, 'GHIJ', 0.453), 'mat_minus1': row(19, 'GHIJ', 0.433),
    'fet_plus2': {(A, 'G22'): 29.0}, 'fet_minus1': {(A, 'G22'): 26.0},
    'emp_plus3': row(20, 'GHIJ', None),
    'rec_110': row(38, 'GHIJ', 110),
    'capex_plus': {(A, 'H44'): 1200, (A, 'I44'): 600},
}
T['emp_plus3'] = {(A, 'G20'): 0.12, (A, 'H20'): 0.12, (A, 'I20'): 0.11, (A, 'J20'): 0.11}
out = {}
for name, chg in T.items():
    fpath = f'{TMP}/{name}.xlsx'; shutil.copy(SRC, fpath)
    wb = openpyxl.load_workbook(fpath)
    for (s, c), val in chg.items():
        wb[s][c] = val
    wb.save(fpath)
    r = subprocess.run(['python3', RECALC, fpath, '90'], capture_output=True, text=True)
    w = openpyxl.load_workbook(fpath, data_only=True); fs, va, a = w['Financials'], w['Valuation'], w['Assumptions']
    out[name] = dict(eps27=fs['G83'].value, eps29=fs['I83'].value, tp=va['C35'].value, rev29=fs['I6'].value, ebkg29=fs['I86'].value,
                     ebm29=fs['I18'].value, nd29=fs['I75'].value, bs=max(abs(fs.cell(54, c).value or 0) for c in range(4, 11)),
                     ok='"total_errors": 0' in r.stdout)
    print(name, {k: (round(x, 2) if isinstance(x, float) else x) for k, x in out[name].items()}, flush=True)
json.dump(out, open(f'{BASE}/notes/qfm_sensitivities.json', 'w'), indent=1)
