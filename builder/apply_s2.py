"""Section 2 (supply position): add S2_ sheets from public CEA / MNRE / PPAC / company data, in the house format."""
import sys, csv, collections, datetime, os
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/patch')
from xlsxpatch import Book, q
from openpyxl.formula.translate import Translator
from openpyxl.utils import get_column_letter as gl

D = '/tmp/claude-0/s/825975579187/scratchpad/s2data'
BASE, OUT = sys.argv[1], sys.argv[2]
b = Book(BASE)
N0 = '#,##0_);(#,##0)'; N1 = '#,##0.0_);(#,##0.0)'
S = dict(title=b.style(color='FF0000'), hdr=b.style(bold=True, halign='right'), blk=b.style(bold=True, bottom=True), blkline=b.style(bottom=True),
         txt=b.style(), bold=b.style(bold=True), note=b.style(color='FF0000'), in0=b.style(fmt=N0), in1=b.style(fmt=N1), in2=b.style(fmt='#,##0.00'),
         fp=b.style(fmt='0.0%'), fb0=b.style(bold=True, fmt=N0), est1=b.style(fmt=N1, fill='FFF2CC'), yel=b.style(fmt='0.0%', fill='FFF2CC'),
         yel1=b.style(fmt=N1, fill='FFF2CC'), fb1=b.style(bold=True, fmt=N1), fbx=b.style(bold=True, fmt='0.00"x"'), fx=b.style(fmt='0.00"x"'))
LOG = []

def col_of(j): return 'B' if j == 0 else gl(4 + j)

def table(sheet, r0, title, header, rows, styles, notes=()):
    ncol = max(len(header), max((len(x) for x in rows), default=1))
    for j, h in enumerate(header):
        if j and h is not None: b.set_cell(sheet, f'{col_of(j)}{r0}', string=h, style=S['hdr'])
    b.set_cell(sheet, f'B{r0+1}', string=title, style=S['blk'])
    for c in range(3, 4 + ncol): b.set_cell(sheet, f'{gl(c)}{r0+1}', style=S['blkline'])
    for i, row in enumerate(rows):
        r = r0 + 2 + i
        for j, v in enumerate(row):
            if v is None or v == '': continue
            ref = f'{col_of(j)}{r}'; st = styles[i][j] if isinstance(styles[i], (list, tuple)) else styles[i]
            if isinstance(v, str) and v.startswith('='):
                b.set_cell(sheet, ref, formula=Translator(v, origin=f'{gl(1+j)}{r}').translate_formula(ref), style=st)
            elif isinstance(v, str): b.set_cell(sheet, ref, string=v, style=S['txt'] if j == 0 else st)
            else: b.set_cell(sheet, ref, value=v, style=st)
    r = r0 + 2 + len(rows)
    for k, t in enumerate(notes): b.set_cell(sheet, f'B{r+k}', string=t, style=S['note'])
    return r + len(notes) + 1

def sheet(name, label_w=40, freeze='E5', widths=None):
    w = {'B': label_w}; w.update(widths or {})
    return b.add_sheet(name, widths=w, freeze=freeze)

def head(sh, t1, t2):
    b.set_cell(sh, 'B1', string=t1, style=S['title']); b.set_cell(sh, 'B2', string=t2, style=S['note'])

rd = lambda p: list(csv.DictReader(open(os.path.join(D, p))))
num = lambda x: float(x) if x not in (None, '') else None

# =====================================================================================
# 1. Ownership by sector x fuel, monthly (CEA Installed Capacity Report)
# =====================================================================================
A = rd('A/cea_installed_capacity_sector_fuel.csv')
months = sorted({x['date'] for x in A})
mlab = [datetime.date(int(m[:4]), int(m[5:7]), 1).strftime('%b-%y') for m in months]
val = {(x['date'], x['sector'], x['fuel']): float(x['MW']) for x in A}
sh = sheet('S2_Ownership_Monthly', 34)
head(sh, 'Installed capacity by owner (Central / State / Private) and fuel – India, utilities, MW, month-end',
     'Source: CEA Installed Capacity Report (monthly), All-India utilities table. Captive excluded. Hydro = large hydro >25MW incl. pumped storage; RES = MNRE renewables (excl. large hydro). RES sector split is labelled provisional by CEA.')
