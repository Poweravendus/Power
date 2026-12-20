"""Add RE_CEA_UC and RE_Hub sheets to India Power Sector DataBase v2 and point Renewables rows 109/141 (FY27-FY34) at RE_Hub.
User's standard format: Arial 9, row height 12, col width 8 (A = 2), gridlines off, #,##0_);(#,##0); inputs blue, notes grey '<<'."""
import sys, csv, re, datetime as dt
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad/patch')
from xlsxpatch import Book
from openpyxl.utils import get_column_letter as gl
SRC = '/tmp/claude-0/s/825975579187/scratchpad/patch/out_v2s3.xlsx'
OUT = '/tmp/claude-0/s/825975579187/scratchpad/patch/out_v2s5.xlsx'
CSV = '/tmp/claude-0/s/825975579187/scratchpad/re_uc_src/cea_re_uc_projects.csv'
b = Book(SRC)
NUM = '#,##0_);(#,##0)'; PCT = '0%'; DATE = 'mmm-yy'
st = dict(
    t=b.style(bold=True, size=9), src=b.style(italic=True, color='7F7F7F'), note=b.style(italic=True, color='7F7F7F'),
    hdr=b.style(bold=True, bottom=True, halign='right'), hdrl=b.style(bold=True, bottom=True), blk=b.style(bold=True),
    lab=b.style(), labi=b.style(italic=True), num=b.style(fmt=NUM), inp=b.style(color='0000FF', fmt=NUM), inpp=b.style(color='0000FF', fmt=PCT),
    inpt=b.style(color='0000FF'), pct=b.style(fmt=PCT), numb=b.style(bold=True, fmt=NUM), txt=b.style(), dte=b.style(fmt=DATE),
    code=b.style(color='7F7F7F', halign='right'), chk=b.style(italic=True, fmt=NUM, color='7F7F7F'))
S = lambda sh, ref, v, s: b.set_cell(sh, ref, string=v, style=st[s])
V = lambda sh, ref, v, s: b.set_cell(sh, ref, value=v, style=st[s])
F = lambda sh, ref, f, s: b.set_cell(sh, ref, formula=f.lstrip('='), style=st[s])

# ---------------- RE_CEA_UC ----------------
U = 'RE_CEA_UC'
w = {gl(i): 8 for i in range(1, 19)}; w.update({'A': 2, 'C': 18, 'D': 22, 'E': 18, 'F': 12, 'K': 10, 'L': 14})
b.add_sheet(U, widths=w, gridlines=False, freeze='C6')
S(U, 'B1', 'CEA – Under-construction RE projects (utility-scale solar, wind, hybrid), project-wise', 't')
S(U, 'B2', "Source: CEA RPM Division, Quarterly Report on Under-construction RE Projects, Sep-2026 (as on 30-Sep-2026); Avendus Spark Research", 'src')
S(U, 'B3', '<< Paste the next CEA edition over B6:M605 each quarter (same columns). O = C&I/merchant/captive flag (owned by the C&I Database, so excluded here). Rooftop and off-grid are not in this list', 'note')
hd = ['Sl', 'Agency / scheme', 'Developer / SPV', 'Location', 'State', 'Type', 'Awarded', 'Commissioned', 'Under constr.', 'Sched. COD', 'Antic. COD (as printed)',
      'Antic. date', 'FY due', 'C&I flag', 'Include', 'Solar-eq.', 'Wind-eq.']
for j, h in enumerate(hd):
    S(U, f'{gl(2+j)}5', h, 'hdr' if j >= 6 and j not in (8, 9, 12) else 'hdrl')
