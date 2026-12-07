"""Exhibit: IEX day-ahead price, solar hours vs evening peak (monthly averages), same plain style as other exhibits.
Input data/iex_dam_monthly_spread.csv: monthly simple average of hourly DAM MCP (Rs/kWh), computed from the IEX DAM
hourly sheet. Solar hours = 09:00-16:00 (7 blocks); evening peak = 18:00-22:00 (4 blocks)."""
import csv, datetime as dt, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.dates as mdates
plt.rcParams['font.family'] = 'Carlito'
DARK, LIGHT, GREY = '#1F4E79', '#8FB4D9', '#404040'
rows = [r for r in csv.DictReader(open('data/iex_dam_monthly_spread.csv')) if r['month'] >= '2024-01']
d = [dt.date(int(r['month'][:4]), int(r['month'][5:]), 15) for r in rows]
eve = [float(r['evening_18_22']) for r in rows]; sol = [float(r['solar_09_16']) for r in rows]
fig, ax = plt.subplots(figsize=(7.5, 2.8), dpi=200)
ax.fill_between(d, sol, eve, color='#DDEBF7', lw=0)
ax.plot(d, eve, color=DARK, lw=1.6); ax.plot(d, sol, color=LIGHT, lw=1.6)
ax.axhline(10, color='#BFBFBF', lw=0.8, ls='--')
ax.annotate('Price cap 10', (d[0], 10), xytext=(0, 3), textcoords='offset points', fontsize=7.5, color=GREY)
ax.annotate(f'Evening peak\n(6-10 pm) {eve[-1]:.1f}', (d[-1], eve[-1]), xytext=(6, 0), textcoords='offset points', ha='left', va='center', fontsize=7.5, color=DARK)
ax.annotate(f'Solar hours\n(9 am-4 pm) {sol[-1]:.1f}', (d[-1], sol[-1]), xytext=(6, 0), textcoords='offset points', ha='left', va='center', fontsize=7.5, color='#2E75B6')
ax.set_ylim(0, 11.5)
ax.set_xlim(dt.date(2024, 1, 1), dt.date(2027, 3, 31))
ax.set_ylabel('Rs. / kWh', fontsize=8, color=GREY)
ax.tick_params(labelsize=8, colors=GREY)
for s in ('top', 'right'): ax.spines[s].set_visible(False)
for s in ('left', 'bottom'): ax.spines[s].set_color('#BFBFBF')
ax.yaxis.grid(True, color='#E7E7E7', lw=0.6); ax.set_axisbelow(True)
ax.set_xticks([dt.date(y, m, 1) for y in (2024, 2025, 2026) for m in (1, 4, 7, 10)])
ax.xaxis.set_major_formatter(mdates.DateFormatter('%b-%y'))
fig.tight_layout(); fig.savefig('chart_4_iex_spread.png')
print('ok')