fuels = [('Coal + lignite', ('Coal', 'Lignite')), ('Gas', ('Gas',)), ('Diesel', ('Diesel',)), ('Hydro (large, incl. PSP)', ('Hydro_large_incl_PSP',)),
         ('Nuclear', ('Nuclear',)), ('Renewables (RES, MNRE)', ('RES_MNRE',)), ('Total', ('Grand_Total',))]
r = 3
for title, fl in fuels:
    rows = []
    for sec in ('Central', 'State', 'Private'):
        rows.append([sec] + [sum(val.get((m, sec, f), 0) for f in fl) for m in months])
    rows.append(['Total'] + [f'=SUM({gl(c)}{r+2}:{gl(c)}{r+4})' for c in range(2, 2 + len(months))])
    rows.append(['Private share'] + [f'={gl(c)}{r+4}/{gl(c)}{r+5}' for c in range(2, 2 + len(months))])
    sty = [[S['txt']] + [S['in0']] * len(months)] * 3 + [[S['bold']] + [S['fb0']] * len(months), [S['txt']] + [S['fp']] * len(months)]
    r = table(sh, r, f'{title}, MW', [''] + mlab, rows, sty)
# check vs CEA All-India
rows = [['CEA All-India total (as printed)'] + [val[(m, 'All India', 'Grand_Total')] for m in months],
        ['Check: sum of sectors less printed total'] + [f'={gl(c)}{r-3}-{gl(c)}{r+2}' for c in range(2, 2 + len(months))]]
r = table(sh, r, 'Check', [''] + mlab, rows, [[S['txt']] + [S['in0']] * len(months)] * 2,
          notes=['CEA temporarily removed units under long outage from 30-Apr-2025 (2,825MW coal, 4,400.84MW gas, 100MW nuclear) and from 31-Aug-2026 (370MW coal/lignite, 978.4MW gas, 300.9MW diesel).',
                 'RES ownership is reclassified in steps (Central 1.6GW -> 9.3GW in Aug-25; State 2.7 -> 18.4GW in Jan-26) and Central RES is frozen at 13,181MW since Mar-26: use for broad shares only.'])
LOG.append((sh, 'new sheet', f'Capacity by owner x fuel, {mlab[0]}–{mlab[-1]} (CEA)', 'Fills the FY26 RE ownership gap; monthly ownership was not in the database'))

# FY26 RE ownership into the original sheet (AC43:AC45 were blank)
ic = 'India - Installed Capacity'
for rr, sec in ((43, 'Central'), (44, 'State'), (45, 'Private')):
    b.set_cell(ic, f'AC{rr}', value=val[('2026-03-end', sec, 'RES_MNRE')], style=int(b.get_cell(ic, f'AB{rr}').get('s')))
LOG.append((ic, 'AC43:AC45', 'FY26 renewables ownership filled from CEA Mar-26 report (Central 13,181 / State 18,436 / Private 191,656 MW)', 'Was blank, which made FY26 Private total 88.9GW'))

# =====================================================================================
# 2. MNRE RE capacity Oct-26 / Nov-26
# =====================================================================================
M = rd('A/mnre_re_installed.csv')
cats = []
for x in M:
    k = (x['category'], x['subcategory'])
    if k not in cats: cats.append(k)
mv = {(x['date'], x['category'], x['subcategory']): float(x['MW']) for x in M if x['MW']}
mdates = sorted({x['date'] for x in M})
sh = sheet('S2_RE_Capacity_MNRE', 46, freeze='C5')
head(sh, 'Renewable installed capacity by type – India, MW (MNRE)', 'Source: MNRE state-wise installed RE capacity and physical progress (30.10.2026 / 30.11.2026). Matches CEA RES totals.')
rows = [[f'{c} – {s}' if s and s != c else c] + [mv.get((d, c, s)) for d in mdates] + [x['source_url'] for x in M if (x['category'], x['subcategory']) == (c, s)][:1] for c, s in cats]
table(sh, 3, 'Renewable capacity (MW)', [''] + [datetime.date.fromisoformat(d).strftime('%d-%b-%y') for d in mdates] + ['Source'], rows,
      [[S['txt']] + [S['in1']] * len(mdates) + [S['note']]] * len(rows))
LOG.append((sh, 'new sheet', 'MNRE RE capacity by type, Oct-26 and Nov-26', 'Nov-26 RE capacity was missing (Renewables sheet stops Oct-26)'))