pat = re.compile(r'C&I|C & I|captive|merchant|exchange|open access|group captive|\bCPP\b', re.I)
rows = list(csv.DictReader(open(CSV)))
r0 = 6
for i, x in enumerate(rows):
    r = r0 + i
    num = lambda k: float(x[k]) if x[k] not in ('', None) else None
    V(U, f'B{r}', int(x['sl_no']), 'num')
    S(U, f'C{r}', (x['project'] or '')[:60], 'txt'); S(U, f'D{r}', (x['developer'] or '')[:60], 'txt')
    S(U, f'E{r}', (x['location'] or '').replace('\n', ' ')[:60], 'txt'); S(U, f'F{r}', x['state'] or '', 'txt'); S(U, f'G{r}', x['type'], 'txt')
    for col, k in (('H', 'awarded_MW'), ('I', 'commissioned_so_far_MW'), ('J', 'capacity_MW')):
        v = num(k)
        if v is not None: V(U, f'{col}{r}', v, 'num')
    S(U, f'K{r}', ('' if set((x['scheduled_COD'] or '').strip())<={'#'} else x['scheduled_COD'])[:30], 'txt'); S(U, f'L{r}', (x['anticipated_COD'] or '')[:40], 'txt')
    if x['anticipated_COD_parsed_latest']:
        d = dt.datetime.strptime(x['anticipated_COD_parsed_latest'], '%Y-%m-%d')
        V(U, f'M{r}', (d - dt.datetime(1899, 12, 30)).days, 'dte')
    F(U, f'N{r}', f'=IF(M{r}="","No date",IF(M{r}<=DATE(2027,3,31),"FY27","FY"&TEXT(MOD(YEAR(M{r})+IF(MONTH(M{r})>3,1,0),100),"00")))', 'code')
    if pat.search(' '.join([x['project'], x['developer'], x['offtake_or_scheme'], x['status_remarks']])):
        S(U, f'O{r}', 'Y', 'inpt')
    F(U, f'P{r}', f'=IF(O{r}="Y",0,1)', 'num')
    F(U, f'Q{r}', f'=N(J{r})*P{r}*IF(G{r}="Solar",1,IF(G{r}="Hybrid",RE_Hub!$F$29,0))', 'num')
    F(U, f'R{r}', f'=N(J{r})*P{r}*IF(G{r}="Wind",1,IF(G{r}="Hybrid",1-RE_Hub!$F$29,0))', 'num')
rl = r0 + len(rows) - 1; rt = rl + 2
S(U, f'B{rt}', 'Total (sum of list)', 'blk')
for c in 'HIJQR': F(U, f'{c}{rt}', f'=SUM({c}{r0}:{c}{rl})', 'numb')
S(U, f'B{rt+1}', 'CEA printed total (under construction)', 'labi'); V(U, f'J{rt+1}', 140529.152, 'inp')
S(U, f'B{rt+2}', '<< List exceeds CEA total by 2,160 MW: sl 232 (UC printed as "100 Solar / 545 Wind", summed here) and three solar-park rows marked "Under development" (sl 526, 527, 531)', 'note')
S(U, f'B{rt+3}', '<< 32 Tata Power / TP Saurya rows print "Applied" instead of MW and count as zero; dates: where a row gives several dates by tranche, the latest is used', 'note')

# ---------------- RE_Hub ----------------
H = 'RE_Hub'
w = {gl(i): 8 for i in range(1, 16)}; w.update({'A': 2, 'B': 44, 'C': 8})
b.add_sheet(H, widths=w, gridlines=False, freeze='D6')
S(H, 'B1', 'RE Hub – solar and wind capacity additions, India (MW)', 't')
S(H, 'B2', 'Source: MNRE, CEA (Quarterly Report on Under-construction RE Projects, Sep-26), C&I Database, award assumptions; Avendus Spark Research', 'src')
S(H, 'B3', '<< Blue = input, black = formula. Feeds Renewables rows 109 (utility solar) and 141 (total wind), which feed the Demand-Supply Model. Nothing flows back', 'note')
yrs = ['FY25A', 'FY26A', 'FY27E', 'FY28E', 'FY29E', 'FY30E', 'FY31E', 'FY32E', 'FY33E', 'FY34E']
cols = [gl(4 + i) for i in range(10)]   # D..M
for c, y in zip(cols, yrs):
    S(H, f'{c}5', y, 'hdr'); S(H, f'{c}6', y[:4], 'code')
