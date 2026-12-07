"""Exhibits 2 and 3, same plain style as Chart 1."""
import csv, datetime as dt, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.dates as mdates
plt.rcParams['font.family'] = 'Carlito'
DARK, GREY = '#1F4E79', '#404040'

def frame(ax, ylab):
    ax.set_ylabel(ylab, fontsize=8, color=GREY)
    ax.tick_params(labelsize=8, colors=GREY)
    for s in ('top', 'right'): ax.spines[s].set_visible(False)
    for s in ('left', 'bottom'): ax.spines[s].set_color('#BFBFBF')
    ax.yaxis.grid(True, color='#E7E7E7', lw=0.6); ax.set_axisbelow(True)
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%b-%y'))

# ---- Exhibit 2: lithium carbonate (Jan-25 onward)
d, v = [], []
for r in csv.DictReader(open('data/lithium_carbonate_daily.csv')):
    day = dt.date.fromisoformat(r['date'])
    if day >= dt.date(2025, 1, 1): d.append(day); v.append(float(r['usd_per_t']) / 1000)
fig, ax = plt.subplots(figsize=(7.5, 2.8), dpi=200)
ax.plot(d, v, color=DARK, lw=1.4)
idx = lambda day: d.index(day)
hi = max(range(len(v)), key=lambda i: v[i])
for i, txt, up in [(idx(dt.date(2025, 12, 1)), f'Dec-25 {v[idx(dt.date(2025, 12, 1))]:.1f}', False), (hi, f'Peak {v[hi]:.1f}', True),
                   (idx(dt.date(2026, 9, 1)), f'Sep-26 {v[idx(dt.date(2026, 9, 1))]:.1f}', True), (len(v) - 1, f'{v[-1]:.1f}', True)]:
    ax.annotate(txt, (d[i], v[i]), xytext=(0, 6) if up else (14, -16), textcoords='offset points', ha='center', fontsize=7.5, color=GREY)
ax.set_ylim(0, 32)
ax.set_xlim(dt.date(2025, 1, 1), dt.date(2026, 12, 31))
ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=(1, 4, 7, 10)))
frame(ax, '$ thousand / tonne')
fig.tight_layout(); fig.savefig('chart_2_lithium_carbonate.png')

# ---- Exhibit 3: India 2-hour tariffs
rows = [r for r in csv.DictReader(open('data/bess_2h_tariffs.csv')) if r['award_month'] >= '2025-07-01']
x = [dt.date.fromisoformat(r['award_month']) for r in rows]
y = [float(r['wtd_tariff_lakh']) for r in rows]
fig, ax = plt.subplots(figsize=(7.5, 2.8), dpi=200)
ax.scatter(x, y, s=22, color=DARK, zorder=3)
LAB = {'APTRANSCO': 'APTRANSCO', 'PSPCL': 'PSPCL', 'MSEDCL': 'MSEDCL', 'KPTCL': 'KPTCL'}
for xi, yi, r in zip(x, y, rows):
    for k, lab in LAB.items():
        if r['tender'].startswith(k):
            ax.annotate(f'{lab} {yi:.2f}', (xi, yi), xytext=(0, 7 if lab != 'APTRANSCO' else -12), textcoords='offset points', ha='center', fontsize=7.5, color=GREY)
ax.set_ylim(0, 4)
ax.set_xlim(dt.date(2025, 7, 1), dt.date(2026, 12, 31))
ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=(1, 4, 7, 10)))
frame(ax, 'Rs. lakh / MW / month')
fig.tight_layout(); fig.savefig('chart_3_india_2h_tariffs.png')
print('ok')
