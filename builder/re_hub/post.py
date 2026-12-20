import sys, json, re, csv, datetime as dt
from collections import defaultdict

rows_json, out_csv, out_sum = sys.argv[1:4]
AS_ON = '2026-09-30'
REPORT = 'CEA RPM Division - Quarterly Report on Under-construction Renewable Energy Projects, September-2026 (main table: Under-construction RE Capacity All across the Country incl. CPSUs under MoP and SECI under MNRE)'
URL = 'https://cea.nic.in/api/dashboardReports/download-pdf/en/c922e4eb-d555-4056-afe0-a8ca82278141'
PRINTED = {'awarded': 159345.1, 'commissioned': 14412.03, 'uc': 140529.2}
PRINTED_TYPE = {'Solar': 86920.367, 'Wind': 28864.1, 'Hybrid': 24744.685, 'Total': 140529.152}

STATES = ['Andhra Pradesh', 'Arunachal Pradesh', 'Assam', 'Bihar', 'Chhattisgarh', 'Delhi', 'Goa', 'Gujarat',
          'Haryana', 'Himachal Pradesh', 'Jharkhand', 'Karnataka', 'Kerala', 'Madhya Pradesh', 'Maharashtra',
          'Odisha', 'Punjab', 'Rajasthan', 'Tamil Nadu', 'Telangana', 'Uttar Pradesh', 'Uttarakhand', 'West Bengal',
          'Ladakh', 'Jammu']
ABBR = {r'\bAP\b': 'Andhra Pradesh', r'\bMP\b': 'Madhya Pradesh', r'\bGJ\b': 'Gujarat', r'\bU\.?P\.?\b': 'Uttar Pradesh',
        r'\bTN\b': 'Tamil Nadu', r'Gujrat': 'Gujarat', r'Chattisgarh|chhattisgarh': 'Chhattisgarh', r'Orissa': 'Odisha',
        r'Karnatka': 'Karnataka', r'Rajsthan': 'Rajasthan', r'Maharastra': 'Maharashtra',
        r'\bRJ\b|Rajansthan|Rajashtan|Rajathan|Bikaner|Barmer|Jodhpur|Merta|Nagaur|Phalodi|Jaisalmer|Pushad|Sitaram Ki Dhani|Pratapgarh': 'Rajasthan',
        r'\bMH\b|Mahrashtra|Maharshtra|Solapur|Dhule': 'Maharashtra', r'\bKN\b|\bKn\b|\bKA\b|Bellary|Pavagada|Bijapur|Kalaburagi': 'Karnataka',
        r'\bJH\b': 'Jharkhand', r'\bWB\b': 'West Bengal', r'Tamilnadu|Karur': 'Tamil Nadu', r'Lakadia|Khavda': 'Gujarat',
        r'Kurnool': 'Andhra Pradesh', r'Mandsaur': 'Madhya Pradesh'}
MON = {m: i + 1 for i, m in enumerate(['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'])}
MON['sept'] = 9


def clean(s):
    return re.sub(r'\s+', ' ', (s or '').replace('\n', ' ')).strip()


def states_of(loc):
    l = loc.replace('\n', ' ')
    found = []
    for s in STATES:
        if re.search(r'\b' + s + r'\b', l, re.I):
            found.append(s)
    for pat, s in ABBR.items():
        if re.search(pat, l) and s not in found:
            found.append(s)
    return found


def eom(y, m):
    n = dt.date(y + (m == 12), m % 12 + 1, 1)
    return n - dt.timedelta(days=1)


def dates_in(s):
    s = s.replace('\n', ' ').replace('’', "'").replace('‘', "'")
    out = []
    s = re.sub(r'(\d)\s+([-./])\s*(\d)', r'\1\2\3', s)
    for m in re.finditer(r'(\d{1,2})[-./](\d{1,2})[-./](\d{2,4})', s):
        d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        y += 2000 if y < 100 else 0
        if 1 <= mo <= 12:
            d = min(d, eom(y, mo).day)
            out.append((m.start(), dt.date(y, mo, d)))
    for m in re.finditer(r'(?:(\d{1,2})[- ])?([A-Za-z]{3,4})[a-z]*[\s\-\'.,]*(\d{2,4})\b', s):
        mn = m.group(2).lower()
        if mn not in MON:
            continue
        y = int(m.group(3)); y += 2000 if y < 100 else 0
        if not 2015 <= y <= 2040:
            continue
        mo = MON[mn]
        d = int(m.group(1)) if m.group(1) else eom(y, mo).day
        d = min(d, eom(y, mo).day)
        if not any(abs(p - m.start()) < 3 for p, _ in out):
            out.append((m.start(), dt.date(y, mo, d)))
    # multi-line split dates like '31-07-\n2026' handled by replace above ('31-07- 2026')
    for m in re.finditer(r'(\d{1,2})-(\d{1,2})-\s+(\d{4})', s):
        out.append((m.start(), dt.date(int(m.group(3)), int(m.group(2)), min(int(m.group(1)), eom(int(m.group(3)), int(m.group(2))).day))))
    out.sort()
    return [d for _, d in out]


