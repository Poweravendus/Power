"""29-Nov-2026 restructure: prove the rewiring changed no result.
dump <model> <out.json> [sheets...]: on a COPY, runs selector 1/2/3, recalculates and stores every cell value of every sheet.
compare <before.json> <after.json>: compares every cell of every sheet present in both (sheets new in 'after' are ignored);
cells listed in --skip (sheet!cell) are ignored (e.g. the new note on Drivers)."""
import openpyxl, subprocess, json, sys, shutil, os, tempfile
R = '/root/.claude/skills/synced/593953b5-e569-4bc3-b4b6-3872b98e3292_8cf91ca0-2d35-4644-8101-30affa8a602c/xlsx/scripts/recalc.py'

def dump(src, out):
    res = {}
    tmp = tempfile.mkdtemp()
    for s in (1, 2, 3):
        F = os.path.join(tmp, f'run{s}.xlsx'); shutil.copy(src, F)
        wb = openpyxl.load_workbook(F); wb['Drivers']['C3'] = s; wb.save(F)
        o = subprocess.run(['python3', R, F, '60'], capture_output=True, text=True).stdout
        j = json.loads(o[o.index('{'):])
        wv = openpyxl.load_workbook(F, data_only=True)
        cells = {}
        for ws in wv:
            for row in ws.iter_rows():
                for c in row:
                    if c.value is not None:
                        cells[f'{ws.title}!{c.coordinate}'] = c.value if isinstance(c.value, (int, float, str, bool)) else str(c.value)
        res[s] = {'errors': j['total_errors'], 'cells': cells}
        print(s, 'errors', j['total_errors'], 'cells', len(cells))
    json.dump(res, open(out, 'w'))

def compare(a, b, skip):
    A = json.load(open(a)); B = json.load(open(b))
    sheetsA = {k.split('!')[0] for k in A['1']['cells']}
    for s in ('1', '2', '3'):
        ca, cb = A[s]['cells'], B[s]['cells']
        n = 0; diffs = []; maxd = 0.0
        for k, va in ca.items():
            if k in skip: continue
            vb = cb.get(k)
            n += 1
            if isinstance(va, (int, float)) and isinstance(vb, (int, float)) and not isinstance(va, bool):
                d = abs(va - vb); maxd = max(maxd, d)
                if d > 1e-9: diffs.append((k, va, vb))
            elif va != vb:
                diffs.append((k, va, vb))
        extra = [k for k in cb if k.split('!')[0] in sheetsA and k not in ca and k not in skip]
        print(f'scenario {s}: errors before {A[s]["errors"]} after {B[s]["errors"]}; cells compared {n}; '
              f'value differences {len(diffs)}; max numeric diff {maxd:.2e}; new cells on old sheets {len(extra)}')
        for d in diffs[:15]: print('   DIFF', d)
        for e in extra[:15]: print('   NEW', e, cb[e] if not isinstance(cb[e], str) else cb[e][:60])

if __name__ == '__main__':
    if sys.argv[1] == 'dump': dump(sys.argv[2], sys.argv[3])
    else:
        skip = set(sys.argv[4].split(',')) if len(sys.argv) > 4 else set()
        compare(sys.argv[2], sys.argv[3], skip)
