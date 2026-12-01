"""Rebuild data/projects_base.json: one record per winning storage-linked award.
Row data (segment, tender, state, MW, storage, tariff, FY) come from a pre-fill workbook's Projects sheet (v4, Nov-26);
bidder / group / source row come from Renewable_All_Bids_Master (same filter and stable sort as the original builder).
usage: python3 -I tools/extract_base.py <pre-fill workbook.xlsx> source/Renewable_All_Bids_Master.xlsx data/projects_base.json"""
import sys, json, openpyxl
SEG = {'Standalone ESS': 'Standalone BESS', 'Solar + ESS': 'Solar + ESS', 'Hybrid + ESS': 'Hybrid + ESS', 'FDRE': 'FDRE', 'RTC': 'RTC', 'Peak Power Supply': 'Peak power'}
SEG_ORDER = ['Standalone BESS', 'Solar + ESS', 'Hybrid + ESS', 'FDRE', 'Peak power', 'RTC']
wbk, master, out = sys.argv[1:4]
rows = list(openpyxl.load_workbook(master, read_only=True, data_only=True)['ALL Schemes-Final'].iter_rows(min_row=3, values_only=True))
won = []
for i, r in enumerate(rows, start=3):
    if r[8] not in SEG or not r[2]: continue
    name = ' '.join(str(r[2]).split())
    if 'Pumped Hydro' in name: continue
    mw = r[6] if isinstance(r[6], (int, float)) else None
    if r[19] != 'Won' or not mw or mw <= 0: continue
    won.append(dict(award=(r[14].strftime('%Y-%m-%d') if hasattr(r[14], 'strftime') else None), src_row=i, scheme=name, seg=SEG[r[8]], bidder=(str(r[3]).strip() if r[3] else None), group=r[5], mw=mw, fy=(r[24] if isinstance(r[24], int) else None)))
won.sort(key=lambda x: (SEG_ORDER.index(x['seg']), -(x['fy'] or 0), x['scheme'], -(x['mw'] or 0)))
wv = openpyxl.load_workbook(wbk, data_only=True)['Projects']; wf = openpyxl.load_workbook(wbk)['Projects']
recs = []
for k, x in enumerate(won):
    r = 5 + k; v = [c.value for c in wv[r]]; f = [c.value for c in wf[r]]
    assert v[2] == x['scheme'] and abs((v[5] or 0) - x['mw']) < 1e-6 and v[1] == x['seg'], (r, v[1:6], x)
    est = None
    if isinstance(f[7], str) and f[7].startswith('='): est = 'h_guvnl' if '$D$8' in f[7] else 'h_est'
    recs.append(dict(award=x['award'], seg=v[1], scheme=v[2], state=v[3], dev=v[4], bidder=x['bidder'], group=x['group'], src_row=x['src_row'], cmw=v[5],
                     smw=(None if isinstance(f[6], str) else f[6]), smwh=(None if est else f[7]), est=est, tariff=v[9], fy_loa=v[13], scod_fy=v[14]))
json.dump(recs, open(out, 'w'), indent=0, default=str)
print('records', len(recs))