def fy(d):
    return d.year + 1 if d.month >= 4 else d.year


def bucket(d):
    if d is None:
        return 'No date / under development'
    if d <= dt.date(2026, 9, 30):
        return 'Date on/before 30-Sep-26 (overdue as of report)'
    if d <= dt.date(2026, 11, 30):
        return 'FY27: Oct-Nov 2026'
    if d <= dt.date(2027, 3, 31):
        return 'FY27: Dec-26 to Mar-27'
    f = fy(d)
    return 'FY%d' % (f % 100) if f <= 2031 else 'FY32+'


AGENCIES = [('SECI', r'SECI|Manufactur'), ('NTPC', r'\bNTPC'), ('NHPC', r'NHPC'), ('SJVN', r'SJVN'), ('REMCL', r'REMCL'),
            ('NVVN', r'NVVN'), ('GUVNL', r'GUVNL'), ('MSEDCL', r'MSEDCL'), ('NPCL', r'\bNPCL'), ('DVC', r'\bDVC\b|Damodar'),
            ('Railways', r'Railway'), ('C&I', r'C&I|C & I|Captive|\bCPP\b'), ('Merchant', r'Merchant'), ('Exchange', r'Exchange'),
            ('Central ISTS tender (scheme name only)', r'ISTS')]


def offtake(a):
    hits = [n for n, pat in AGENCIES if re.search(pat, a, re.I)]
    if 'Central ISTS tender (scheme name only)' in hits and len(hits) > 1:
        hits.remove('Central ISTS tender (scheme name only)')
    return '; '.join(hits)


def num(s):
    s = clean(s).replace(',', '')
    return float(s) if re.fullmatch(r'\d+(\.\d+)?', s) else None


rows = json.load(open(rows_json))
# strip printed grand-total line glued to last row
last = rows[-1]
for c in ('awarded', 'commissioned', 'uc'):
    parts = last[c].split('\n')
    if len(parts) == 2:
        last[c] = parts[0]

out = []
for r in rows:
    proj_text = clean(r['agency'] + ' ' + r['spv'])
    t = clean(r['type']).capitalize()
    sub = []
    if re.search(r'FDRE', proj_text, re.I): sub.append('FDRE')
    if re.search(r'RTC|Round the clock', proj_text, re.I): sub.append('RTC')
    if re.search(r'BESS|storage|ESS\b', proj_text, re.I): sub.append('storage-linked')
    if re.search(r'Solar Park|UMREPP|RE Park', proj_text, re.I): sub.append('park')
    if re.search(r'floating', proj_text, re.I): sub.append('floating')
    uc = num(r['uc'])
    note = ''
    if uc is None and r['uc']:
        ms = re.findall(r'(\d+(?:\.\d+)?)\s*(?:Solar|Wind)', r['uc'])
        if ms:
            uc = sum(float(x) for x in ms)
            note = 'UC cell printed as "%s"; summed components' % clean(r['uc'])
        else:
            note = 'UC cell printed as "%s"' % clean(r['uc'])
    if uc is None and not r['uc']:
        note = 'UC capacity blank in report' + ('; awarded cell: "%s"' % clean(r['awarded']) if r['awarded'] and num(r['awarded']) is None else '')
    ad = dates_in(r['acod'])
    if not ad and clean(r['acod']):
        note = (note + '; ' if note else '') + 'Anticipated COD cell: ' + clean(r['acod'])
    if not clean(r['acod']):
        note = (note + '; ' if note else '') + 'Anticipated COD blank in report'
    ad_final = max(ad) if ad else None
    st = states_of(r['location'])
    mwh = re.findall(r'(\d+(?:\.\d+)?)\s*MWh', proj_text, re.I)
    out.append({
        'as_on': AS_ON, 'report_name': REPORT, 'sl_no': r['sl'],
        'project': clean(r['agency']), 'developer': clean(r['spv']),
        'location': clean(r['location']), 'state': '; '.join(st),
        'type': t, 'subtype_flags': ';'.join(sub),
        'offtake_or_scheme': offtake(clean(r['agency'])),
        'awarded_MW_raw': clean(r['awarded']), 'awarded_MW': num(r['awarded']),
        'commissioned_so_far_MW': num(r['commissioned']) if r['commissioned'] else '',
        'commissioned_raw': clean(r['commissioned']),
        'capacity_MW': uc if uc is not None else '', 'uc_raw': clean(r['uc']),
        'storage_MWh': ';'.join(mwh),
        'scheduled_COD': clean(r['scod']), 'anticipated_COD': clean(r['acod']),
        'anticipated_COD_parsed_latest': ad_final.isoformat() if ad_final else '',
        'anticipated_COD_parsed_all': ';'.join(d.isoformat() for d in ad),
        'anticipated_bucket': bucket(ad_final),
        'anticipated_FY': ('FY%d' % (fy(ad_final) % 100)) if ad_final else '',
        'status_remarks': note,
        'source_url': URL, 'page': r['page'] if 'cont_page' not in r else '%s-%s' % (r['page'], r['cont_page']),
    })

