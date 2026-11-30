import openpyxl, subprocess, sys, json
sys.path.insert(0, '.')
from consol import R, FC
SRC = sys.argv[1]
wb0 = openpyxl.load_workbook(SRC); t0 = wb0['Assumptions']
cell = {}
for r in range(1, 20):
    v = str(t0.cell(r, 2).value or '')
    if v.startswith('Sensitivity: traffic'): cell['tr'] = f'C{r}'
    if v.startswith('Sensitivity: toll-rate'): cell['rate'] = f'C{r}'
TRS, RTS = [-0.02, -0.01, 0.0, 0.01, 0.02], [-0.01, 0.0, 0.01]
out = {'_axes': {'tr': TRS, 'rate': RTS}}
for a in TRS:
    for b in RTS:
        n = f'h_{a:+.3f}_{b:+.3f}'
        wb = openpyxl.load_workbook(SRC); t = wb['Assumptions']; t[cell['tr']] = a; t[cell['rate']] = b
        wb.save(f'sens/{n}.xlsx')
        subprocess.run(['soffice', '--headless', '--calc', '--convert-to', 'xlsx', '--outdir', 'sens/rc', f'sens/{n}.xlsx'], capture_output=True, timeout=300)
        w = openpyxl.load_workbook(f'sens/rc/{n}.xlsx', data_only=True); c = w['Consolidated']; al = w['Asset Level - Estimate']
        tot = [r for r in range(850, 1200) if al.cell(r, 2).value and str(al.cell(r, 2).value).startswith('Total')][0]
        out[f'{a:+.3f}|{b:+.3f}'] = dict(ev=al.cell(tot, 3).value, dpu28=c[f'{FC[2028]}{R["dpu"]}'].value, nav27=c[f'{FC[2027]}{R["navpu"]}'].value,
                                         irr=w['IRR']['C20'].value, irr_exit=w['IRR']['C40'].value)
        print(n, out[f'{a:+.3f}|{b:+.3f}'], flush=True)
json.dump(out, open('sens/grid2.json', 'w'), indent=1)
