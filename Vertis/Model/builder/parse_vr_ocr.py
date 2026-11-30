"""Parse OCR text of the Sep-26 valuation report DCF appendices (pages 136-162) into vr_sep26.json.
Column layout per SPV is taken from the Jun-26 report (same valuer, same tables). Ambiguous cells (dashes read as
'2', ':', '-', etc.) are resolved by the table identities; rows that cannot be reconciled are reported."""
import re, json, sys, itertools, glob, datetime as dt

OCR = sys.argv[1]          # folder with pNNN.txt
JUN = json.load(open(sys.argv[2]))
OUT = sys.argv[3]
FIRST, LAST = int(sys.argv[4]), int(sys.argv[5])

NUMTOK = re.compile(r'\(?[\d,]+(?:\.\d+)?\)?%?')
DASHY = {'2', ':', '-', '—', '–', '.', '=', '~', '_', ';', "'", '"', '|', 'z', 'Z'}


def num(t):
    t = t.strip()
    neg = t.startswith('(') or t.endswith(')')
    t = t.strip('()%').replace(',', '')
    v = float(t)
    return -v if neg else v


def fy_of(label):
    if re.fullmatch(r'\d{4}', label):
        return int(label)
    m = re.fullmatch(r'FY(\d{2})', label)
    if m:
        return 2000 + int(m.group(1))
    d = dt.datetime.strptime(label, '%d-%b-%y').date()
    return d.year + 1 if d.month >= 4 else d.year


def schema(code):
    b = JUN[code]
    if b['kind'] == 'HAM':
        return 'HAM', ['fin_income', 'chg_fin_asset', 'om_income', 'inflow', 'om_exp', 'mm_exp', 'chg_wc', 'tax', 'outflow', 'fcff', 'caf', 'df', 'pv']
    prem = any(r.get('premium') for r in b['rows']) or code in ('GEPL', 'JPEPL')
    return 'annual', ['revenue', 'expenses', 'ebitda', 'margin', 'mmr'] + (['premium'] if prem else []) + ['capex', 'chg_wc', 'tax', 'fcff', 'caf', 'df', 'pv']


def check(kind, r):
    tol = lambda a, b, t=2.5: abs(a - b) <= t
    if kind == 'HAM':
        ok = tol(r['fin_income'] + r['chg_fin_asset'] + r['om_income'], r['inflow']) and \
             tol(r['om_exp'] + r['mm_exp'] + r['chg_wc'] + r['tax'], r['outflow']) and tol(r['inflow'] - r['outflow'], r['fcff'])
    else:
        ok = tol(r['revenue'] - r['expenses'], r['ebitda']) and \
             tol(r['ebitda'] - r['mmr'] - r.get('premium', 0) - r['capex'] - r['chg_wc'] - r['tax'], r['fcff'])
    pv_ok = abs(r['fcff'] * r['df'] - r['pv']) <= abs(r['fcff']) * 0.006 + 3
    return ok and pv_ok


FREE = {'annual': ['mmr', 'premium', 'capex', 'chg_wc', 'tax'], 'HAM': ['chg_fin_asset', 'om_income', 'mm_exp', 'chg_wc', 'tax', 'om_exp']}


def cands(tok, free):
    t = tok.strip()
    if t in DASHY - {'2'} or re.fullmatch(r'[^\d]+', t):
        return [0.0]
    neg = t.startswith('-') and len(t) > 1 and t[1].isdigit()
    m = NUMTOK.search(t)
    if not m:
        return [0.0]
    v = num(m.group(0))
    if neg:
        v = -v
    out = [v]
    if free:
        out += [-v]
        if t == '2':
            out = [0.0, 2.0, -2.0]
    return out


def solve(kind, names, toks):
    K = len(names)
    free = set(FREE[kind])
    n = len(toks)
    free_idx = [j for j, f in enumerate(names) if f in free]
    for drop in range(0, 3):
        for dropped in itertools.combinations(range(n), drop):
            base = [t for i, t in enumerate(toks) if i not in dropped]
            if len(base) > K:
                continue
            for ins in itertools.combinations(free_idx, K - len(base)):
                it = iter(base)
                opts = []
                for j in range(K):
                    opts.append([0.0] if j in ins else cands(next(it), names[j] in free))
                # limit sign-flip explosion: try unflipped first
                for combo in itertools.product(*opts):
                    vals = dict(zip(names, combo))
                    if kind == 'annual':
                        vals.setdefault('premium', 0.0)
                    if check(kind, vals):
                        return vals
    return None


res, problems = {}, []
for p in range(FIRST, LAST + 1):
    lines = open(f'{OCR}/p{p:03d}.txt').read().split('\n')
    title = next((l for l in lines if 'Appendix 2.' in l), '')
    m = re.search(r'Appendix (2\.\d+): Valuation of (\S+) as on', title)
    if not m:
        problems.append((p, 'no title', title))
        continue
    app, code = m.group(1), m.group(2)
    code = code.strip(',.')
    code = {'JK1i': 'JK1'}.get(code, code)
    kind, names = schema(code)
    wm = re.search(r'WACC\s+([\d.]+)\s*%', ' '.join(lines[:8]))
    wacc = float(wm.group(1)) / 100 if wm else None
    rows, foot = [], {}
    for l in lines:
        s = l.strip()
        mm = re.match(r'^(\d{4}|FY\d{2}|\d{1,2}-[A-Za-z]{3}-\d{2})\s+(.*)$', s)
        if mm:
            toks = s.split()[1:]
            vals = solve(kind, names, toks)
            if vals is None:
                problems.append((p, code, mm.group(1), ' '.join(toks)))
                vals = {'_unresolved': ' '.join(toks)}
            vals['period'] = mm.group(1)
            vals['fy'] = fy_of(mm.group(1))
            rows.append(vals)
            continue
        for key, pat in (('pv_explicit', 'Present Value of Explicit'), ('pv_wc_release', 'Working Capital Released'),
                         ('cash', 'Closing Cash'), ('ev', 'Enterprise Value')):
            if pat in s:
                t = NUMTOK.findall(s.split(pat)[-1])
                if t:
                    foot[key] = num(t[-1])
    res[code] = dict(appendix=app, wacc=wacc, kind=kind, rows=rows, page=p, **foot)

json.dump(res, open(OUT, 'w'), indent=1)
print('parsed', len(res), 'SPVs; unresolved rows:', len(problems))
for x in problems:
    print('  ', x)
for c, b in res.items():
    ok = [r for r in b['rows'] if '_unresolved' not in r]
    pv = sum(r['pv'] for r in ok)
    print(f"{c:6s} p{b['page']} wacc={b['wacc']} rows={len(b['rows']):2d} sumPV={pv:9.1f} pv_expl={b.get('pv_explicit')} wc_rel={b.get('pv_wc_release')} cash={b.get('cash')}")