# =====================================================================================
# 3. Pumped storage (CEA status report)
# =====================================================================================
P = rd('A/psp_projects_cea_nov2026.csv'); PS = rd('A/psp_summary_cea.csv')
sh = sheet('S2_PSP', 40, freeze='C5', widths={'F': 14, 'G': 20, 'H': 22, 'I': 30})
head(sh, 'Pumped storage (PSP) – India, status as of Nov-2026', 'Source: CEA "Status of Pumped Storage Development in India" (Nov-2026; Mar-2026 for comparison).')
rows = [[x['category'] + (f" ({x['as_of']})" if x['as_of'] != '2026-11' else ''), num(x['total_nos']), num(x['total_MW'])] for x in PS if x['category']]
r = table(sh, 3, 'Summary', ['', 'Projects (no.)', 'MW'], rows, [[S['txt'], S['in0'], S['in0']]] * len(rows))
rows = [[x['project'], x['status'], x['state'], num(x['MW']), x['units'], x['developer'], x['commissioning_actual_or_anticipated']] for x in P]
table(sh, r, 'Projects in operation and under construction', ['', 'Status', 'State', 'MW', 'Units', 'Developer', 'Commissioning'], rows,
      [[S['txt'], S['txt'], S['txt'], S['in0'], S['txt'], S['txt'], S['txt']]] * len(rows))
LOG.append((sh, 'new sheet', 'PSP: 7.4GW operating, 16.8GW under construction (Nov-26), project list', 'Evening-capable storage capacity'))

# =====================================================================================
# 4. Gas to power (PPAC)
# =====================================================================================
G = rd('B/gas_consumption_power_ppac.csv')
gv = {(x['date'], x['metric'], x['unit'][:6]): float(x['value']) for x in G if x['value']}
gm = sorted({x['date'] for x in G if x['date'][:2] == '20'}); gfy = ['FY20', 'FY21', 'FY22', 'FY23', 'FY24', 'FY25 (P)', 'FY26 (P)']
per = gfy + [''] + gm
lab = [p.replace(' (P)', 'P') for p in gfy] + [''] + [datetime.date(int(m[:4]), int(m[5:7]), 1).strftime('%b-%y') for m in gm]
sh = sheet('S2_Gas_Power', 34)
head(sh, 'Natural gas consumed by the power sector – India, MMSCMD', 'Source: PPAC sectoral natural gas consumption (historical + current xlsx). MMSCMD = MMSCM / days. FY25-FY26 provisional; Aug-26 looks rounded (provisional). Nov-26 not yet published.')
mets = [('Power – domestic gas', 'ng_consumption_power_domestic'), ('Power – RLNG', 'ng_consumption_power_rlng'), ('Power – total', 'ng_consumption_power_total'),
        ('All sectors – total', 'ng_consumption_all_sectors_total')]
rows = [[l] + [gv.get((p, m, 'MMSCMD')) if p else None for p in per] for l, m in mets]
rows.append(['Power share of total gas use'] + [f'={gl(c)}7/{gl(c)}8' if p else None for c, p in zip(range(2, 2 + len(per)), per)])
rows.append(['Gas capacity it can run at full load, GW (4.5 MMSCMD per GW)'] + [f'={gl(c)}7/4.5' if p else None for c, p in zip(range(2, 2 + len(per)), per)])
sty = [[S['txt']] + [S['in1']] * len(per)] * 2 + [[S['bold']] + [S['fb1']] * len(per), [S['txt']] + [S['in1']] * len(per), [S['txt']] + [S['fp']] * len(per), [S['txt']] + [S['yel1']] * len(per)]
table(sh, 3, 'Gas consumption, MMSCMD', [''] + lab, rows, sty,
      notes=['Full-load conversion assumes ~4.5 MMSCMD of gas per GW of combined-cycle capacity at 100% PLF (assumption, yellow). ~20GW of gas capacity is installed (CEA).'])
LOG.append((sh, 'new sheet', 'Gas to power FY20–FY26 and monthly Apr-19–Oct-26 (PPAC), with GW the gas can run', 'Gas capacity is fuel-constrained; used to adjust firm capacity'))

