"""Chart 1: India BESS installed capacity vs CEA requirement. Plain style to match the house note."""
import openpyxl, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['font.family'] = 'Carlito'  # metric twin of Calibri

wb = openpyxl.load_workbook('../India_BESS_Database_Model.xlsx', data_only=True)
ws = wb['BESS Estimates']
lab = [ws.cell(22, c).value for c in range(4, 14)]
gwh = [ws.cell(35, c).value / 1000 for c in range(4, 14)]
cea = {'FY27E': 34.72, 'FY30E': 208.25, 'FY32E': 236.22}

DARK, LIGHT, GREY = '#1F4E79', '#9DC3E6', '#404040'
fig, ax = plt.subplots(figsize=(7.5, 3.0), dpi=200)
x = range(len(lab))
cols = [DARK if l.endswith(('A', 'YTD')) else LIGHT for l in lab]
ax.bar(x, gwh, color=cols, width=0.6)
for i, v in enumerate(gwh):
    if v >= 3:
        ax.text(i, max(v, cea.get(lab[i], 0)) + 5, f'{v:.0f}' if v >= 10 else f'{v:.1f}', ha='center', va='bottom', fontsize=8, color=GREY)
for k, v in cea.items():
    i = lab.index(k)
    ax.plot([i - 0.38, i + 0.38], [v, v], color=GREY, lw=1.4, ls='--')
ax.set_xticks(list(x)); ax.set_xticklabels(lab, fontsize=8, color=GREY)
ax.set_ylabel('GWh', fontsize=8, color=GREY)
ax.tick_params(axis='y', labelsize=8, colors=GREY)
ax.set_ylim(0, 340)
for s in ('top', 'right'): ax.spines[s].set_visible(False)
for s in ('left', 'bottom'): ax.spines[s].set_color('#BFBFBF')
ax.yaxis.grid(True, color='#E7E7E7', lw=0.6); ax.set_axisbelow(True)
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
ax.legend(handles=[Patch(color=DARK, label='Actual (FY27YTD = 2-Dec-26)'), Patch(color=LIGHT, label='Our estimate'),
                   Line2D([], [], color=GREY, ls='--', lw=1.4, label='CEA requirement (FY27 35, FY30 208, FY32 236 GWh)')],
          fontsize=7.5, frameon=False, loc='upper left')
fig.tight_layout()
fig.savefig('chart_1_india_bess_installed.png')
print([round(v, 1) for v in gwh])
