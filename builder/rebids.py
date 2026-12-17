import openpyxl, datetime, re
from collections import defaultdict
wb = openpyxl.load_workbook('/tmp/claude-0/s/825975579187/scratchpad/db/Renewable_All_Bids_Master.xlsx', data_only=True, read_only=True)
ws = wb['ALL Schemes-Final']
ROWS = []
for i, r in enumerate(ws.iter_rows(min_row=3, max_row=1557, values_only=True), start=3):
    # columns: A=0 ... C=2 scheme, F=5 company, G=6 MW, H=7 type, I=8 complex type, L=11 storage MW, O=14 award, Q=16 agency, T=19 won, U=20 tariff, Y=24 FY
    if r[19] != 'Won' or not isinstance(r[6], (int, float)): continue
    fy = r[24]
    ROWS.append(dict(row=i, scheme=r[2] or '', co=(r[5] or 'Unattributed').strip(), mw=float(r[6]), typ=r[7], ctype=r[8], stor=r[11] if isinstance(r[11], (int, float)) else 0,
                     award=r[14], agency=(r[16] or '').strip(), tariff=r[20], fy=int(fy) if isinstance(fy, (int, float)) else None))
FYS = list(range(2017, 2028))
def lab(y): return f"FY{y-2000}" if y != 2027 else '8MFY27'
def by(key, filt=lambda r: True, val='mw'):
    d = defaultdict(lambda: defaultdict(float))
    for r in ROWS:
        if r['fy'] and filt(r): d[key(r)][r['fy']] += r[val]
    return d
TYPE = by(lambda r: r['ctype'])
AG = by(lambda r: {'SECI': 'SECI', '-States': 'States', '-NTPC, NHPC etc': 'NTPC/NHPC/SJVN/NHPC', 'IREDA': 'IREDA'}.get(r['agency'], r['agency']))
def tariff(ctype, y):
    num = den = 0
    for r in ROWS:
        if r['ctype'] == ctype and r['fy'] == y and isinstance(r['tariff'], (int, float)) and 1 <= r['tariff'] <= 12:
            num += r['tariff'] * r['mw']; den += r['mw']
    return num / den if den else None
def share(filt, years):
    d = defaultdict(float); tot = 0
    for r in ROWS:
        if r['fy'] in years and filt(r):
            d[r['co'].title() if r['co'].lower() != 'others' else 'Others'] += r['mw']; tot += r['mw']
    return sorted(d.items(), key=lambda kv: -kv[1]), tot
if __name__ == '__main__':
    for k, v in TYPE.items(): print(k, [round(v.get(y, 0)) for y in FYS])
    for k, v in AG.items(): print(k, [round(v.get(y, 0)) for y in FYS])
    for c in ['Solar', 'Wind', 'Hybrid', 'FDRE', 'RTC', 'Solar + ESS']: print('T', c, [round(tariff(c, y), 2) if tariff(c, y) else None for y in FYS])
    for yrs in [(2027,), (2026,), tuple(range(2021, 2028))]:
        s, t = share(lambda r: True, yrs); print(yrs, round(t), [(k, round(v)) for k, v in s[:12]])