# =====================================================================================
# 5. Coal stock at plants (CEA daily coal stock report, month-ends)
# =====================================================================================
C = rd('B/coal_stock_cea_monthend.csv')
cv = {(x['date'], x['metric']): num(x['value']) for x in C}
cd = sorted({x['date'] for x in C})
sh = sheet('S2_Coal_Stock', 40)
head(sh, 'Coal stock at thermal power plants – India, month-end', 'Source: CEA daily coal stock report (npp.gov.in archive), All-India grand total. Days of stock derived = stock / daily requirement at 85% PLF (CEA prints no all-India days figure).')
mets = [('Coal stock – total, MT', 'coal_stock_total', S['fb1']), ('  domestic, MT', 'coal_stock_domestic', S['in1']), ('  imported, MT', 'coal_stock_imported', S['in1']),
        ('Normative stock requirement, MT', 'normative_stock_requirement', S['in1']), ('Stock as % of normative', 'stock_pct_of_normative', S['fp']),
        ('Days of stock (derived)', 'days_of_stock_derived', S['in1']), ('Plants with critical stock (<25% of normative), no.', 'plants_critical_stock_count', S['in0']),
        ('Capacity monitored, MW', 'monitored_capacity', S['in0'])]
def pv(d, m):
    v = cv.get((d, m))
    if m == 'stock_pct_of_normative' and v is not None and v > 1.5: v = v / 100
    return v
rows = [[l] + [pv(d, m) for d in cd] for l, m, _ in mets]
table(sh, 3, 'Coal stock', [''] + [datetime.date.fromisoformat(d).strftime('%d-%b-%y') for d in cd], rows, [[S['txt']] + [st] * len(cd) for _, _, st in mets],
      notes=['Critical count uses CEA\'s current definition (stock <25% of normative); not comparable with older days-based critical / super-critical counts. Normative days are seasonal (~18–24) and have changed over time.'])
LOG.append((sh, 'new sheet', f'Coal stock month-ends {cd[0]}–{cd[-1]} (CEA)', 'Fuel side of the supply position'))

# =====================================================================================
# 6. Company capacity (listed players)
# =====================================================================================
K = rd('D/company_capacity.csv')
sh = sheet('S2_Company_Capacity', 22, freeze='C5', widths={'E': 34, 'F': 16, 'G': 22, 'H': 12, 'I': 12, 'J': 60})
head(sh, 'Installed and under-construction capacity of listed power companies, MW', 'Source: company websites, investor presentations and results (via exchange filings); date of each figure in "As of". "Derived" rows are by subtraction – use with care.')
rows = [[x['company'], x['scope'], x['status'], x['fuel'], num(x['value_MW']), x['as_of'], (x['note'] or '')[:200]] for x in K]
table(sh, 3, 'Capacity by company', ['', 'Scope', 'Status', 'Fuel', 'MW', 'As of', 'Note'], rows, [[S['txt'], S['txt'], S['txt'], S['txt'], S['in0'], S['txt'], S['note']]] * len(rows))
LOG.append((sh, 'new sheet', '13 listed companies: operational and under-construction MW by fuel', 'Who owns India\'s supply (investor view)'))

# =====================================================================================
# 7. Generation at peak – official snapshots
# =====================================================================================
PG = rd('D/peak_generation_mix.csv')
sh = sheet('S2_Peak_Gen_Mix', 26, freeze='C5', widths={'E': 30, 'F': 26, 'G': 22, 'H': 12, 'I': 12, 'J': 60})
head(sh, 'Generation by source at peak demand – official snapshots', 'Grid-India daily reports could not be fetched from this machine (site refuses foreign connections); these are the official figures published by PIB / Lok Sabha, plus one secondary source (flagged).')
rows = [[x['date'], x['time'], x['peak_type'], x['source_fuel'], num(x['value']), (num(x['share_of_total_gen_pct']) or 0) / 100 or None, x['source_type']] for x in PG]
table(sh, 3, 'Generation at peak', ['', 'Time', 'Peak type', 'Source', 'MW', 'Share', 'Source type'], rows,
      [[S['txt'], S['txt'], S['txt'], S['txt'], S['in0'], S['fp'], S['note']]] * len(rows))
LOG.append((sh, 'new sheet', 'Official peak-hour generation snapshots (PIB 28-Apr-26, LS Q.73 23-Jul-26)', 'Daily evening-peak mix not fetchable; needs Grid-India reports from the user'))

# =====================================================================================
# 8. Thermal availability (PAF) and official PLF
# =====================================================================================
T = rd('C/thermal_PAF_PLF_annual.csv')
fys = [f'FY{y}' for y in range(14, 27)]
tv = {(x['period'], x['metric'], x['sector_or_fuel']): float(x['value']) / 100 for x in T if x['value']}
sh = sheet('S2_PLF_PAF', 40)
head(sh, 'Coal & lignite thermal performance – availability (PAF), outages and PLF, all-India and by sector',
     'Source: CEA Review of Performance of Thermal Power Stations (PAF/outages, last published for FY18) and CEA Annual Reports (PLF FY19–FY26). CEA has not published PAF after FY18.')
