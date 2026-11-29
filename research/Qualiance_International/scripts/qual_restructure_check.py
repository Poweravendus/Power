"""29-Nov-2026 restructure: final checks. Runs selector 1/2/3 on COPIES, recalculates, reports formula errors, every
CHECK row (P&L 30/73/98, Segments 10/18/44, Half-yearly 21/22), Valuations C54 (live target - pasted target),
the tab snapshot vs live P&L for the live scenario, and the FY29E matrix values. Then sets the real file to base (2).
Usage: qual_restructure_check.py <model.xlsx> <workdir>"""
import openpyxl, subprocess, json, sys, os, shutil
R = '/root/.claude/skills/synced/593953b5-e569-4bc3-b4b6-3872b98e3292_8cf91ca0-2d35-4644-8101-30affa8a602c/xlsx/scripts/recalc.py'
HERE = os.path.dirname(os.path.abspath(__file__))
RM = json.load(open(os.path.join(HERE, 'qual_restructure_rowmap.json'))); SNAP = RM['snaprow']
src, wd = sys.argv[1], sys.argv[2]; os.makedirs(wd, exist_ok=True)
TAB = {1: 'Drivers_Bear', 2: 'Drivers_Base', 3: 'Drivers_Bull'}
for s in (1, 2, 3):
    F = os.path.join(wd, f'chk{s}.xlsx'); shutil.copy(src, F)
    wb = openpyxl.load_workbook(F); wb['Drivers']['C3'] = s; wb.save(F)
    o = subprocess.run(['python3', R, F, '60'], capture_output=True, text=True).stdout; j = json.loads(o[o.index('{'):])
    w = openpyxl.load_workbook(F, data_only=True); p, sg, hy, v, m, t = w['P&L'], w['Segments'], w['Half-yearly'], w['Valuations'], w['Valuation_Matrix'], w[TAB[s]]
    checks = {'PAT rebuild (P&L 30)': max(abs(p[f'{c}30'].value) for c in 'BCDEFGHI'),
              'Balance sheet (P&L 73)': max(abs(p[f'{c}73'].value) for c in 'BCDEFGHI'),
              'Cash vs BS (P&L 98)': max(abs(p[f'{c}98'].value) for c in 'BCDEFGHI'),
              'Segments 10/18': max(abs(sg[f'{c}{r}'].value) for c in 'BCDEFGH' for r in (10, 18)),
              'Segments 44': max(abs(sg[f'{c}44'].value) for c in 'BCD'),
              'Half-yearly 21/22': max([abs(hy[f'{c}21'].value) for c in 'BCDEF'] + [abs(hy['E22'].value)]),
              'Valuations C54 (live - pasted target)': abs(v['C54'].value)}
    snapdiff = max(abs(t[f'{tc}{SNAP["rev"]}'].value - p[f'{pc}3'].value) + abs(t[f'{tc}{SNAP["eps"]}'].value - p[f'{pc}33'].value)
                   + abs(t[f'{tc}{SNAP["nd"]}'].value - p[f'{pc}115'].value) for tc, pc in zip('GHIJ', 'FGHI'))
    checks['Tab snapshot vs live P&L'] = snapdiff
    print(f"selector {s} ({w['Drivers']['D3'].value}): formula errors {j['total_errors']}; " + '; '.join(f'{k} {x:.1e}' for k, x in checks.items()))
    print(f"   {m['A1'].value[:40]} | FY29E EPS {m['I9'].value:.2f}; P/E targets {[m[f'I{r}'].value for r in (11,12,13)]}; "
          f"EV/EBITDA targets {[round(m[f'I{r}'].value,1) for r in (18,19,20)]}; P/BV targets {[round(m[f'I{r}'].value,1) for r in (28,29,30)]}; "
          f"Valuations target {v['C26'].value:.2f} ({v['C27'].value:+.1%}, {v['C28'].value}); EV/EBITDA value {v['C36'].value:.1f}")
wb = openpyxl.load_workbook(src); wb['Drivers']['C3'] = 2; wb.save(src)
o = subprocess.run(['python3', R, src, '60'], capture_output=True, text=True).stdout
print('final file: selector 2,', json.loads(o[o.index('{'):])['total_errors'], 'formula errors')
w = openpyxl.load_workbook(src, data_only=True); m = w['Valuation_Matrix']
for r in range(34, 49):
    vals = [m[f'{c}{r}'].value for c in 'BCDEFGHIJ']
    if any(x is not None for x in vals): print(r, [round(x, 3) if isinstance(x, float) else x for x in vals])
for r in (56, 57, 58, 59, 63, 64, 65): print(r, [round(m[f'{c}{r}'].value, 2) if isinstance(m[f'{c}{r}'].value, float) else m[f'{c}{r}'].value for c in 'BDEFGHI'])
