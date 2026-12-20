"""Developer-level coal/gas PLF from the user's plant-wise sheets: PLF = sum(gen MU)*1000 / sum(cap MW x hours), plant-month pairs with valid data only."""
import openpyxl, datetime, calendar, json, collections
WBP = '/tmp/claude-0/s/825975579187/scratchpad/db/India_Power_Sector_DataBase.xlsx'
wb = openpyxl.load_workbook(WBP, data_only=True, read_only=True)
def load(name):
    rows = list(wb[name].iter_rows(values_only=True))
    hdr = rows[2]
    mcols = [(j, v) for j, v in enumerate(hdr) if isinstance(v, (datetime.date, datetime.datetime))]
    return rows, mcols
def label(r): return next((str(v).strip() for v in r[:4] if isinstance(v, str) and v.strip()), None)
def num(v): return float(v) if isinstance(v, (int, float)) else None
def block(rows, mcols, r0, r1):
    out = collections.OrderedDict(); grp = None; groups = {}
    for i in range(r0 - 1, r1):
        r = rows[i]; lab = label(r)
        if not lab: continue
        vals = {v.strftime('%Y-%m'): num(r[j]) for j, v in mcols}
        has = any(x for x in vals.values())
        if lab.lower().startswith('total') or 'check' in lab.lower(): continue
        if not has and i < r1 - 1:
            grp = lab; continue
        if lab in out: lab = f'{lab} #{i+1}'
        out[lab] = vals; groups[lab] = grp
    return out, groups
res = {}
# ---- private
rows, mc = load('Private plant-wise monthly')
gen, grp = block(rows, mc, 4, 63); cap, _ = block(rows, mc, 65, 125)
# ---- central
rows2, mc2 = load('Central plant-wise monthly')
cgen, cgrp = block(rows2, mc2, 4, 86); ccap, _ = block(rows2, mc2, 93, 180)
def fix_central_group(name, g):
    return g
json.dump({'private': {'gen': gen, 'cap': cap, 'grp': grp}, 'central': {'gen': cgen, 'cap': ccap, 'grp': cgrp}},
          open('/tmp/claude-0/s/825975579187/scratchpad/s3data/own/plantwise.json', 'w'))
print('private plants gen', len(gen), 'cap', len(cap)); print('groups', collections.Counter(grp.values()))
print('missing cap', [k for k in gen if k not in cap][:20])
print('central gen', len(cgen), 'cap', len(ccap)); print('cgroups', collections.Counter(cgrp.values()))
print('central missing cap', [k for k in cgen if k not in ccap][:30])
