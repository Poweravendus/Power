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

# ---- Exhibit 2: lithium carbonate
d, v = [], []
for r in csv.DictReader(open('data/lithium_carbonate_daily.csv')):
    d.append(dt.date.fromisoformat(r['date'])); v.append(float(r['usd_per_t']) / 1000)
fig, ax = plt.subplots(figsize=(7.5, 2.8), dpi=200)
ax.plot(d, v, color=DARK, lw=1.4)
lo = min(range(len(v)), key=lambda i: v[i] if d[i].year == 2025 else 1e9)
hi = max(range(len(v)), key=lambda i: v[i] if d[i].year == 2026 else 0)
for i, txt, dy in [(lo, f'2025 low {v[lo]:.1f}', -3.2), (hi, f'Peak {v[hi]:.1f}', 1.2), (len(v) - 1, f'{v[-1]:.1f}', 1.2)]:
    ax.annotate(txt, (d[i], v[i]), xytext=(0, 6 if dy > 0 else -12), textcoords='offset points', ha='center', fontsize=7.5, color=GREY)
ax.set_ylim(0, 32)
ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=(1, 4, 7, 10)))
frame(ax, '$ thousand / tonne')
fig.tight_layout(); fig.savefig('chart_2_lithium_carbonate.png')

# ---- Exhibit 3: India 2-hour tariffs
rows = list(csv.DictReader(open('data/bess_2h_tariffs.csv')))
x = [dt.date.fromisoformat(r['award_month']) for r in rows]
y = [float(r['wtd_tariff_lakh']) for r in rows]
fig, ax = plt.subplots(figsize=(7.5, 2.8), dpi=200)
ax.scatter(x, y, s=22, color=DARK, zorder=3)
LAB = {'GUVNL 250MW BESS': 'GUVNL', 'APTRANSCO': 'APTRANSCO', 'PSPCL': 'PSPCL', 'MSEDCL': 'MSEDCL'}
for xi, yi, r in zip(x, y, rows):
    for k, lab in LAB.items():
        if r['tender'].startswith(k):
            ax.annotate(f'{lab} {yi:.2f}', (xi, yi), xytext=(0, 7 if lab != 'APTRANSCO' else -12), textcoords='offset points', ha='center', fontsize=7.5, color=GREY)
ax.set_ylim(0, 5)
ax.set_xlim(dt.date(2024, 1, 1), dt.date(2026, 12, 31))
ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=(1, 4, 7, 10)))
frame(ax, 'Rs. lakh / MW / month')
fig.tight_layout(); fig.savefig('chart_3_india_2h_tariffs.png')
print('ok')