rows = []; sty = []
for lab, met, sec in [('PAF (operating availability) – All India', 'operating_availability_PAF_pct', 'All India'), ('  Central', 'operating_availability_PAF_pct', 'Central'),
                      ('  State', 'operating_availability_PAF_pct', 'State'), ('  Private', 'operating_availability_PAF_pct', 'Private'),
                      ('Forced outage – All India', 'forced_outage_pct', 'All India'), ('Planned maintenance – All India', 'planned_maintenance_pct', 'All India')]:
    rows.append([lab] + [tv.get((f, met, sec)) for f in fys]); sty.append([S['bold'] if lab[0] != ' ' else S['txt']] + [S['fp']] * len(fys))
r = table(sh, 3, 'Availability and outages, %', [''] + fys, rows, sty)
rows = []; sty = []
for lab, sec in [('PLF – All India', 'All India'), ('  Central', 'Central'), ('  State', 'State'), ('  Private IPP', 'Private IPP'), ('  Private utility', 'Private Utility')]:
    rows.append([lab] + [tv.get((f, 'PLF_pct', sec)) for f in fys]); sty.append([S['bold'] if lab[0] != ' ' else S['txt']] + [S['fp']] * len(fys))
table(sh, r, 'PLF (CEA official), %', [''] + fys, rows, sty,
      notes=['FY26 official all-India coal & lignite PLF is 65.18% (CEA Annual Report 2025-26); the PLFs sheet had 59.7% – corrected there.'])
LOG.append((sh, 'new sheet', 'PAF/outages FY14–FY18 and official PLF by sector FY19–FY26 (CEA)', 'PAF not published after FY18 – availability adjustment cannot be made from official data'))

# fix FY26 annual PLFs in the original PLFs sheet with CEA official values
for rr, sec in ((5, 'Central'), (6, 'State'), (7, 'Private IPP'), (8, 'Private Utility'), (9, 'All India'), (12, 'All India')):
    b.set_cell('PLFs', f'AC{rr}', value=round(tv[('FY26', 'PLF_pct', sec)], 4))
LOG.append(('PLFs', 'AC5:AC9, AC12', 'FY26 annual PLFs replaced with CEA official (All-India 65.18%; Central 69.5%, State 58.1%, IPP 68.15%, Pvt utility 61.92%)',
            'Old FY26 values (e.g. 59.7% all-India) did not match CEA or the sheet\'s own monthly data; FY24/FY25 already matched CEA'))

# =====================================================================================
# 9. Gross additions, retirements, removals (CEA monthly IC report notes)
# =====================================================================================
E = rd('C/capacity_events_by_fy_fuel.csv'); R = rd('C/capacity_retirements_annual.csv')
efy = ['FY20', 'FY21', 'FY22', 'FY23', 'FY24', 'FY25', 'FY26', 'FY27YTD_Apr-Nov26']
ev = collections.defaultdict(float)
for x in E: ev[(x['period'], x['metric'], x['fuel'])] += float(x['value'])
keys = []
for x in E:
    k = (x['metric'], x['fuel'])
    if k not in keys: keys.append(k)
order = ['gross_mw_addition', 'gross_mw_retirement', 'gross_mw_temp_removal', 'gross_mw_reclass_out', 'gross_mw_reclass_in', 'gross_mw_uprate', 'gross_mw_derate', 'gross_mw_revision']
keys.sort(key=lambda k: (order.index(k[0]) if k[0] in order else 99, k[1]))
names = {'gross_mw_addition': 'Added', 'gross_mw_retirement': 'Retired', 'gross_mw_temp_removal': 'Removed temporarily (long outage)', 'gross_mw_reclass_out': 'Moved to captive',
         'gross_mw_reclass_in': 'Included for first time', 'gross_mw_uprate': 'Uprated', 'gross_mw_derate': 'Derated', 'gross_mw_revision': 'Revised'}
