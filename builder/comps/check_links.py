"""For every formula in the comps files that reads a company model, recompute it from the model now and compare."""
import sys, re, openpyxl, json
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/patch'); sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/link')
from xlsxpatch import Book; import linktools as L
MD = '/tmp/claude-0/s/825975579187/scratchpad/models/'
ALIAS = {'CESC_1.xlsm': 'CESC.xlsm', 'NTPC_1.xlsx': 'NTPC.xlsx', 'ACME solar_1.xlsx': None, 'ACME solar.xlsx': None, 'Premier Energies.xlsx': None, 'Coal India.xlsx': None}
cache = {}
def model(fname):
    f = ALIAS.get(fname, fname)
    if f is None: return None
    if f not in cache:
        try: cache[f] = openpyxl.load_workbook(MD + f, data_only=True)
        except FileNotFoundError: cache[f] = None
        except ValueError:   # broken defined names (e.g. #N/A print titles): read a copy without them
            import zipfile, os
            tmp = '/tmp/claude-0/s/825975579187/scratchpad/models_clean/'; os.makedirs(tmp, exist_ok=True)
            zi = zipfile.ZipFile(MD + f)
            with zipfile.ZipFile(tmp + f, 'w', zipfile.ZIP_DEFLATED) as zo:
                for it in zi.infolist():
                    d = zi.read(it.filename)
                    if it.filename == 'xl/workbook.xml': d = re.sub(rb'<definedNames>.*?</definedNames>', b'', d, flags=re.S)
                    zo.writestr(it, d)
            cache[f] = openpyxl.load_workbook(tmp + f, data_only=True)
    return cache[f]
REF = re.compile(r"'?\[(\d+)\]([^'!]+)'?!\$?([A-Z]{1,3})\$?(\d+)")
def evaluate(formula, links):
    expr = formula.lstrip('=').strip()
    m = re.match(r'(?i)^IFERROR\((.*),\s*""\)$', expr)
    if m: expr = m.group(1)
    files = set()
    def rep(mm):
        fn = links.get(int(mm.group(1)))
        wb = model(fn) if fn else None
        files.add(fn)
        if wb is None or mm.group(2) not in wb.sheetnames: raise KeyError(fn)
        v = wb[mm.group(2)][f'{mm.group(3)}{mm.group(4)}'].value
        if not isinstance(v, (int, float)): raise ValueError(v)
        return repr(float(v))
    RNG = re.compile(r"'?\[(\d+)\]([^'!]+)'?!\$?([A-Z]{1,3})\$?(\d+):\$?([A-Z]{1,3})\$?(\d+)")
    def rrep(mm):
        fn = links.get(int(mm.group(1))); wb = model(fn) if fn else None; files.add(fn)
        if wb is None or mm.group(2) not in wb.sheetnames: raise KeyError(fn)
        vals = [c.value for row in wb[mm.group(2)][f'{mm.group(3)}{mm.group(4)}:{mm.group(5)}{mm.group(6)}'] for c in row]
        return '[' + ','.join(repr(float(v)) for v in vals if isinstance(v, (int, float))) + ']'
    expr = RNG.sub(rrep, expr)
    expr = re.sub(r'(?i)\bSUM\(', '_sum(', expr); expr = re.sub(r'(?i)\bAVERAGE\(', '_avg(', expr)
    out = REF.sub(rep, expr)
    out = out.replace('_sum(', 'SUMX(').replace('_avg(', 'AVGX(')
    chk = re.sub(r'SUMX|AVGX', '', out)
    if re.search(r'[A-Za-z]', chk.replace('e', '')): raise ValueError('non-arith')
    def SUMX(*a): return sum(sum(x) if isinstance(x, list) else x for x in a)
    def AVGX(*a):
        v = [y for x in a for y in (x if isinstance(x, list) else [x])]; return sum(v) / len(v)
    return eval(out.replace('^', '**'), {'__builtins__': {}, 'SUMX': SUMX, 'AVGX': AVGX}), files
    out = REF.sub(rep, expr)
    if re.search(r'[A-Za-z]', out.replace('e', '')): raise ValueError('non-arith')
    return eval(out.replace('^', '**'), {'__builtins__': {}}), files
def run(path, sheets, label_col, header_rows):
    links = {k: v[2].split('\\')[-1].split('/')[-1].replace('%20', ' ') for k, v in L.ext_links(Book(path)).items()}
    F = openpyxl.load_workbook(path); V = openpyxl.load_workbook(path, data_only=True)
    res = []
    for sh in sheets:
        for row in F[sh].iter_rows():
            for c in row:
                f = c.value
                if not (isinstance(f, str) and f.startswith('=') and REF.search(f)): continue
                cached = V[sh][c.coordinate].value
                try: now, files = evaluate(f, links)
                except (KeyError, ValueError, SyntaxError, ZeroDivisionError, TypeError):
                    fn = links.get(int(REF.search(f).group(1)))
                    res.append(dict(sheet=sh, cell=c.coordinate, file=fn, status='not checked' if model(fn) is None else 'unreadable', cached=cached)); continue
                lab = F[sh].cell(c.row, label_col).value
                yr = next((F[sh].cell(hr, c.column).value for hr in header_rows if F[sh].cell(hr, c.column).value), None)
                ok = isinstance(cached, (int, float)) and abs(now - cached) <= max(1e-6, 0.005 * abs(now))
                res.append(dict(sheet=sh, cell=c.coordinate, file=list(files)[0], label=str(lab)[:40], year=str(yr), cached=cached, now=now, status='ok' if ok else 'DIFF'))
    return res
if __name__ == '__main__':
    out = {'master': run('master.xlsx', ['Orderbook Orderinflow', 'Comparison_1'], 2, [2, 16, 30, 42, 55, 71, 85]),
           'sector': run('sector.xlsx', ['Model Estimates'], 2, [6])}
    json.dump(out, open('link_check.json', 'w'), default=str, indent=0)
    for k, rs in out.items():
        from collections import Counter
        print(k, Counter((r['file'], r['status']) for r in rs))
