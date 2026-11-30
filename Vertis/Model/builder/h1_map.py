"""H1 FY27 (Apr–Sep 2026) actuals mapped to the model rows, from Results_Q2_FY27_Unaudited.pdf (consolidated, Rs mn).
P&L p.7, BS p.8, CFS p.9, NAV p.12, Trust NDCF p.13, distributions p.51. Same line mapping as hist_map.py."""
import json, sys
hm = json.load(open(sys.argv[1]))
F26 = {k: v.get('FY26') for k, v in hm['hist'].items()}
h = {}
# P&L
h['rev'] = 20669.44
h['opex'] = round(263.26 + 1497.18 + 308.87 + 121.41 + 74.02 + 318.66 + 85.25 + 126.98 + 84.79, 2)
h['mmr'] = 723.45
h['prem'] = 0.0
h['imfee'] = 293.43
h['trustexp'] = round(4.15 + 46.79 + 4.41 + 8.25, 2)          # valuation, audit (Trust + SPVs, not split in H1), trustee, rating
h['oi'] = round(394.43 + 110.61 + 1224.64, 2)                  # incl. Rs 1,063 mn modification gain on financial assets (Q2)
h['da'] = round(85.71 + 5426.63 + 145.22, 2)                   # incl. exceptional items (as history)
h['fin'] = round(4275.18 + 312.34, 2)
h['ctax'] = 1114.12
h['dtax'] = 622.01
h['nci_pat'] = 490.11
# BS 30-Sep-26 (SCA receivable split not disclosed at H1: non-SCA other financial assets held at Mar-26 level)
nc_oth = 47676.55 - 47007.11
c_oth = 17062.23 - 16768.14
h['unitcap'] = 128610.63
h['oeq'] = round(-50600.94 - 18257.95, 2)
h['nci'] = 3535.23
h['debt'] = round(97868.71 + 28595.40, 2)
h['oncl'] = round(1813.60 + 26.93, 2)
h['mmr_prov'] = 2806.41
h['dtl'] = 6343.77
h['intang'] = 108249.45
h['ppe'] = 751.06
h['hamfa'] = round(45072.12 - nc_oth + 17233.13 - c_oth, 2)
h['goodwill'] = 0.0
h['otnca'] = round(nc_oth + 1014.70 + 1419.24 + 795.96, 2)
h['recv'] = 1134.14
h['cash'] = round(21376.72 + 6957.70 + 1116.49, 2)
h['otca'] = round(137.59 + c_oth + 1977.02, 2)
h['pay'] = round(75.38 + 1358.56, 2)
h['otcl'] = round(1799.18 + 410.57 + 2835.11 + 14.73, 2)
# CFS H1
h['cf_pbt'] = 8193.14
h['cf_da'] = round(85.71 + 5426.63, 2)
h['cf_fin'] = 4587.52
h['cf_oi'] = -394.43
h['cf_other'] = round(16846.07 - h['cf_pbt'] - h['cf_da'] - h['cf_fin'] - h['cf_oi'], 2)
h['cf_recv'] = -247.49
h['cf_pay'] = -240.14
h['cf_ham'] = 2839.39
h['cf_wcoth'] = round(-23.46 + 761.80 + 79.44 - 23.51 - 114.13, 2)
h['cf_tax'] = -1386.89
h['cf_capex'] = -51.71
h['cf_int'] = 0.0
# investing other + movement in bank deposits / liquid investments that the model counts as cash
bs_cash_def_adj = (6957.70 - 4966.00) + (1116.49 - 1863.28)
h['cf_invoth'] = round(-296.98 + 51.71 + bs_cash_def_adj, 2)
h['cf_units'] = 0.0
h['cf_borr'] = 35642.00
h['cf_repay'] = -24915.36
h['cf_finpaid'] = round(-4201.01 - 111.29, 2)
h['cf_dist'] = -10387.03
h['cf_ncidist'] = -515.17
h['cf_finoth'] = 0.0
h['cf_open'] = F26['cash']
# other
h['ndcf'] = 9814.90             # Trust NDCF H1 after release (E) = distribution declared for Q1+Q2 FY27
h['dist'] = 9814.90             # Q1 FY27 3.25 (31-Jul-26) + Q2 FY27 3.25 (13-Nov-26)
h['dpu'] = 6.50
h['units'] = 1509.984
h['navpu'] = 106.43             # FV NAV per unit 30-Sep-26
h['q1_dist_paid'] = 4907.45     # FY27 distribution already paid in H1 (Q1 FY27, paid Aug-26)
# checks
tel = h['unitcap'] + h['oeq'] + h['nci'] + h['debt'] + h['oncl'] + h['mmr_prov'] + h['dtl']
tas = h['intang'] + h['ppe'] + h['hamfa'] + h['goodwill'] + h['otnca'] + h['recv'] + h['cash'] + h['otca'] - h['pay'] - h['otcl']
ebitda = h['rev'] - h['opex'] - h['mmr'] - h['prem'] - h['imfee'] - h['trustexp']
pbt = ebitda + h['oi'] - h['da'] - h['fin']
cf = sum(h[k] for k in ['cf_pbt', 'cf_da', 'cf_fin', 'cf_oi', 'cf_other', 'cf_recv', 'cf_pay', 'cf_ham', 'cf_wcoth', 'cf_tax', 'cf_capex', 'cf_int',
                        'cf_invoth', 'cf_units', 'cf_borr', 'cf_repay', 'cf_finpaid', 'cf_dist', 'cf_ncidist', 'cf_finoth'])
print('BS diff', round(tel - tas, 2), '| PBT', round(pbt, 2), 'vs 8193.14 | PAT', round(pbt - h['ctax'] - h['dtax'], 2), 'vs 6457.01',
      '| CF close', round(h['cf_open'] + cf, 2), 'vs BS cash', h['cash'])
hm['h1'] = h
json.dump(hm, open(sys.argv[2], 'w'), indent=1)
