"""Parse the Jun-26 Vertis valuation report (Appendix 2.x DCF tables) into vr_jun26.json (Rs mn)."""
import re, json, datetime as dt, sys

txt = open(sys.argv[1]).read().split('\n')
OUT = sys.argv[2]

starts = [(i, m.group(1), m.group(2)) for i, l in enumerate(txt)
          for m in [re.search(r'Appendix (2\.\d+): Valuation of (\S+) as on', l)] if m]
starts.append((len(txt), None, None))
NUM = r'\(?-?[\d,]*\.?\d+\)?%?|-|NA'


def num(s):
    s = s.strip()
    if s in ('-', 'NA', ''):
        return 0.0
    neg = s.startswith('(') and s.endswith(')')
    s = s.strip('()').replace(',', '').rstrip('%')
    v = float(s)
    return -v if neg else v


def fy_of(label):
    label = label.strip()
    if re.fullmatch(r'\d{4}', label):
        return int(label)
    m = re.fullmatch(r'FY(\d{2})', label)
    if m:
        return 2000 + int(m.group(1))
    d = dt.datetime.strptime(label, '%d-%b-%y').date()
    return d.year + 1 if d.month >= 4 else d.year


res = {}
for k in range(len(starts) - 1):
    i0, app, code = starts[k]
    i1 = starts[k + 1][0]
    block = txt[i0:i1]
    head = ' '.join(block[:8])
    wacc_m = re.search(r'WACC\s+([\d.]+)%', head)
    wacc = float(wacc_m.group(1)) / 100 if wacc_m else None
    ham = 'Finance' in head
    premium = 'Premium' in head
    rows = []
    foot = {}
    for l in block[2:]:
        s = l.strip()
        if not s:
            continue
        m = re.match(r'^(\d{4}|FY\d{2}|\d{1,2}-[A-Za-z]{3}-\d{2})\s+(.*)$', s)
        if m:
            toks = re.findall(NUM, m.group(2))
            vals = [num(t) for t in toks]
            rows.append((m.group(1), vals))
            continue
        for key, pat in (('pv_explicit', r'Present Value of Explicit Period Cash Flows'),
                         ('pv_wc_release', r'PV of Working Capital Released'),
                         ('ev', r'^Enterprise Value'), ('cash', r'Closing Cash & Cash Equivalents'),
                         ('adj_ev', r'^Adjusted Enterprise Value'), ('cash_adj_ev', r'Cash Adjusted Enterprise Value')):
            if re.search(pat, s) and key not in foot:
                t = re.findall(NUM, s.split('Value')[-1] if key in ('ev', 'adj_ev', 'cash_adj_ev') else s)
                if t:
                    foot[key] = num(t[-1])
        if 'Adjusted Enterprise Value' in s and s.startswith('Adjusted'):
            break
    recs = []
    for lab, v in rows:
        if ham:
            # Finance income, Chg fin asset, O&M income, Total inflow, O&M exp, MM exp, Chg WC, Tax, Total outflow, FCFF, CAF, DF, PV
            if len(v) != 13:
                raise SystemExit(f'{code} HAM row {lab} has {len(v)} cols: {v}')
            names = ['fin_income', 'chg_fin_asset', 'om_income', 'inflow', 'om_exp', 'mm_exp', 'chg_wc', 'tax', 'outflow', 'fcff', 'caf', 'df', 'pv']
        else:
            names = ['revenue', 'expenses', 'ebitda', 'margin', 'mmr'] + (['premium'] if premium else []) + ['capex', 'chg_wc', 'tax', 'fcff', 'caf', 'df', 'pv']
            if len(v) != len(names):
                raise SystemExit(f'{code} toll row {lab} has {len(v)} cols (expected {len(names)}): {v}')
        r = dict(zip(names, v))
        r['period'] = lab
        r['fy'] = fy_of(lab)
        if not ham and 'premium' not in r:
            r['premium'] = 0.0
        recs.append(r)
    res[code] = dict(appendix=app, wacc=wacc, kind='HAM' if ham else 'annual', rows=recs, **foot)

json.dump(res, open(OUT, 'w'), indent=1)
tot = 0
for c, b in res.items():
    pv = sum(r['pv'] for r in b['rows'])
    ev = b.get('ev', 0)
    tot += ev if c != 'GRICL' else ev * 0.568
    print(f"{c:6s} {b['kind']:6s} wacc={b['wacc']} rows={len(b['rows']):3d} fy {b['rows'][0]['fy'] if b['rows'] else '-'}-{b['rows'][-1]['fy'] if b['rows'] else '-'} "
          f"sumPV={pv:9.1f} pv_expl={b.get('pv_explicit')} wc_rel={b.get('pv_wc_release')} EV={ev} cash={b.get('cash')} adjEV={b.get('adj_ev')}")
print('Total EV (GRICL at 56.8%):', round(tot, 1))
