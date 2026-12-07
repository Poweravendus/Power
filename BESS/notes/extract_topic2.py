"""Extract Topic 2 exhibit data.
1) China lithium carbonate 99.5% (L4CNMJGO Index, $/t) daily from the Bloomberg workbook -> data/lithium_carbonate_daily.csv
2) India 2-hour standalone BESS winning bids (Rs. lakh/MW/month) from the bids master -> data/bess_2h_tariffs.csv
Usage: python3 -I extract_topic2.py <bloomberg.xlsx> <Renewable_All_Bids_Master.xlsx> <outdir>
"""
import sys, re, csv, datetime as dt
import openpyxl

bbg, master, out = sys.argv[1], sys.argv[2], sys.argv[3]

# ---- 1. lithium carbonate: 'Main - Values' (to Mar-26) + 'Incremental - Bloom formula' (Mar-26 on)
wb = openpyxl.load_workbook(bbg, data_only=True)
px = {}
for sheet, col in [('Main - Values', 1), ('Incremental - Bloom formula', 1)]:
    for r in wb[sheet].iter_rows(min_row=9, values_only=True):
        if isinstance(r[0], dt.datetime) and isinstance(r[col], (int, float)):
            px[r[0].date()] = r[col]
with open(f'{out}/lithium_carbonate_daily.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['date', 'usd_per_t'])
    for d in sorted(px):
        if d >= dt.date(2024, 1, 1): w.writerow([d.isoformat(), round(px[d], 2)])

# ---- 2. tariffs
wb = openpyxl.load_workbook(master, read_only=True, data_only=True)
rows = list(wb['ALL Schemes-Final'].iter_rows(min_row=2, values_only=True))
h = rows[0]; ix = {k: i for i, k in enumerate(h) if k}
# tenders whose name does not state MW/MWh (checked against tender documents: all 2-hour)
DUR_OVERRIDE = {'GUVNL 250MW BESS': 2, 'SECI BESS 2': 2, 'GUVNL BESS 250MW (500MWh)': 2}
def duration(name):
    for k, v in DUR_OVERRIDE.items():
        if name.strip() == k: return v
    m = re.search(r'([\d,.]+)\s*(GW|MW)\s*/\s*([\d,.]+)\s*(GWh|MWh)', name.replace('\n', ' '), re.I)
    if not m: return None
    mw = float(m.group(1).replace(',', '')) * (1000 if m.group(2).upper() == 'GW' else 1)
    mwh = float(m.group(3).replace(',', '')) * (1000 if m.group(4).upper() == 'GWH' else 1)
    return mwh / mw
def tariff_lakh(v):
    if isinstance(v, (int, float)): return float(v) if v < 10 else None   # already Rs. lakh/MW/month
    s = str(v)
    if 'mn' in s.lower(): return None                                      # pre-2024 annual structure
    m = re.search(r'([\d,]{5,})', s)
    return int(m.group(1).replace(',', '')) / 1e5 if m else None

recs = []
for r in rows[1:]:
    if r[ix['Complex Type']] != 'Standalone ESS' or r[ix['Won/Lost']] != 'Won': continue
    ad = r[ix['Award Date']]
    if not isinstance(ad, dt.datetime) or ad < dt.datetime(2024, 1, 1): continue
    name = str(r[ix['Bidding Scheme']]).replace('\n', ' ')
    d, t, mw = duration(name), tariff_lakh(r[ix['Tariff (INR/Kwh)']]), r[ix['Capacity Awarded']]
    if d is None or abs(d - 2) > 0.01 or t is None or not mw: continue
    recs.append((ad.date().replace(day=15), name, mw, t))

# capacity-weighted tariff per tender
agg = {}
for ad, name, mw, t in recs:
    a = agg.setdefault((ad, name), [0, 0, 9e9, 0]); a[0] += mw; a[1] += mw * t; a[2] = min(a[2], t); a[3] = max(a[3], t)
with open(f'{out}/bess_2h_tariffs.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['award_month', 'tender', 'mw_awarded', 'wtd_tariff_lakh', 'min_lakh', 'max_lakh'])
    for (ad, name), (mw, s, lo, hi) in sorted(agg.items()):
        w.writerow([ad.isoformat(), name, mw, round(s / mw, 3), round(lo, 3), round(hi, 3)])
print(len(px), 'lithium days;', len(recs), 'bids;', len(agg), 'tenders')
