"""Foseco India: one-input-at-a-time sensitivities on FOSECO_Model_v1.xlsx (FY28E EPS, target at 30x, FY28E net cash).
Run: python3 -I qfm_sens.py -> ../notes/qfm_sensitivities.json"""
import json, os, shutil, subprocess, openpyxl
BASE = '/home/user/Power/research/Foseco_India'
SRC = f'{BASE}/FOSECO_Model_v1.xlsx'
TMP = '/tmp/claude-0/-home-user-Power/3f292454-b7ac-5d62-87ca-be08012785a4/scratchpad/fqfm'
RECALC = '/root/.claude/skills/synced/593953b5-e569-4bc3-b4b6-3872b98e3292_8cf91ca0-2d35-4644-8101-30affa8a602c/xlsx/scripts/recalc.py'
os.makedirs(TMP, exist_ok=True)
A = 'Assumptions'
row = lambda r, cols, v: {(A, f'{c}{r}'): v for c in cols}
FUT = 'HIJK'
T = {
    'base': {},
    'fs_fast_16': row(6, 'HI', .16), 'fs_slow_08': row(6, 'HI', .08),
    'fs_m_19': row(15, FUT, .19), 'fs_m_165': row(15, FUT, .165), 'fs_m_16': row(15, FUT, .16),
    'fc_m_37': row(16, FUT, .37), 'fc_m_26': row(16, FUT, .26),
    'fc_g_05': row(8, FUT, .05), 'fc_g_15': row(8, FUT, .15),
    'mh_zero': row(9, FUT, 0),
    'pay_60': row(34, 'GHIJK', 60), 'rec_95': row(32, 'GHIJK', 95),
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
    out[name] = dict(eps27=fs['H95'].value, eps28=fs['I95'].value, tp=va['C35'].value, rev28=fs['I6'].value,
                     ebm28=fs['I18'].value, nd28=fs['I83'].value, bs=max(abs(fs.cell(62, c).value or 0) for c in range(4, 12)),
                     ok='"total_errors": 0' in r.stdout)
    print(name, {k: (round(x, 3) if isinstance(x, float) else x) for k, x in out[name].items()}, flush=True)
json.dump(out, open(f'{BASE}/notes/qfm_sensitivities.json', 'w'), indent=1)