sh = sheet('S2_Capacity_Events', 44)
head(sh, 'Gross capacity additions, retirements and removals – coal, lignite, gas, diesel, hydro, nuclear, MW', 'Source: compiled unit by unit from the notes of 93 CEA monthly installed-capacity reports (Mar-19 to Nov-26); retirements reconcile to CEA Annual Report 2025-26 p.20.')
rows = [[f'{names.get(m, m)} – {f}'] + [ev.get((p, m, f)) or None for p in efy] for m, f in keys]
r = table(sh, 3, 'Capacity events by year (MW)', [''] + ['FY20', 'FY21', 'FY22', 'FY23', 'FY24', 'FY25', 'FY26', 'FY27 YTD (Apr–Nov)'], rows, [[S['txt']] + [S['in0']] * len(efy)] * len(rows))
rv = {x['period']: float(x['value']) for x in R if x['sector_or_fuel'] == 'All fuels'}
rows = [['Retired – all fuels (CEA official)'] + [rv.get(p) for p in efy]]
table(sh, r, 'Check: CEA official retirements (MW)', [''] + ['FY20', 'FY21', 'FY22', 'FY23', 'FY24', 'FY25', 'FY26', 'FY27 YTD'], rows, [[S['txt']] + [S['in0']] * len(efy)],
      notes=['Apr-25: CEA temporarily removed 2,825MW coal, 4,400.84MW gas and 100MW nuclear under very long outage (added back if they generate); Aug-26: a further 370MW coal/lignite, 978.4MW gas, 300.9MW diesel.',
             'CEA books units in the month it is informed, not always the CoD month. FY22: 1,500MW of coal moved from IPP to captive (not retired).'])
LOG.append((sh, 'new sheet', 'Gross additions / retirements / temporary removals by fuel FY20–FY27 YTD', 'Database had only net changes; explains the Apr-25 gas/coal drop'))

# =====================================================================================
# 10. Pipeline and official plans
# =====================================================================================
PL = rd('C/capacity_plans_pipeline.csv')
sh = sheet('S2_Pipeline', 56, freeze='C5', widths={'E': 12, 'F': 14, 'G': 16, 'H': 90})
head(sh, 'Official capacity plans and under-construction pipeline – thermal, hydro, pumped storage, nuclear', 'Source: PIB releases, Lok Sabha answers, CEA Broad Status of Thermal Projects (31-Oct-26), CEA hydro status (Jun-26). Facts only – no forecast.')
rows = [[x['metric'].replace('_', ' '), num(x['value']), x['unit'], x['as_of'], (x['note'] or '')[:220]] for x in PL]
table(sh, 3, 'Plans and pipeline', ['', 'Value', 'Unit', 'As of', 'Note'], rows, [[S['txt'], S['in0'], S['txt'], S['txt'], S['note']]] * len(rows))
LOG.append((sh, 'new sheet', 'Coal plan (80GW by FY32 -> 97GW by FY35 -> 105GW by FY36), thermal 51.8GW / hydro 13.4GW / PSP 15.9GW / nuclear 8GW under construction', 'Sources the coal-plan claim; pipeline facts'))

# =====================================================================================
# 11. Firm capacity vs evening peak
# =====================================================================================
def mcol(y, m): return gl(37 + (y - 2012) * 12 + (m - 4))
pts = [('FY20', mcol(2020, 3)), ('FY21', mcol(2021, 3)), ('FY22', mcol(2022, 3)), ('FY23', mcol(2023, 3)), ('FY24', mcol(2024, 3)), ('FY25', mcol(2025, 3)), ('FY26', mcol(2026, 3)), ('8MFY27', mcol(2026, 11))]
evening = [182591, 179382, 190417, 201724, 221037, 235679, 237813, 255952]
solarpk = [182610, 189644, 200570, 211856, 241556, 250070, 245416, 271008]
gm_idx = {m: i for i, m in enumerate(gm)}
gcol = lambda per_label: gl(4 + 1 + per.index(per_label))      # column of a period in S2_Gas_Power
gas_ref = [f"'S2_Gas_Power'!${gcol(f)}$7" for f in gfy] + [f"AVERAGE('S2_Gas_Power'!${gcol('2026-04')}$7:${gcol('2026-10')}$7)"]
sh = sheet('S2_Firm_vs_Evening', 52)
head(sh, 'Firm (dispatchable) capacity vs evening (non-solar) peak demand – India, MW',
     'Capacity: India - Installed Capacity sheet (Mar of each FY; Nov-26 for 8MFY27). Evening / solar-hour peak: India_Day-Wise_Peak_Demand, Solar-Non-solar sheet (max of the FY). Gas: S2_Gas_Power.')
