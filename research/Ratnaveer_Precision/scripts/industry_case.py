"""Ratnaveer: 'industry-evidence' CCL case from the CCL industry note (23-Dec-2026). Output -> ../notes/industry_case.json"""
import json, os, shutil, subprocess, openpyxl
BASE = '/home/user/Power/research/Ratnaveer_Precision'
SRC = f'{BASE}/RATNAVEER_Model_v2.xlsx'
TMP = '/tmp/claude-0/-home-user-Power/3f292454-b7ac-5d62-87ca-be08012785a4/scratchpad/ratnaveer/ind'
RECALC = '/root/.claude/skills/synced/593953b5-e569-4bc3-b4b6-3872b98e3292_8cf91ca0-2d35-4644-8101-30affa8a602c/xlsx/scripts/recalc.py'
os.makedirs(TMP, exist_ok=True)
A = 'Assumptions'; EST = 'GHIJ'; ROW = dict(lines=21, ccl_util=24, ccl_price=26, m_ccl=36)
row = lambda k, v: {(A, f'{c}{ROW[k]}'): x for c, x in zip(EST, v)}
T = {'industry_case': {**row('ccl_util', [0.40, 0.55, 0.60, 0.70]), **row('ccl_price', [2000, 2750, 2000, 1900]), **row('m_ccl', [0.0, 0.15, 0.16, 0.16])},
     'industry_case_6m_delay_lines3to5': {**row('ccl_util', [0.40, 0.55, 0.60, 0.70]), **row('ccl_price', [2000, 2750, 2000, 1900]),
                                           **row('m_ccl', [0.0, 0.15, 0.16, 0.16]), **row('lines', [0.1, 1.25, 3.4, 4.75])}}
out = {}
for n, chg in T.items():
    p = f'{TMP}/{n}.xlsx'; shutil.copy(SRC, p); wb = openpyxl.load_workbook(p)
    for (s, c), v in chg.items():
        wb[s][c] = v
    wb.save(p); r = subprocess.run(['python3', RECALC, p, '90'], capture_output=True, text=True)
    w = openpyxl.load_workbook(p, data_only=True); fs, va, so = w['Financials'], w['Valuation'], w['SOTP']
    out[n] = dict(pe_tp=va['C35'].value, eps29=fs['I75'].value, ccl29=fs['I9'].value, sotp=so['C20'].value, ccl_ps=so['C25'].value, ok='"total_errors": 0' in r.stdout)
    print(n, {k: round(v, 1) if isinstance(v, float) else v for k, v in out[n].items()})
json.dump(out, open(f'{BASE}/notes/industry_case.json', 'w'), indent=1)
