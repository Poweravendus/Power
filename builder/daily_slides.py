import sys; sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad')
from daily import wb, MON, MAGG, datetime
SRC = 'Source: Grid-India, Central Electricity Authority, Avendus Spark Research'
def pct(x, d=0): return f"{x*100:.{d}f}%"

def monthly_peaks():
    """Your 'Solar-Non-solar' sheet (Jan-19..Oct-26) + Nov-26 computed from daily data with the same definition:
    peak demand = max demand met in the month + shortage on that day."""
    ws = wb['Solar-Non-solar']; out = {}
    for r in ws.iter_rows(min_row=4, max_row=120, max_col=8, values_only=True):
        if isinstance(r[1], datetime.datetime): out[(r[1].year, r[1].month)] = (r[4] / 1000, r[7] / 1000)
    for k, days in MON.items():
        if k not in out and len(days) >= 28:
            s = max(days, key=lambda x: x['solar_met']); n = max(days, key=lambda x: x['non_met'])
            out[k] = ((s['solar_met'] + s['solar_sh']) / 1000, (n['non_met'] + n['non_sh']) / 1000)
    return dict(sorted(out.items()))

def lab(k): return datetime.date(k[0], k[1], 1).strftime('%b-%y')

def part_daily(B):
    P = monthly_peaks()
    ks = [k for k in P if k >= (2024, 4) and k <= (2026, 11)]
    def fy_max(fy, months=12):
        keys = [(fy - 1, m) for m in range(4, 13)] + [(fy, m) for m in range(1, 4)]
        keys = keys[:months]
        v = [P[k] for k in keys if k in P]
        return max(x[0] for x in v), max(x[1] for x in v)
    fys = [20, 21, 22, 23, 24, 25, 26]
    F = {f"FY{y}": fy_max(2000 + y) for y in fys}
    F['8MFY27'] = fy_max(2027, 8)
    f26_8 = fy_max(2026, 8)
    s27, n27 = F['8MFY27']; s26, n26 = F['FY26']
    B.slide('Demand', 'Demand',
        f"Solar vs Non-solar Peak – the non-solar (evening/night) peak hit a record {n27:.0f}GW in 8MFY27 (+{pct(n27/n26-1,0)}); with solar-hour peak at {s27:.0f}GW, the gap is ~{s27-n27:.0f}GW",
        [{'kind': 'line', 'title': 'Monthly Peak Demand – Solar vs Non-solar Hours, GW', 'cats': [lab(k) for k in ks],
          'series': [('Solar hours', [P[k][0] for k in ks]), ('Non-solar hours', [P[k][1] for k in ks])],
          'fmt': '0', 'colors': ['FFC000', '336699'], 'clean': True, 'show_vaxis': True, 'vmin': 180, 'vmax': 280},
         {'kind': 'bar', 'title': 'Peak Demand by FY – Solar vs Non-solar Hours, GW', 'cats': list(F),
          'series': [('Solar hours', [v[0] for v in F.values()]), ('Non-solar hours', [v[1] for v in F.values()])],
          'fmt': '0', 'colors': ['FFC000', '336699']}],
        [f"Since FY21, India's daily peak has occurred during solar hours (FY26: {s26:.0f}GW solar vs {n26:.0f}GW non-solar), as daytime AC and agri load have grown",
         f"In 8MFY27 the non-solar peak rose to a record {n27:.0f}GW (+{pct(n27/n26-1,0)} over FY26), while the solar-hour peak rose to {s27:.0f}GW (+{pct(s27/s26-1,0)})",
         f"On {MAGG[(2026,4)]['non_higher_days']} days in Apr'26 and {MAGG[(2026,7)]['non_higher_days']} days in Jul'26 the evening peak exceeded the daytime peak",
         "Solar can meet the daytime peak; the non-solar peak has to be met by coal, hydro, gas and storage – this is the real capacity constraint"],
        SRC, note='Peak demand = maximum demand met in the period + shortage on that day. Jan-19 to Oct-26 from DB Solar-Non-solar sheet; Nov-26 computed from daily data (same definition). FY27 = Apr-Nov 2026.')
    # shortages
    ks2 = [k for k in MAGG if (2024, 4) <= k <= (2026, 11) and MAGG[k]['n'] >= 28]
    A = MAGG
    tot_non = sum(A[k]['non_sh_days'] for k in ks2 if k >= (2026, 4)); tot_sol = sum(A[k]['solar_sh_days'] for k in ks2 if k >= (2026, 4))
    prev_non = sum(A[k]['non_sh_days'] for k in ks2 if (2025, 4) <= k <= (2025, 11))
    prev2_non = sum(A[k]['non_sh_days'] for k in ks2 if (2024, 4) <= k <= (2024, 11))
    prev2_max = max(A[k]['non_sh_max'] for k in ks2 if (2024, 4) <= k <= (2024, 11))
    mx = max(ks2, key=lambda k: A[k]['non_sh_max'])
    B.slide('Demand', 'Demand',
        f"Evening Shortages – non-solar hours saw shortages on {tot_non} of 244 days in 8MFY27 (Apr–Nov'25: {prev_non}; Apr–Nov'24: {prev2_non}), peaking at {A[mx]['non_sh_max']/1000:.1f}GW in {lab(mx)}",
        [{'kind': 'bar', 'title': 'Maximum Daily Peak Shortage in the Month – Solar vs Non-solar Hours, GW', 'cats': [lab(k) for k in ks2],
          'series': [('Solar hours', [A[k]['solar_sh_max'] / 1000 for k in ks2]), ('Non-solar hours', [A[k]['non_sh_max'] / 1000 for k in ks2])],
          'fmt': '0.0', 'colors': ['FFC000', 'C00000'], 'label_series': ['Non-solar hours'], 'gap': 60},
         {'kind': 'bar', 'title': 'Number of Days with a Peak Shortage in the Month – Solar vs Non-solar Hours', 'cats': [lab(k) for k in ks2],
          'series': [('Solar hours', [A[k]['solar_sh_days'] for k in ks2]), ('Non-solar hours', [A[k]['non_sh_days'] for k in ks2])],
          'fmt': '0', 'colors': ['FFC000', 'C00000'], 'label_series': ['Non-solar hours'], 'gap': 60}],
        [f"Shortages are now almost entirely an evening problem: in 8MFY27 there were shortages in non-solar hours on {tot_non} days vs {tot_sol} days in solar hours",
         f"Evening shortages track demand: {prev2_non} days in Apr–Nov'24 (max {prev2_max/1000:.1f}GW), down to {prev_non} in the weak-demand FY26, and back up to {tot_non} days in FY27 – Sep'26 had shortages on {A[(2026,9)]['non_sh_days']} of 30 days",
         f"The worst evening shortfall was {A[mx]['non_sh_max']/1000:.1f}GW ({lab(mx)}) – far larger than the ~0.5GW seen in the headline daily peak data",
         "This is the clearest case for storage, flexible thermal and PSP – and supports evening exchange prices"],
        SRC, note='Computed from daily Grid-India data (Day-wise Peak Demand sheet rows 143-147). Shortage = max over days of the shortage in that time band. Feb 1-14, 2024 missing in source.')
