"""Positional re-parse of Sep-26 valuation report DCF appendices (pp.136-162): each value is assigned to the column it
sits under (x-position from tesseract TSV); narrow single-character tokens are dashes (= 0). Rows verified by table identities."""
import csv, json, re, sys
sys.argv = ['x', 'ocr300', 'vr_jun26.json', '/dev/null', '136', '136']
exec(open('parse_vr_ocr.py').read().split('res, problems')[0])          # schema(), check(), num()
old = json.load(open('vr_sep26.json'))
LAB = re.compile(r'^(\d{4}|FY\d{2}|\d{1,2}-[A-Za-z]{3}-\d{2})$')
DASH = set('-—–:;=~_.\'"|')
fixed, report = {}, []
code_by_page = {v['page']: k for k, v in old.items() if isinstance(v, dict) and 'page' in v}
for p in range(136, 163):
    code = code_by_page.get(p)
    if not code or code in ('BETPL', 'SEPL'):
        continue
    kind, names = schema(code)
    rows = list(csv.DictReader(open(f'tsv/p{p}.tsv'), delimiter='\t', quoting=csv.QUOTE_NONE))
    lines = {}
    for r in rows:
        t = (r['text'] or '').strip()
        if t:
            lines.setdefault((r['block_num'], r['par_num'], r['line_num']), []).append((int(r['left']), int(r['width']), t))
    data = []
    for k, toks in lines.items():
        toks.sort()
        if LAB.match(toks[0][2]):
            data.append((toks[0][2], [(l + w / 2, w, t) for l, w, t in toks[1:]]))
    cents = sorted(c for _, tk in data for c, w, t in tk)
    cl = [[cents[0]]]
    for c in cents[1:]:
        (cl[-1].append(c) if c - cl[-1][-1] < 45 else cl.append([c]))
    nrow = len(data)
    centers = [sum(x) / len(x) for x in cl if len(x) >= (1 if nrow <= 3 else max(3, nrow // 3))]
    if len(centers) != len(names):
        report.append((code, p, f'{len(centers)} column clusters vs {len(names)} expected'))
        continue
    newrows = []
    import itertools
    FREEC = {'annual': ['mmr', 'premium', 'capex', 'chg_wc', 'tax'], 'HAM': ['chg_fin_asset', 'mm_exp', 'chg_wc', 'tax', 'outflow', 'fcff', 'pv']}[kind]
    for lab, tk in data:
        cand = {n: [0.0] for n in names}
        dist = {}
        for c, w, t in tk:
            j = min(range(len(centers)), key=lambda i: abs(centers[i] - c))
            if abs(centers[j] - c) > 90 or (names[j] in dist and dist[names[j]] <= abs(centers[j] - c)):
                continue
            tt = re.sub(r'(?<=\d)[ilI](?=\d)', '1', t.lstrip('=~').rstrip('='))
            if not re.search(r'\d', tt):
                continue                                  # dash / punctuation -> column stays 0
            m = re.search(r'\(?-?[\d,]+(?:\.\d+)?\)?%?', tt)
            v = num(m.group(0))
            if tt.startswith('-') and v > 0:
                v = -v
            if names[j] in ('caf', 'df', 'margin'):
                v = abs(v)
            opts = [v]
            if re.fullmatch(r'-?\d', tt) and names[j] in FREEC:
                opts = [0.0, v] if (tt in ('2', '-2') and w <= 14) else [v, 0.0]
            if names[j] in FREEC and v != 0 and names[j] != 'pv':
                opts += [-v]
            cand[names[j]] = opts
            if re.search(r'\d', tt):
                dist[names[j]] = abs(centers[j] - c)
        ok, best = False, None
        for combo in itertools.product(*[cand[n] for n in names]):
            vals = dict(zip(names, combo))
            if kind == 'annual':
                vals.setdefault('premium', 0.0)
            if best is None:
                best = vals
            if check(kind, vals):
                ok, best = True, vals
                break
        vals = best
        newrows.append((lab, vals, ok))
        if not ok:
            print('   FAIL', code, lab, ' | '.join(f'{t}@{int(c)}' for c, w, t in tk))
    fixed[code] = newrows
    bad = [l for l, v, ok in newrows if not ok]
    report.append((code, p, 'all rows tie' if not bad else f'rows failing: {bad}'))
for x in report:
    print(x)
json.dump({k: [(l, v, ok) for l, v, ok in rows] for k, rows in fixed.items()}, open('vr_pos.json', 'w'), indent=1)
