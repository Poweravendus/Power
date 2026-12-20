exec(open('/tmp/claude-0/s/825975579187/scratchpad/patch/apply_s3_head.py').read())
import json
from collections import defaultdict
def longtable(sh_name, title, note, csvp, cols=None, widths=None, label_w=34):
    R = rd(csvp); cols = cols or list(R[0].keys())
    sh = sheet(sh_name, label_w, freeze='C5', widths=widths)
    head(sh, title, note)
    rows = [[(num(x[c]) if (num_ok(x[c]) and j) else x[c]) for j, c in enumerate(cols)] for x in R]
    table(sh, 3, title.split(' – ')[0], cols, rows, [[S['txt']] + [S['in1'] if num_ok(x[c]) else S['txt'] for c in cols[1:]] for x in R])
    return sh
def num_ok(v):
    try: float(v); return True
    except: return False

# 1. long coal PLF + peak/coal capacity
j = json.load(open(D + '/own/slide1.json'))
sh = sheet('S3_Coal_PLF_Long', 44)
head(sh, 'Coal & lignite PLF and peak demand vs coal capacity – India, FY06 to 8MFY27',
     'PLF: PLFs sheet FY06-FY25, CEA Annual Report 2025-26 for FY26 (65.18%), 8MFY27 = average Apr-Nov 2026. Coal capacity at March (Nov-26 for 8MFY27); peak = highest monthly peak of the year.')
n = len(j['cats'])
rows = [['Coal & lignite PLF'] + j['plf'], ['Coal & lignite capacity, MW'] + j['coalcap_mw'], ['Peak demand, GW'] + j['peak_gw'],
        ['Peak demand / coal capacity, x'] + [f'={gl(c)}7*1000/{gl(c)}6' for c in range(2, 2 + n)]]
table(sh, 3, 'Coal PLF and tightness', [''] + j['cats'], rows, [[S['txt']] + [S['fp']] * n, [S['txt']] + [S['in0']] * n, [S['txt']] + [S['in1']] * n, [S['bold']] + [S['fx']] * n])
LOG.append((sh, 'new sheet', 'Coal PLF FY06-8MFY27 and peak demand / coal capacity', 'Thermal slide 1'))

# 2. owner capacity & PLF (CEA station-wise)
sh = longtable('S3_Owner_Capacity', "Coal & gas capacity and PLF by owner – Nov'26 (CEA station-wise)",
               'Source: CEA monthly generation report Sub-Report 16 (station-wise), Nov-26; owner attribution of acquired plants by Avendus Spark Research (see mapping_confidence). Reconciles to CEA all-India totals.',
               'T4/owner_capacity_coal_gas_nov2026.csv', widths={'E': 12, 'F': 30}, label_w=14)
LOG.append((sh, 'new sheet', 'Coal and gas capacity, 8MFY27 PLF and market share by owner (56 owners)', 'Thermal slides 3-4'))
P = rd('T4/owner_monthly_plf_Apr-Nov2026.csv')
mons = sorted({x['month'] for x in P}); owners = []
for x in P:
    k = (x['sector'], x['owner_group'], x['fuel'])
    if k not in owners: owners.append(k)
pv = {(x['sector'], x['owner_group'], x['fuel'], x['month']): num(x['PLF_pct']) for x in P}
sh = sheet('S3_Owner_PLF_Monthly', 44, widths={'C': 10, 'D': 14})
head(sh, 'Monthly PLF by owner, Apr-Nov 2026 (coal & lignite, gas)', 'Source: CEA station-wise generation report (Sub-Report 16), generation / (capacity x hours).')
rows = [[f'{o} – {f} ({s_})'] + [(pv.get((s_, o, f, m)) or 0) / 100 if pv.get((s_, o, f, m)) is not None else None for m in mons] for s_, o, f in owners]
table(sh, 3, 'PLF by owner', [''] + mons, rows, [[S['txt']] + [S['fp']] * len(mons)] * len(rows))
LOG.append((sh, 'new sheet', 'Monthly PLF by owner Apr-Nov 2026', 'Thermal slide 4'))

