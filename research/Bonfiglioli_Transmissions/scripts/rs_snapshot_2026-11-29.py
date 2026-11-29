"""Restructure 29-Nov-2026: run every scenario on a COPY of the model and dump every cell value of every sheet,
so the model before and after the restructure can be compared cell by cell.
Usage:
  python3 rs_snapshot_2026-11-29.py <model.xlsx> <out.json> orig   # floor = base rows overridden (old brun.py way)
  python3 rs_snapshot_2026-11-29.py <model.xlsx> <out.json> new    # floor = selector 4 (Drivers_Floor tab)
  python3 rs_snapshot_2026-11-29.py <a.json> <b.json> compare      # compare two dumps on the sheets of <a>
"""
import openpyxl, subprocess, json, sys, shutil, os, tempfile
RECALC = '/root/.claude/skills/synced/593953b5-e569-4bc3-b4b6-3872b98e3292_8cf91ca0-2d35-4644-8101-30affa8a602c/xlsx/scripts/recalc.py'


def recalc(fn):
    o = subprocess.run(['python3', RECALC, fn, '90'], capture_output=True, text=True).stdout
    return json.loads(o[o.index('{'):])


def dump(fn):
    wb = openpyxl.load_workbook(fn, data_only=True)
    out = {}
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if c.value is not None:
                    out[f'{ws.title}!{c.coordinate}'] = c.value if isinstance(c.value, (int, float, str, bool)) else str(c.value)
    return out


def floor_override(fn):
    """The floor exactly as the old brun.py built it: base rows overridden with committed-only values."""
    wb = openpyxl.load_workbook(fn); d = wb['Drivers']
    DL = {str(d[f'A{r}'].value).strip(): r for r in range(1, d.max_row + 1) if d[f'A{r}'].value}
    def base_row(prefix):
        return DL[[k for k in DL if k.strip().startswith(prefix) and k.strip().endswith('- Base')][0]]
    for k in ['I&A (existing products) growth', 'Off-Highway Mobility growth', 'Wind growth']:
        r = base_row(k); d[f'C{r}'] = 0.0
        for c in 'DEFG': d[f'{c}{r}'] = 0.07
    r = base_row('New heavy-duty plant revenue')
    for c in 'CDEFG': d[f'{c}{r}'] = 0
    r = base_row('Materials cost % of core revenue')
    d['C' + str(r)] = 0.614
    for c in 'DEFG': d[f'{c}{r}'] = 0.631
    d['C3'] = 2
    wb.save(fn)


if __name__ == '__main__':
    a, b, mode = sys.argv[1], sys.argv[2], sys.argv[3]
    if mode == 'compare':
        A, B = json.load(open(a)), json.load(open(b))
        for sc in A:
            if sc not in B:
                print('missing scenario', sc); continue
            n = nd = 0; worst = []
            for k, va in A[sc]['cells'].items():
                if k.split('!')[0] not in A[sc]['sheets']:
                    continue
                vb = B[sc]['cells'].get(k)
                if isinstance(va, (int, float)) and not isinstance(va, bool):
                    n += 1
                    if not isinstance(vb, (int, float)) or abs(va - vb) > 1e-9 * max(1, abs(va)):
                        nd += 1; worst.append((k, va, vb))
            print(f'scenario {sc}: errors {A[sc]["errors"]} -> {B[sc]["errors"]}; numeric cells compared {n}; differences {nd}')
            for w in worst[:15]: print('   ', w)
        sys.exit()
    wd = tempfile.mkdtemp(prefix='rs_snap_')
    res = {}
    runs = [('1', 1), ('2', 2), ('3', 3), ('floor', 4)]
    for name, sel in runs:
        fn = os.path.join(wd, f'sc_{name}.xlsx'); shutil.copy(a, fn)
        if name == 'floor' and mode == 'orig':
            floor_override(fn)
        else:
            wb = openpyxl.load_workbook(fn); wb['Drivers']['C3'] = sel; wb.save(fn)
        j = recalc(fn)
        wb = openpyxl.load_workbook(fn, read_only=True)
        res[name] = dict(errors=j['total_errors'], cells=dump(fn), sheets=wb.sheetnames)
        print(name, 'errors', j['total_errors'], 'cells', len(res[name]['cells']))
    json.dump(res, open(b, 'w'))
    shutil.rmtree(wd)
