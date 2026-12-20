import json, calendar, collections
d = json.load(open('/tmp/claude-0/s/825975579187/scratchpad/s3data/own/plantwise.json'))['central']
gen, cap = d['gen'], d['cap']
alias = {'BARH I': 'BARH  STPS', 'NTECL': 'VALLUR TPP', 'APCPL': 'INDIRA GANDHI STPP', 'NSPCL': 'BHILAI TPS', 'K.B.U.N.L': 'MUZAFFARPUR TPS'}
gas = lambda n: any(t in n for t in ('CCPP', ' GT', 'Liq'))
ntpc = [n for n in list(gen)[:35] if not gas(n)]
grp = {'NTPC (standalone)': ntpc,
       'NTPC JVs & subsidiaries': ['MEJA STPP', 'NABINAGAR STPP', 'NABINAGAR TPP', 'NTECL', 'APCPL', 'NSPCL', 'K.B.U.N.L', 'PATRATU STPP', 'KHURJA TPP', 'SEIONI TPP'],
       'DVC': ['BOKARO TPS `A` EXP', 'BOKARO `B` TPS', 'CHANDRAPURA(DVC) TPS', 'DURGAPUR STEEL TPS', 'DURGAPUR TPS', 'KODARMA TPP', 'MEJIA TPS', 'RAGHUNATHPUR TPP'],
       'NLC (incl. JVs)': ['BARSINGSAR LIGNITE', 'NEYVELI ( EXT) TPS', 'NEYVELI NEW TPP', 'NEYVELI TPS-I', 'NEYVELI TPS-II', 'NEYVELI TPS-II EXP', 'NTPL TUTICORIN  TPP', 'GHATAMPUR TPP'],
       'Central gas': [n for n in gen if gas(n)]}
def hours(ym): y, m = map(int, ym.split('-')); return calendar.monthrange(y, m)[1] * 24
def fy_of(ym): y, m = map(int, ym.split('-')); return y + 1 if m >= 4 else y
out = collections.defaultdict(dict); capmw = {}
for g, plants in grp.items():
    acc = collections.defaultdict(lambda: [0.0, 0.0]); mon = {}
    for p in plants:
        G = gen[p]; C = cap[alias.get(p, p)]
        for ym, gv in G.items():
            cv = C.get(ym)
            if gv is None or cv is None or cv <= 0: continue
            k = f'FY{fy_of(ym) % 100:02d}'; acc[k][0] += gv * 1000; acc[k][1] += cv * hours(ym)
            y, m = map(int, ym.split('-'))
            if m >= 4 and m <= 11: kk = f'8MFY{(y + 1) % 100:02d}'; acc[kk][0] += gv * 1000; acc[kk][1] += cv * hours(ym)
            mon.setdefault(ym, [0, 0]); mon[ym][0] += gv * 1000; mon[ym][1] += cv * hours(ym)
    for k, (a, b) in acc.items(): out[g][k] = a / b if b else None
    capmw[g] = sum((cap[alias.get(p, p)].get('2026-11') or 0) for p in plants)
for g in out:
    print(f"{g:26s} cap Nov-26 {capmw[g]:8.0f}  " + '  '.join(f"{k} {out[g].get(k, 0) * 100:4.1f}" for k in ('FY23', 'FY24', 'FY25', 'FY26', '8MFY26', '8MFY27')))
json.dump({'plf': out, 'cap': capmw}, open('/tmp/claude-0/s/825975579187/scratchpad/s3data/own/central_plf.json', 'w'))