H = rd('T4b/owner_plf_FY24_FY26.csv')
per = []; [per.append(x['period']) for x in H if x['period'] not in per]
own = []; [own.append((x['sector'], x['owner_group'])) for x in H if (x['sector'], x['owner_group']) not in own]
hv = {(x['sector'], x['owner_group'], x['period']): num(x['PLF_pct']) for x in H}
sh = sheet('S3_Owner_PLF_Annual', 44)
head(sh, 'Coal & lignite PLF by owner, FY24-FY26, 8MFY26 and 8MFY27', 'Source: CEA station-wise generation reports (Sub-Report 16), Apr-23 to Nov-26; owners as of today for all years (e.g. JSW incl. KSK Mahanadi). All-India within 0.1pp of CEA published (FY24 69.0 vs 69.1, FY25 69.5 vs 69.5, FY26 65.2 vs 65.2).')
rows = [[f'{o} ({s_})'] + [(hv.get((s_, o, pp)) or 0) / 100 if hv.get((s_, o, pp)) is not None else None for pp in per] for s_, o in own]
table(sh, 3, 'PLF by owner', [''] + [pp.split(' (')[0] for pp in per], rows, [[S['txt']] + [S['fp']] * len(per)] * len(rows))
LOG.append((sh, 'new sheet', 'Coal PLF by owner FY24-FY26, 8MFY26, 8MFY27 (CEA station-wise)', 'Thermal page 24 trend chart'))

# 3. central PLF (own calc from plant-wise sheet)
cp = json.load(open(D + '/own/central_plf.json'))
fys = ['FY23', 'FY24', 'FY25', 'FY26', '8MFY26', '8MFY27']
sh = sheet('S3_Central_PLF', 34)
head(sh, 'Central sector coal PLF by owner, FY23-8MFY27 (from the Central plant-wise sheet)', 'PLF = sum of generation / sum of (capacity x hours) over plant-months with data. NTPC standalone excludes gas CCPPs; JVs/subs = Meja, Nabinagar, Vallur, Jhajjar, Bhilai, Muzaffarpur, Patratu, Khurja, Seoni.')
rows = [[k] + [v.get(f) for f in fys] for k, v in cp['plf'].items()]
table(sh, 3, 'Central sector PLF', [''] + fys, rows, [[S['txt']] + [S['fp']] * len(fys)] * len(rows))
LOG.append((sh, 'new sheet', 'Central PLF by owner computed from plant-wise sheet', 'Thermal slide 4 (trend)'))

# 4. gas PLF by sector
G = rd('T4/gas_plf_by_sector_FY12_FY27YTD.csv')
gf = []; [gf.append(x['FY']) for x in G if x['FY'] not in gf]
sh = sheet('S3_Gas_PLF_Sector', 24)
head(sh, 'Gas-based power PLF by sector, FY12 to FY27 YTD', 'Source: CEA gas reports (March issues), year-to-date PLF.')
rows = [[s_] + [next((num(x['ytd_PLF_pct']) / 100 for x in G if x['FY'] == f and x['sector'] == s_), None) for f in gf] for s_ in ('All India', 'Central', 'State', 'Private')]
table(sh, 3, 'Gas PLF', [''] + gf, rows, [[S['txt']] + [S['fp']] * len(gf)] * 4)
LOG.append((sh, 'new sheet', 'Gas PLF by sector FY12-FY27YTD', 'Thermal slide 3'))

# 5. merchant
sh = longtable('S3_Merchant', 'Thermal PPA vs merchant exposure by company – 2023 baseline and Q2FY27',
               'Source: company presentations, annual reports and filings; 2023 baseline from Avendus Spark Sector Update (Sep-23). DERIVED rows are arithmetic on disclosed MW.',
               'T3/company_thermal_merchant.csv', cols=['company', 'metric', 'value', 'unit', 'as_of'], widths={'E': 60, 'F': 14, 'G': 12, 'H': 16}, label_w=16)