cols = list(out[0].keys())
with open(out_csv, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    w.writerows(out)

# summary
def s(rows):
    return round(sum(x['capacity_MW'] for x in rows if x['capacity_MW'] != ''), 3)

lines = []
types = ['Solar', 'Wind', 'Hybrid']
lines.append(['section', 'key', 'Solar', 'Wind', 'Hybrid', 'Total', 'n_projects', 'note'])
for t in types + ['Total']:
    pass
by_t = {t: [x for x in out if x['type'] == t] for t in types}
lines.append(['A. UC MW by type (sum of project list)', 'All'] + [s(by_t[t]) for t in types] + [s(out), len(out), 'Sum of "Under Construction Capacity" column; blanks/"Applied" = 0'])
lines.append(['A. UC MW by type (CEA printed, preface/state summary)', 'All'] + [PRINTED_TYPE[t] for t in types] + [PRINTED_TYPE['Total'], '', 'Preface + state-wise summary table'])
lines.append(['A. CEA printed column totals at end of main table', 'All', '', '', '', PRINTED['uc'], '', 'Awarded %s / Commissioned %s / UC %s' % (PRINTED['awarded'], PRINTED['commissioned'], PRINTED['uc'])])
lines.append(['A. Sum of awarded MW (list)', 'All'] + [round(sum(x['awarded_MW'] or 0 for x in by_t[t]), 3) for t in types] + [round(sum(x['awarded_MW'] or 0 for x in out), 3), '', ''])
lines.append(['A. Sum of commissioned-so-far MW (list)', 'All'] + [round(sum(x['commissioned_so_far_MW'] or 0 for x in by_t[t]), 3) for t in types] + [round(sum(x['commissioned_so_far_MW'] or 0 for x in out), 3), '', ''])
order = ['Date on/before 30-Sep-26 (overdue as of report)', 'FY27: Oct-Nov 2026', 'FY27: Dec-26 to Mar-27', 'FY28', 'FY29', 'FY30', 'FY31', 'FY32+', 'No date / under development']
for b in order:
    rs = [x for x in out if x['anticipated_bucket'] == b]
    lines.append(['B. UC MW by anticipated COD bucket (latest date in cell)', b] + [s([x for x in rs if x['type'] == t]) for t in types] + [s(rs), len(rs), ''])
multi = [x for x in out if len(x['anticipated_COD_parsed_all'].split(';')) > 1]
lines.append(['C. Rows whose anticipated cell has >1 date (bucketed on latest)', 'count/MW', '', '', '', s(multi), len(multi), ''])
for flag in ['FDRE', 'RTC', 'storage-linked', 'park', 'floating']:
    rs = [x for x in out if flag in x['subtype_flags'].split(';')]
    lines.append(['D. Keyword flag in project/developer text (indicative only)', flag] + [s([x for x in rs if x['type'] == t]) for t in types] + [s(rs), len(rs), 'text match, not a CEA category'])
with open(out_sum, 'w', newline='') as f:
    csv.writer(f).writerows(lines)
for l in lines:
    print(l)
