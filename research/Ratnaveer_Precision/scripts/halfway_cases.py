"""Ratnaveer: 'meet management halfway' cases (22-Dec-2026). Output -> ../notes/halfway_cases.json"""
import json, os, shutil, subprocess, openpyxl
BASE = '/home/user/Power/research/Ratnaveer_Precision'
SRC = f'{BASE}/RATNAVEER_Model_v1.xlsx'
TMP = '/tmp/claude-0/-home-user-Power/3f292454-b7ac-5d62-87ca-be08012785a4/scratchpad/ratnaveer/half'
RECALC = '/root/.claude/skills/synced/593953b5-e569-4bc3-b4b6-3872b98e3292_8cf91ca0-2d35-4644-8101-30affa8a602c/xlsx/scripts/recalc.py'
os.makedirs(TMP, exist_ok=True)
A = 'Assumptions'; ROW = dict(lines=21, ccl_util=24, ccl_price=26, m_ss=34, m_ccl=36); EST = 'GHIJ'
row = lambda k, vals: {(A, f'{c}{ROW[k]}'): v for c, v in zip(EST, vals)}
T = {'on_schedule': row('lines', [0.17, 2.0, 5.0, 5.0]),
     'price_2000': row('ccl_price', [2000, 2000, 2000, 1900]),
     'util_80': row('ccl_util', [0.5, 0.65, 0.80, 0.85]),
     'margin_20': row('m_ccl', [0.0, 0.15, 0.20, 0.20]),
     'halfway_all': {**row('lines', [0.17, 2.0, 5.0, 5.0]), **row('ccl_util', [0.5, 0.65, 0.80, 0.85]),
                     **row('ccl_price', [2000, 2000, 2000, 1900]), **row('m_ccl', [0.0, 0.15, 0.20, 0.20])}}
out = {}
for n, chg in T.items():
    p = f'{TMP}/{n}.xlsx'; shutil.copy(SRC, p); wb = openpyxl.load_workbook(p)
    for (s, c), v in chg.items():
        wb[s][c] = v
    wb.save(p); r = subprocess.run(['python3', RECALC, p, '90'], capture_output=True, text=True)
    w = openpyxl.load_workbook(p, data_only=True); fs, va = w['Financials'], w['Valuation']
    out[n] = dict(tp=va['C35'].value, eps29=fs['I75'].value, rev29=fs['I6'].value, ccl29=fs['I9'].value, ebitda29=fs['I14'].value, ok='"total_errors": 0' in r.stdout)
    print(n, {k: round(v, 1) if isinstance(v, float) else v for k, v in out[n].items()}, flush=True)
json.dump(out, open(f'{BASE}/notes/halfway_cases.json', 'w'), indent=1)
