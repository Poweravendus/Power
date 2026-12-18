import openpyxl, datetime
from collections import defaultdict
wb = openpyxl.load_workbook('/tmp/claude-0/s/825975579187/scratchpad/db/DayWise_Peak.xlsx', read_only=True, data_only=True)
ws = wb['Day-wise Peak Demand']
R = {r: list(v) for r, v in enumerate(ws.iter_rows(min_row=1, max_row=151, values_only=True), start=1)}
hdr = R[3]
DAYS = []
for c, d in enumerate(hdr):
    if not isinstance(d, datetime.datetime): continue
    g = lambda r: R[r][c] if isinstance(R[r][c], (int, float)) else None
    sm, nm, ss, ns = g(143), g(144), g(146), g(147)
    if sm is None or nm is None: continue
    DAYS.append(dict(d=d, solar_met=sm, non_met=nm, solar_sh=ss or 0, non_sh=ns or 0,
                     solar_dem=sm + (ss or 0), non_dem=nm + (ns or 0)))
DAYS.sort(key=lambda x: x['d'])
def mkey(d): return d.strftime('%b-%y')
def fy(d): return d.year + 1 if d.month >= 4 else d.year
MON = defaultdict(list)
for x in DAYS: MON[(x['d'].year, x['d'].month)].append(x)
def agg(days):
    return dict(n=len(days),
        solar_peak=max(x['solar_dem'] for x in days), non_peak=max(x['non_dem'] for x in days),
        solar_avg=sum(x['solar_dem'] for x in days) / len(days), non_avg=sum(x['non_dem'] for x in days) / len(days),
        non_sh_max=max(x['non_sh'] for x in days), solar_sh_max=max(x['solar_sh'] for x in days),
        non_sh_days=sum(1 for x in days if x['non_sh'] > 0), solar_sh_days=sum(1 for x in days if x['solar_sh'] > 0),
        non_higher_days=sum(1 for x in days if x['non_dem'] > x['solar_dem']))
MAGG = {k: agg(v) for k, v in sorted(MON.items())}
if __name__ == '__main__':
    print('days', len(DAYS), DAYS[0]['d'].date(), DAYS[-1]['d'].date())
    # gaps
    ds = [x['d'] for x in DAYS]; gaps = [(a.date(), b.date()) for a, b in zip(ds, ds[1:]) if (b - a).days > 1]
    print('gaps', gaps[:10], len(gaps))
    for (y, m), a in list(MAGG.items())[-14:]:
        print(f"{y}-{m:02d} n={a['n']} solarPk={a['solar_peak']:.0f} nonPk={a['non_peak']:.0f} nonShMax={a['non_sh_max']:.0f} nonShDays={a['non_sh_days']} solarShDays={a['solar_sh_days']} nonHigher={a['non_higher_days']}")