LOG.append((sh, 'new sheet', 'Merchant / PPA exposure by company', 'Thermal slide 5'))

# 6. targets vs actual
A = rd('T1/thermal_target_vs_actual_allindia.csv'); Nn = rd('T1/thermal_target_vs_actual_ntpc.csv')
fy = [x['fy'] for x in A]
sh = sheet('S3_Thermal_Targets', 40)
head(sh, 'Thermal capacity addition: target vs actual, MW, FY08-FY27 (FY27 to Oct-26)', 'Source: CEA Broad Status of Thermal Power Projects (March/April issues). NTPC group = NTPC + coal JVs/subsidiaries.')
rows = [['India – target'] + [num(x['cea_target_mw']) for x in A], ['India – actual'] + [num(x['cea_actual_total_mw']) for x in A],
        ['India – achievement'] + [f'={gl(c)}6/{gl(c)}5' for c in range(2, 2 + len(fy))],
        ['NTPC group – target'] + [num(x['ntpc_group_target_mw']) for x in Nn], ['NTPC group – actual'] + [num(x['ntpc_group_actual_total_mw']) for x in Nn],
        ['NTPC group – achievement'] + [f'=IF({gl(c)}8>0,{gl(c)}9/{gl(c)}8,"")' for c in range(2, 2 + len(fy))]]
table(sh, 3, 'Target vs actual', [''] + fy, rows, [[S['txt']] + [S['in0']] * len(fy)] * 2 + [[S['bold']] + [S['fp']] * len(fy)] + [[S['txt']] + [S['in0']] * len(fy)] * 2 + [[S['bold']] + [S['fp']] * len(fy)],
      notes=['Note: the Dec-25 deck said targets were missed in 11 of 19 years; official data (and that deck\'s own chart) show 14 of 19. NTPC FY09, FY15-FY17, FY19, FY25-FY26 figures in the Dec-25 deck differ from CEA – see source notes.'])
LOG.append((sh, 'new sheet', 'Thermal target vs actual FY08-FY27, India and NTPC group', 'Thermal slide 6'))

# 7. UC projects
sh = longtable('S3_UC_Projects', "Coal projects under construction – unit-wise, CEA Broad Status 31-Oct-2026",
               'Source: CEA Broad Status of Thermal Power Projects (Oct-2026). 51,780MW under construction; NCLT-resolved (4,845MW) and on-hold (2,260MW) listed separately.',
               'T1/thermal_UC_units_CEA_Oct2026.csv', cols=['project', 'cea_status', 'state', 'developer_group', 'sector', 'unit', 'mw', 'anticipated_trial_run_CEA', 'anticipated_fy', 'physical_progress', 'project_latest_cost_cr'],
               widths={'E': 26, 'F': 14, 'G': 22, 'H': 10, 'I': 8, 'J': 8, 'K': 12, 'L': 9, 'M': 10, 'N': 12}, label_w=30)
LOG.append((sh, 'new sheet', 'Unit-wise under-construction coal list (CEA Oct-26) incl. NCLT and on-hold', 'Thermal slide 7'))
longtable('S3_Adani_Reconciliation', 'Adani Power pipeline – CEA vs company vs GenCap deck', 'Project-by-project reconciliation; tariffs other than Anuppur (Rs5.838) are unverified.',
          'T1/reconciliation_adani.csv', cols=['adani_project', 'adani_locked_in_mw', 'adani_ppa_signed', 'cea_mw', 'cea_status_31Oct26', 'gencap_mw', 'gencap_tariff_rs_kwh', 'official_or_company_tariff_rs_kwh', 'comment'],
          widths={'E': 12, 'F': 16, 'G': 10, 'H': 26, 'I': 10, 'J': 10, 'K': 12, 'L': 80}, label_w=22)
