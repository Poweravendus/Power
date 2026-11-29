"""Restructure 29-Nov-2026: run the selector Drivers!C3 = 1 bear, 2 base, 3 bull, 4 floor on COPIES of the model, recalculate
with LibreOffice and dump every cell value of every sheet (data_only) plus every CHECK row.
Used before and after the restructure to prove nothing changed, and for the final checks.
Usage: python3 -I rs_scen_dump.py <model.xlsx> <workdir> <out.json>"""
import openpyxl, subprocess, json, sys, shutil, os
RECALC = '/root/.claude/skills/synced/593953b5-e569-4bc3-b4b6-3872b98e3292_8cf91ca0-2d35-4644-8101-30affa8a602c/xlsx/scripts/recalc.py'
src, wd, outj = sys.argv[1:4]
os.makedirs(wd, exist_ok=True)
SIGNED = {('Drivers', 97), ('Drivers', 98)}  # 'CHECK: live vs bull' rows are sign tests (base must be < 0), not zero tests
res = {}
for sel, nm in [(1, 'bear'), (2, 'base'), (3, 'bull'), (4, 'floor')]:
    fn = os.path.join(wd, f'sc_{nm}.xlsx'); shutil.copy(src, fn)
    wb = openpyxl.load_workbook(fn); wb['Drivers']['C3'].value = sel; wb.save(fn)
    o = subprocess.run(['python3', RECALC, fn, '90'], capture_output=True, text=True).stdout
    rc = json.loads(o[o.index('{'):])
    wb = openpyxl.load_workbook(fn, data_only=True)
    cells, checks = {}, []
    for ws in wb:
        for row in ws.iter_rows():
            for c in row:
                if c.value is not None: cells[f'{ws.title}!{c.coordinate}'] = c.value
        for r in range(1, ws.max_row + 1):
            a = ws[f'A{r}'].value
            if a and str(a).upper().startswith('CHECK') and (ws.title, r) not in SIGNED:
                for c in range(2, ws.max_column + 1):
                    v = ws.cell(r, c).value
                    if isinstance(v, (int, float)) and not isinstance(v, bool):
                        checks.append((ws.title, r, ws.cell(r, c).column_letter, str(a)[:70], v))
    mx = max(abs(x[4]) for x in checks)
    res[nm] = dict(errors=rc.get('total_errors'), n_formulas=rc.get('total_formulas'), n_checks=len(checks), max_abs_check=mx,
                   bad=[x for x in checks if abs(x[4]) > 0.05], cells=cells)
    print(nm, 'errors', rc.get('total_errors'), 'formulas', rc.get('total_formulas'), 'checks', len(checks), 'max|check|', round(mx, 6),
          'bad', len(res[nm]['bad']))
json.dump(res, open(outj, 'w'), default=str)