S(H, 'B5', 'MW', 'hdrl'); S(H, 'C5', '', 'hdr')
FC = cols[2:]   # F..M = FY27..FY34
def row(r, label, s='lab'): S(H, f'B{r}', label, s)
# A. Actuals
row(8, 'A. Actuals (MNRE)', 'blk')
row(9, 'Solar – cumulative, end of year'); V(H, 'D9', 105646, 'inp'); V(H, 'E9', 150261, 'inp')
row(10, 'Solar – added in year'); V(H, 'D10', 23833, 'inp'); F(H, 'E10', '=E9-D9', 'num')
row(11, 'Wind – cumulative, end of year'); V(H, 'D11', 50038, 'inp'); V(H, 'E11', 56095, 'inp')
row(12, 'Wind – added in year'); V(H, 'D12', 4151, 'inp'); F(H, 'E12', '=E11-D11', 'num')
row(13, 'Solar – cumulative, end-Nov of the year'); V(H, 'E13', 132848, 'inp'); V(H, 'F13', 180537, 'inp')
row(14, 'Wind – cumulative, end-Nov of the year'); V(H, 'E14', 53986, 'inp'); V(H, 'F14', 59769, 'inp')
row(15, 'Solar – share of year added in Dec–Mar'); F(H, 'E15', '=(E9-E13)/E10', 'pct')
row(16, 'Wind – share of year added in Dec–Mar'); F(H, 'E16', '=(E11-E14)/E12', 'pct')
row(17, 'Solar – FY27E total (Apr–Nov actual, FY26 seasonality)'); F(H, 'F17', '=(F13-E9)/(1-E15)', 'num')
row(18, 'Wind – FY27E total (Apr–Nov actual, FY26 seasonality)'); F(H, 'F18', '=(F14-E11)/(1-E16)', 'num')
# B. Non-utility segments
row(20, 'B. Non-utility segments (MW added)', 'blk')
row(21, 'C&I solar, incl. C&I rooftop (C&I Database, Captive row 46)')
row(22, '  of which C&I rooftop')
row(23, 'Rooftop – PM Surya Ghar (households)')
row(24, 'KUSUM / off-grid')
row(25, 'C&I wind (C&I Database, Captive row 47)')
seg = {21: [14400, 12000, 12000, 12000, 12000, 12000, 12000, 12000], 22: [4400, 2000, 2000, 2000, 2000, 2000, 2000, 2000],
       23: [14800, 10000, 7500, 5000, 5000, 5000, 5000, 5000], 24: [6000, 5000, 4000, 3000, 2000, 2000, 2000, 2000], 25: [2000] * 8}
for r, vals in seg.items():
    for c, v in zip(FC, vals): V(H, f'{c}{r}', v, 'inp')
V(H, 'E21', 15224, 'inp'); V(H, 'E22', 1990, 'inp'); V(H, 'E23', 6720, 'inp'); V(H, 'E24', 7670, 'inp'); V(H, 'E25', 4500, 'inp')
S(H, 'N22', '<< FY27: rooftop +12.8 GW Apr–Nov (MNRE), full year at same pace = 19.2 GW, split 77% PM Surya Ghar / 23% C&I (FY26). FY28+ as in Demand-Supply Model', 'note')
S(H, 'N23', '<< FY28 10 GW, FY29 7.5 GW, then 5 GW (assumption, 20-Dec-26): Apr-Nov 2026 rooftop run-rate ~19 GW/yr, PM Surya Ghar scheme period ends Mar-27', 'note')
S(H, 'N24', '<< FY28-FY32 as in Demand-Supply Model; FY33-34 held at FY32 level (blank before)', 'note')
S(H, 'N43', '<< Wind 20% flat (assumption, 20-Dec-26): FY27 shows ~20% of CEA-due wind getting built; at 30% wind ran at 12-14 GW/yr vs record ~6 GW', 'note')
# C. Utility pipeline
row(27, 'C. Utility pipeline – CEA under-construction list, excl. C&I (MW due)', 'blk')
row(28, 'No-date projects assumed due in'); S(H, 'F28', 'FY29', 'inpt')
row(29, 'Hybrid – solar share of capacity'); V(H, 'F29', 0.6, 'inpp')
row(30, 'Solar-equivalent due (FY27 incl. overdue)')
row(31, 'Wind-equivalent due (FY27 incl. overdue)')
for c in FC:
    F(H, f'{c}30', f"=SUMIFS(RE_CEA_UC!$Q:$Q,RE_CEA_UC!$N:$N,{c}$6)+IF({c}$6=$F$28,SUMIFS(RE_CEA_UC!$Q:$Q,RE_CEA_UC!$N:$N,\"No date\"),0)", 'num')
    F(H, f'{c}31', f"=SUMIFS(RE_CEA_UC!$R:$R,RE_CEA_UC!$N:$N,{c}$6)+IF({c}$6=$F$28,SUMIFS(RE_CEA_UC!$R:$R,RE_CEA_UC!$N:$N,\"No date\"),0)", 'num')
