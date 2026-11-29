"""Bonfiglioli: one-input-at-a-time sensitivities on BONFIG_Model_v3.xlsx (FY28E EPS, target at 47x, FY28E net cash).
Run: python3 -I qfm_sens.py -> ../notes/qfm_sensitivities.json"""
import json, os, shutil, subprocess, openpyxl
BASE = '/home/user/Power/research/Bonfiglioli_Transmissions'
SRC = f'{BASE}/BONFIG_Model_v3.xlsx'
TMP = '/tmp/claude-0/-home-user-Power/3f292454-b7ac-5d62-87ca-be08012785a4/scratchpad/bqfm'
RECALC = '/root/.claude/skills/synced/593953b5-e569-4bc3-b4b6-3872b98e3292_8cf91ca0-2d35-4644-8101-30affa8a602c/xlsx/scripts/recalc.py'
os.makedirs(TMP, exist_ok=True)
A = 'Assumptions'
row = lambda r, cols, v: {(A, f'{c}{r}'): v for c in cols}
FUT = 'HIJK'
T = {
    'base': {},
    'guidance_15': {**row(6, 'HI', .15), **row(8, 'HI', .15), **row(10, 'HI', .15)},
    'slow_growth': {**row(6, 'HI', .08), **row(8, 'HI', .09), **row(10, 'HI', .03)},
    'wind_ge_loss': {(A, 'H10'): -.05, (A, 'I10'): .05},
    'wind_recover': row(10, 'HI', .12),
    'ohm_25_15': {(A, 'H8'): .25, (A, 'I8'): .15},
    'mat_613': row(19, FUT, .613), 'mat_633': row(19, FUT, .633),
    'roy_60': row(22, FUT, .06), 'fee_34': row(23, FUT, .034),
    'hd_zero': row(13, 'IJK', 0), 'hd_double': {(A, 'I13'): 200, (A, 'J13'): 800, (A, 'K13'): 1600},
    'ox_78': row(24, FUT, .078),
    'rec_110': row(36, 'GHIJK', 110),
    'capex_plus50': {(A, 'H42'): 2250, (A, 'I42'): 1800},
}
out = {}
for name, chg in T.items():
    fpath = f'{TMP}/{name}.xlsx'; shutil.copy(SRC, fpath)
    wb = openpyxl.load_workbook(fpath)
    for (s, c), val in chg.items():
        wb[s][c] = val
    wb.save(fpath)
    r = subprocess.run(['python3', RECALC, fpath, '90'], capture_output=True, text=True)
    w = openpyxl.load_workbook(fpath, data_only=True); fs, va = w['Financials'], w['Valuation']
    out[name] = dict(eps27=fs['H90'].value, eps28=fs['I90'].value, tp=va['C35'].value, rev28=fs['I6'].value,
                     ebm28=fs['I17'].value, nd28=fs['I77'].value, bs=max(abs(fs.cell(54, c).value or 0) for c in range(4, 12)),
                     ok='"total_errors": 0' in r.stdout)
    print(name, {k: (round(x, 3) if isinstance(x, float) else x) for k, x in out[name].items()}, flush=True)
json.dump(out, open(f'{BASE}/notes/qfm_sensitivities.json', 'w'), indent=1)