LOG.append(('S3_Adani_Reconciliation', 'new sheet', 'Adani pipeline reconciliation', 'Resolves 23.9GW (GenCap) vs 17.6GW (CEA) vs company claims'))

# 8. coal supply & prices
AD = {x['fy']: x for x in rd('T2/allindia_coal_production_despatch.csv')}; IM = {x['fy']: x for x in rd('T2/india_coal_imports.csv')}
CI = {x['fy']: x for x in rd('T2/cil_annual_production_offtake.csv')}
fyc = ['FY20', 'FY21', 'FY22', 'FY23', 'FY24', 'FY25', 'FY26', 'FY27']
sh = sheet('S3_Coal_Supply', 44)
head(sh, 'Coal supply to power – production, despatch and imports, mn tonnes (FY27 = Apr-Nov, imports Apr-Oct)', 'Source: Ministry of Coal monthly statistics, CIL annual reports, CEA import reports, Ministry of Coal Annual Report 2025-26.')
rows = [['All-India production'] + [num(AD[f]['allindia_production_mt']) for f in fyc], ['All-India despatch to power (utilities)'] + [num(AD[f]['allindia_despatch_to_power_mt']) for f in fyc],
        ['CIL production'] + [num(CI[f]['cil_production_mt']) if f in CI else None for f in fyc], ['CIL despatch to power'] + [num(CI[f]['cil_despatch_to_power_util_mt']) if f in CI else None for f in fyc],
        ['Total coal imports'] + [num(IM[f]['total_coal_import_mt']) for f in fyc], ['Imports by power plants'] + [num(IM[f]['power_sector_import_mt']) for f in fyc],
        ['  of which blending at domestic-coal plants'] + [num(IM[f]['power_blending_dcb_plants_mt']) for f in fyc]]
table(sh, 3, 'Coal supply', [''] + fyc, rows, [[S['txt']] + [S['in1']] * len(fyc)] * len(rows))
LOG.append((sh, 'new sheet', 'Coal production, despatch to power, imports FY20-FY27YTD', 'Thermal slide 8'))
PR = rd('T2/intl_thermal_coal_prices_monthly.csv')
ms = [x['month'] for x in PR]
sh = sheet('S3_Coal_Prices', 36)
head(sh, 'Seaborne thermal coal prices, USD/tonne, monthly Jan-19 to Nov-26', 'Source: World Bank Pink Sheet (Australia Newcastle, South Africa Richards Bay, 6,000kcal); Indonesia HBA official where available (Oct-23 to Oct-26 not obtainable).')
rows = [['Australia (Newcastle)'] + [num(x['wb_australia_newcastle_6000_usd_t']) for x in PR], ['South Africa (Richards Bay)'] + [num(x['wb_south_africa_richards_bay_6000_usd_t']) for x in PR],
        ['Indonesia HBA (official)'] + [num(x['indonesia_hba_official_usd_t']) for x in PR]]
table(sh, 3, 'Coal prices', [''] + ms, rows, [[S['txt']] + [S['in1']] * len(ms)] * 3)
LOG.append((sh, 'new sheet', 'Seaborne coal prices monthly', 'Thermal slide 8'))

L = 'S1_Change_Log'
ws = b.sheet(L); last_row = max(int(rr.get('r')) for rr in ws.find(q('sheetData')))
st = int(b.get_cell(L, f'B{last_row}').get('s'))
b.set_cell(L, f'B{last_row+2}', string='Section 3 (Thermal) – 20-Dec-2026', style=S['blk'])
for i, rec in enumerate(LOG):
    for jx, v in enumerate(rec): b.set_cell(L, f'{gl(2+jx)}{last_row+3+i}', string=v, style=st)
b.save(OUT); print('saved', OUT, len(LOG))