S(H, 'N30', '<< Due beyond FY34 is not in the horizon', 'note')
# D. New awards
row(33, 'D. New awards, not yet under construction (MW, year awarded)', 'blk')
row(34, 'Solar (standalone)'); row(35, 'Hybrid'); row(36, 'Wind')
aw = {34: [0, 0, 0, 0, 0, 0, 0, 0], 35: [15000, 20000, 25000, 30000, 20000, 15000, 0, 0], 36: [2000, 2500, 3000, 2500, 2000, 1500, 0, 0]}
for r, vals in aw.items():
    for c, v in zip(FC, vals): V(H, f'{c}{r}', v, 'inp')
S(H, 'N35', '<< Award assumptions from Renewables_Master (award&execution, FY27E-FY32E). Awards up to FY26 are already in the CEA list', 'note')
row(37, 'Award to construction lag (years)'); V(H, 'F37', 2, 'inp')
row(38, 'Solar-equivalent entering pipeline')
row(39, 'Wind-equivalent entering pipeline')
for c in FC:
    F(H, f'{c}38', f'=IFERROR(N(OFFSET({c}34,0,-$F$37))+N(OFFSET({c}35,0,-$F$37))*$F$29,0)', 'num')
    F(H, f'{c}39', f'=IFERROR(N(OFFSET({c}36,0,-$F$37))+N(OFFSET({c}35,0,-$F$37))*(1-$F$29),0)', 'num')
# E. Build engine
row(41, 'E. Build engine – utility-scale (excl. C&I, rooftop, KUSUM)', 'blk')
row(42, 'Conversion rate – solar (share of available built in year)')
row(43, 'Conversion rate – wind')
for c, v in zip(FC, [0.35, 0.40, 0.45, 0.50, 0.50, 0.50, 0.50, 0.50]): V(H, f'{c}42', v, 'inpp')
for c, v in zip(FC, [0.20, 0.20, 0.20, 0.20, 0.20, 0.20, 0.20, 0.20]): V(H, f'{c}43', v, 'inpp')
S(H, 'N42', '<< FY27 = Oct-Mar build on the Sep-26 list. Measured: of 16.7 GW CEA expected by Sep-26 (Jun-26 edition), ~6 GW was built (~35-40%)', 'note')
for base, due, ent, rate, lab in ((45, 30, 38, 42, 'Solar'), (51, 31, 39, 43, 'Wind')):
    row(base, f'{lab} – carried in from earlier years', 'lab'); row(base + 1, f'{lab} – available to build'); row(base + 2, f'{lab} – built'); row(base + 3, f'{lab} – carried forward')
    for i, c in enumerate(FC):
        p = FC[i - 1] if i else None
        F(H, f'{c}{base}', f'={p}{base+3}' if p else '=0', 'num')
        F(H, f'{c}{base+1}', f'={c}{base}+{c}{due}+{c}{ent}', 'num')
        F(H, f'{c}{base+2}', f'={c}{base+1}*{c}{rate}', 'numb')
        F(H, f'{c}{base+3}', f'={c}{base+1}-{c}{base+2}', 'num')
S(H, 'N47', '<< FY27 column is the Oct-Mar build on the Sep-26 list (memo); FY27 output below is anchored to MNRE actuals', 'note')
# F. Output
row(56, 'F. Output – additions (MW)', 'blk')
row(57, 'Total solar', 'blk'); row(58, '  Utility-scale (to Renewables row 109)'); row(59, '  C&I (ground-mount + rooftop)'); row(60, '  Rooftop – PM Surya Ghar'); row(61, '  KUSUM / off-grid')
row(62, 'Total wind (to Renewables row 141)', 'blk'); row(63, '  Utility-scale'); row(64, '  C&I')
for c in ('D', 'E'):
    F(H, f'{c}57', f'={c}10', 'numb'); F(H, f'{c}62', f'={c}12', 'numb')
for c in FC:
    if c == 'F':
        F(H, 'F57', '=F17', 'numb'); F(H, 'F58', '=F57-F59-F60-F61', 'num')
        F(H, 'F62', '=F18', 'numb'); F(H, 'F63', '=F62-F64', 'num')
    else:
        F(H, f'{c}57', f'=SUM({c}58:{c}61)', 'numb'); F(H, f'{c}58', f'={c}47', 'num')
        F(H, f'{c}62', f'=SUM({c}63:{c}64)', 'numb'); F(H, f'{c}63', f'={c}53', 'num')
    F(H, f'{c}59', f'={c}21', 'num'); F(H, f'{c}60', f'={c}23', 'num'); F(H, f'{c}61', f'={c}24', 'num'); F(H, f'{c}64', f'={c}25', 'num')
