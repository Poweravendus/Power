import openpyxl, subprocess, sys, json, os
sys.path.insert(0, '.')
from consol import R, FC
out = {}
for dt_ in (-0.02, -0.01, 0.0, 0.01, 0.02):
    for dw in (-0.01, 0.0, 0.01):
        n = f'g_{dt_:+.2f}_{dw:+.2f}'
        wb = openpyxl.load_workbook('out_sep.xlsx'); t = wb['Traffic']
        t['C6'] = dt_; t['C7'] = dw
        wb.save(f'sens/{n}.xlsx')
        subprocess.run(['soffice', '--headless', '--calc', '--convert-to', 'xlsx', '--outdir', 'sens/rc', f'sens/{n}.xlsx'], capture_output=True, timeout=300)
        w = openpyxl.load_workbook(f'sens/rc/{n}.xlsx', data_only=True); c = w['Consolidated']; a = w['Asset Level - Estimate']
        tot = [r for r in range(880, 925) if a.cell(r, 2).value and str(a.cell(r, 2).value).startswith('Total')][0]
        out[f'{dt_:+.2f}|{dw:+.2f}'] = dict(ev=a.cell(tot, 3).value, dpu28=c[f'{FC[2028]}{R["dpu"]}'].value, dpu30=c[f'{FC[2030]}{R["dpu"]}'].value,
                                            nav27=c[f'{FC[2027]}{R["navpu"]}'].value, irr=w['IRR']['C20'].value, irr_exit=w['IRR']['C40'].value)
        print(n, out[f'{dt_:+.2f}|{dw:+.2f}'], flush=True)
json.dump(out, open('sens/grid.json', 'w'), indent=1)