ic = "'India - Installed Capacity'"
rows = [['Coal + lignite'] + [f'={ic}!${c}$5' for _, c in pts], ['Gas'] + [f'={ic}!${c}$6' for _, c in pts], ['Hydro (large, incl. pumped storage)'] + [f'={ic}!${c}$8' for _, c in pts],
        ['Nuclear'] + [f'={ic}!${c}$9' for _, c in pts]]
rows.append(['Firm capacity'] + [f'=SUM({gl(c)}5:{gl(c)}8)' for c in range(2, 10)])
rows.append(['Evening (non-solar) peak demand'] + evening)
rows.append(['Solar-hour peak demand'] + solarpk)
rows.append(['Firm capacity / evening peak (x)'] + [f'={gl(c)}9/{gl(c)}10' for c in range(2, 10)])
rows.append(['Gas the power sector actually got, MMSCMD'] + ['=' + g for g in gas_ref])
rows.append(['Gas capacity that gas can run at full load (4.5 MMSCMD/GW)'] + [f'=MIN({gl(c)}6,{gl(c)}13/4.5*1000)' for c in range(2, 10)])
rows.append(['Firm capacity with gas at fuel-limited level'] + [f'={gl(c)}5+{gl(c)}7+{gl(c)}8+{gl(c)}14' for c in range(2, 10)])
rows.append(['Fuel-adjusted firm capacity / evening peak (x)'] + [f'={gl(c)}15/{gl(c)}10' for c in range(2, 10)])
rows.append(['Growth a year since FY20 – firm capacity'] + [None] + [f'=({gl(c)}9/$E$9)^(1/{(c-2) if c < 9 else 6.67})-1' for c in range(3, 10)])
rows.append(['Growth a year since FY20 – evening peak'] + [None] + [f'=({gl(c)}10/$E$10)^(1/{(c-2) if c < 9 else 7})-1' for c in range(3, 10)])
rows.append(['Spare firm capacity above evening peak (nameplate)'] + [f'={gl(c)}9-{gl(c)}10' for c in range(2, 10)])
rows.append(['Spare firm capacity above evening peak (gas fuel-limited)'] + [f'={gl(c)}15-{gl(c)}10' for c in range(2, 10)])
sty = [[S['txt']] + [S['in0']] * 8] * 4 + [[S['bold']] + [S['fb0']] * 8, [S['txt']] + [S['in0']] * 8, [S['txt']] + [S['in0']] * 8, [S['bold']] + [S['fbx']] * 8,
       [S['txt']] + [S['in1']] * 8, [S['txt']] + [S['in0']] * 8, [S['txt']] + [S['in0']] * 8, [S['bold']] + [S['fbx']] * 8, [S['txt']] + [S['fp']] * 8, [S['txt']] + [S['fp']] * 8,
       [S['bold']] + [S['fb0']] * 8, [S['txt']] + [S['in0']] * 8]
table(sh, 3, 'Firm capacity vs evening peak', [''] + [p for p, _ in pts], rows, sty,
      notes=['Nameplate basis: not all firm capacity is available at once (outages, maintenance). CEA last published plant availability for FY18 (coal PAF 70.7%), so no official availability adjustment is applied.',
             'From Apr-25 CEA temporarily removed ~7.3GW of long-outage capacity (coal 2.8GW, gas 4.4GW, nuclear 0.1GW) – those units were not generating anyway.',
             'Wind and battery storage also contribute in the evening but are not firm; ~17GWh of BESS commissioned by Nov-26 (BESS database). FY20 evening peak uses Apr-19–Mar-20; 8MFY27 = Apr–Nov 2026.'])
LOG.append((sh, 'new sheet', 'Firm capacity vs evening peak FY20–8MFY27, plain and gas-fuel-adjusted', 'Section 2 closing slide: supply position at peak'))

L = 'S1_Change_Log'
ws = b.sheet(L); last_row = max(int(rr.get('r')) for rr in ws.find(q('sheetData')))
st = int(b.get_cell(L, f'B{last_row}').get('s'))
b.set_cell(L, f'B{last_row+2}', string='Section 2 (Supply position) – 18-Dec-2026', style=S['blk'])
for i, rec in enumerate(LOG):
    for j, v in enumerate(rec): b.set_cell(L, f'{gl(2+j)}{last_row+3+i}', string=v, style=st)
b.save(OUT)
print('saved', OUT, len(LOG), 'log entries')