S(H, 'N58', '<< FY27 utility = total less other segments (actual-anchored); FY28+ from build engine', 'note')
# G. Checks
row(66, 'G. Checks', 'blk')
row(67, 'FY27 Apr–Nov solar added, MNRE'); F(H, 'F67', '=F13-E9', 'chk')
row(68, 'FY27 Oct–Mar utility solar implied by engine (memo)'); F(H, 'F68', '=F47', 'chk')
row(69, 'CEA list: sum vs printed total (difference, MW)'); F(H, 'F69', f'=RE_CEA_UC!J{rt}-RE_CEA_UC!J{rt+1}', 'chk')

# ---------------- Renewables rows 109 / 141 -> RE_Hub ----------------
R = 'Renewables'
log = []
dbc = ['AD', 'AE', 'AF', 'AG', 'AH', 'AI', 'AJ', 'AK']
for dc, hc in zip(dbc, FC):
    for rr, hr in ((109, 58), (141, 62)):
        old = b.get_cell(R, f'{dc}{rr}'); of = old.find('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}f') if old is not None else None
        log.append((R, f'{dc}{rr}', (of.text if of is not None else ''), f'=RE_Hub!{hc}{hr}'))
        st_old = int(old.get('s')) if old is not None and old.get('s') else None
        b.set_cell(R, f'{dc}{rr}', formula=f'RE_Hub!{hc}{hr}', style=st_old)
S(R, 'AM109', '<< FY27-FY34 from RE_Hub (CEA list + build engine); old award-lag rows above kept for reference', 'note')
S(R, 'AM141', '<< FY27-FY34 from RE_Hub (total wind incl. C&I)', 'note')
CL = 'RE_Change_Log'
b.add_sheet(CL, widths={'A': 2, 'B': 5, 'C': 14, 'D': 14, 'E': 30, 'F': 22, 'G': 90}, gridlines=False)
S(CL, 'B1', 'Change log – RE hub build in India Power Sector DataBase (copy), 20-Dec-2026', 't')
for j, x in enumerate(['#', 'Sheet', 'Cell / range', 'Old', 'New', 'Why']): S(CL, f'{gl(2+j)}3', x, 'hdrl')
items = [('RE_CEA_UC', 'new sheet', '-', 'CEA UC RE list, 600 projects', 'CEA Quarterly Report on Under-construction RE Projects, Sep-26; paste each new edition over B6:M605'),
         ('RE_Hub', 'new sheet', '-', 'Blocks A-G', 'Single RE hub: MNRE actuals, non-utility segments, CEA pipeline, new awards, build engine, output, checks'),
         ('RE_Hub', 'F42:M43', '-', 'Solar 35/40/45/50%; wind 20%', 'Conversion rates: solar measured ~35-40% (Jun-26 vs Sep-26 CEA editions); wind 20% = FY27 observed (assumption, 20-Dec-26)'),
         ('RE_Hub', 'F23:M23', '-', '14.8/10/7.5/5 GW', 'PM Surya Ghar: FY27 from MNRE run-rate; FY28-29 taper (assumption); FY33-34 held at FY32'),
         ('RE_Hub', 'F34:M36', '-', 'Renewables_Master award assumptions', 'Hybrid 15-30 GW/yr and wind 1.5-3 GW/yr FY27-FY32 (user assumptions carried over); enter pipeline after 2-year lag')]
for (sh, cell, old, new, why) in items: pass
r = 4
for i, (sh, cell, old, new, why) in enumerate(items, start=1):
    for j, x in enumerate([str(i), sh, cell, old, new, why]): S(CL, f'{gl(2+j)}{r}', x, 'lab')
    r += 1
for (sh, cell, old, new) in log:
    for j, x in enumerate([str(r - 3), sh, cell, old or '(blank)', new, 'FY27-FY34 now read RE_Hub (utility solar row 58 / total wind row 62); old award-lag rows kept above for reference']): S(CL, f'{gl(2+j)}{r}', x, 'lab')
    r += 1
b.save(OUT)
import json; json.dump(log, open('/tmp/claude-0/s/825975579187/scratchpad/re_hub/db_log.json', 'w'), indent=1)
print('saved', OUT, 'CEA rows', len(rows), 'total row', rt)
