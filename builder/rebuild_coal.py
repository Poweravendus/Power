"""Rebuild the coal unit list (UC sheet) per user-approved 2d changes (20-Dec-26).
Reads the phase-1 file with openpyxl (formulas expanded), rewrites rows 68-169 explicitly
(no shared formulas inside the block), updates the sector sum ranges. Returns change-log rows."""
import openpyxl, datetime as dt
from openpyxl.formula.translate import Translator
from openpyxl.utils import get_column_letter as gl
U = 'Under Construction Power Plants'
D = dt.datetime
def ser(d): return (d - D(1899, 12, 30)).days
def me(y, m):  # month-end
    n = D(y + (m == 12), m % 12 + 1, 1); return n - dt.timedelta(days=1)
ST_UC = 'Under construction (CEA)'
# row -> overrides (applied on the source row before moving)
STATE = {**{r: 'Chhattisgarh' for r in (70, 71, 72, 89, 90, 92)}, 73: 'Uttar Pradesh', 74: 'Uttar Pradesh', 75: 'Odisha',
         76: 'Madhya Pradesh', 77: 'Madhya Pradesh', 78: 'Bihar', 79: 'Bihar', 80: 'Bihar', 83: 'Uttar Pradesh', 84: 'Uttar Pradesh',
         85: 'Uttar Pradesh', 86: 'Telangana', 87: 'Telangana', 88: 'Telangana', 91: 'Madhya Pradesh', 93: 'Bihar', 94: 'Odisha',
         95: 'Odisha', 96: 'Odisha', 104: 'Odisha', 105: 'Odisha', 106: 'Odisha', 107: 'Tamil Nadu', 110: 'West Bengal', 111: 'West Bengal',
         112: 'Jharkhand', 113: 'Jharkhand', 114: 'West Bengal', 103: 'Uttar Pradesh', 116: 'Tamil Nadu', 117: 'Tamil Nadu', 118: 'Tamil Nadu',
         119: 'Tamil Nadu', 132: 'Madhya Pradesh', 133: 'Madhya Pradesh', 134: 'Madhya Pradesh', 135: 'Madhya Pradesh', 138: 'Uttar Pradesh',
         139: 'Uttar Pradesh', 145: 'Assam', 146: 'Assam', 147: 'Assam', 148: 'Assam', 162: 'Madhya Pradesh', 163: 'Madhya Pradesh',
         167: 'West Bengal', 168: 'West Bengal', 169: 'Tamil Nadu'}
PLANT = {70: 'Lara STPP St-II', 71: 'Lara STPP St-II', 72: 'Sipat STPP St-III', 73: 'Singrauli STPP St-III', 74: 'Singrauli STPP St-III',
         75: 'Darlipalli STPP St-II', 76: 'Gadarwara STPP St-II', 77: 'Gadarwara STPP St-II', 83: 'Meja STPP St-II', 84: 'Meja STPP St-II',
         85: 'Meja STPP St-II', 86: 'Telangana STPP St-II', 87: 'Telangana STPP St-II', 88: 'Telangana STPP St-II', 89: 'Lara STPP St-III',
         90: 'Lara STPP St-III', 91: 'Jhabua St-II', 92: 'NSPCL Bhilai St-II', 93: 'BRBCL Nabinagar St-II', 94: 'Talcher-Kaniha St-III',
         95: 'Talcher St-IV', 96: 'Talcher-Kaniha St-III', 104: 'NLC Talabira TPP', 105: 'NLC Talabira TPP', 106: 'NLC Talabira TPP',
         107: 'Neyveli TPS-II 2nd Expansion', 110: 'Raghunathpur TPS Ph-II', 111: 'Raghunathpur TPS Ph-II', 112: 'Koderma TPS Ph-II',
         113: 'Koderma TPS Ph-II', 151: 'Korba Ph-II (ex-Lanco Amarkantak)', 152: 'Korba Ph-II (ex-Lanco Amarkantak)',
         164: 'Mahanadi (ex-KSK Akaltara)', 165: 'Mahanadi (ex-KSK Akaltara)', 166: 'Mahanadi (ex-KSK Akaltara)',
         162: 'Newzone India (MP)', 163: 'Newzone India (MP)', 167: 'Salboni USCTPP Ph-I', 168: 'Salboni USCTPP Ph-I'}
UNIT = {70: 'U-3', 71: 'U-4', 72: 'U-6', 73: 'U-8', 74: 'U-9', 75: 'U-3', 76: 'U-3', 77: 'U-4', 78: 'U-4', 79: 'U-5', 80: 'U-6',
        83: 'U-3', 84: 'U-4', 85: 'U-5', 86: 'U-3', 87: 'U-4', 88: 'U-5', 89: 'U-1', 90: 'U-2', 91: 'U-1', 92: 'U-1', 93: 'U-1',
        94: 'U-1', 95: 'U-1', 96: 'U-2', 104: 'U-1', 105: 'U-2', 106: 'U-3', 110: 'U-3', 111: 'U-4', 112: 'U-3', 113: 'U-4', 114: 'U-1',
        151: 'U-3', 152: 'U-4'}
ORIG = {68: (2026, 11), 69: (2027, 5), 70: (2027, 12), 71: (2028, 6), 72: (2029, 9), 73: (2029, 5), 74: (2030, 2), 75: (2031, 1),
        76: (2029, 9), 77: (2030, 3), 78: (2029, 7), 79: (2030, 1), 80: (2030, 7), 82: (2023, 1), 83: (2031, 6), 84: (2031, 3),
        85: (2032, 12), 86: (2031, 1), 87: (2031, 7), 88: (2032, 1), 104: (2028, 5), 105: (2028, 11), 106: (2029, 4), 110: (2028, 12),
        111: (2029, 4), 112: (2028, 8), 113: (2028, 12), 116: (2018, 1), 117: (2018, 3), 119: (2021, 3), 121: (2022, 10), 122: (2028, 12),
        123: (2029, 9), 124: (2029, 9), 125: (2029, 5), 126: (2029, 11), 127: (2029, 7), 128: (2030, 1), 129: (2030, 3), 130: (2030, 3),
        132: (2026, 11), 133: (2027, 5), 134: (2029, 8), 135: (2030, 2), 136: (2028, 1), 137: (2028, 7), 138: (2029, 3), 139: (2029, 9),
        140: (2028, 1), 141: (2028, 7), 142: (2029, 5), 143: (2029, 11), 144: (2031, 5), 145: (2030, 9), 146: (2031, 3), 147: (2031, 9),
        148: (2031, 12), 153: (2029, 8), 154: (2030, 2), 159: (2029, 6), 160: (2029, 12), 161: (2030, 6), 162: (2031, 7), 163: (2032, 1),
        167: (2030, 6), 168: (2030, 12)}
STATUS = {}
for r in (81, 103, 109, 118, 120, 169): STATUS[r] = 'Commissioned FY27'
for r in list(range(68, 81)) + [82] + list(range(83, 89)) + [104, 105, 106, 110, 111, 112, 113] + list(range(116, 118)) + [119, 121] + \
        list(range(122, 131)) + list(range(132, 149)) + [153, 154, 159, 160, 161, 162, 163, 167, 168]:
    STATUS[r] = ST_UC
STATUS.update({89: 'Awarded (main plant LNTP Jul-26)', 90: 'Awarded (main plant LNTP Jul-26)'})
for r in (91, 92, 93, 94, 95, 96): STATUS[r] = 'To be tendered H1 FY28 (NTPC)'
STATUS.update({107: 'Tender floated (NLC)', 114: 'Announced (DVC)'})
for r in (151, 152, 164, 165, 166): STATUS[r] = 'Insolvency-resolved, under revival'
for r in (149, 150, 155, 156, 157, 158): STATUS[r] = 'Locked-in (Adani), not in CEA list'

def rebuild(b, src_path):
    wb = openpyxl.load_workbook(src_path); ws = wb[U]
    def xs(ref):
        e = b.get_cell(U, ref); return int(e.get('s')) if e is not None and e.get('s') else None
    DATE_S = xs('L168')
    def cells(r):
        sty = {c: xs(f'{gl(c)}{r}') for c in range(1, 33)}
        for c in (10, 11, 12): sty[c] = DATE_S
        return {c: ws.cell(r, c).value for c in range(2, 33)}, sty
    raw = {r: cells(r) for r in range(68, 170)}
    # --- per-row value overrides on the source rows
    for r, v in STATE.items(): raw[r][0][3] = v
    for r, v in PLANT.items(): raw[r][0][5] = v
    for r, v in UNIT.items(): raw[r][0][7] = v
    for r, v in STATUS.items(): raw[r][0][9] = v
    for r, (y, m) in ORIG.items(): raw[r][0][10] = me(y, m)
    for r in range(68, 170):
        h = raw[r][0][8]
        if isinstance(h, str) and h.strip().replace('.', '').isdigit(): raw[r][0][8] = float(h) if '.' in h else int(h)
    # Talcher-Kaniha replaces Khurja (94) and Barauni-III (96)
    for r in (94, 96): raw[r][0][4] = 'NTPC'
    # NLC TPS-II: one 1,000 MW entry (NLC Q2 FY27: 1,000 MW, COD FY2030-31)
    raw[107][0].update({7: '1,000 MW', 8: 1000, 11: D(2031, 3, 15), 12: '=K107+30*12'})
    # Korba Ph-II (ex-Lanco): U1 grid-synced Oct-26; U2 company Q4 FY27 + 3 months
    raw[151][0].update({8: 660, 11: D(2026, 9, 30), 12: D(2026, 12, 31)})
    raw[152][0].update({8: 660, 11: D(2027, 3, 31), 12: D(2027, 6, 30)})
    # Raipur Ph-III replaces Kawai Ph-III (157-158)
    for r, u in ((157, 'U-5'), (158, 'U-6')):
        raw[r][0].update({3: 'Chhattisgarh', 5: 'Raipur Ext TPP Ph-III', 7: u, 9: 'Locked-in (Adani), EC in progress'})
    # new Anuppur Ph-II row (copy of 144's layout)
    anu = ({**raw[144][0]}, raw[144][1])
    anu[0].update({4: 'M B Power / APPPL', 5: 'Anuppur TPP Ph-II', 7: 'U-1', 8: 800, 9: ST_UC, 10: me(2031, 1), 11: me(2031, 1),
                   12: '=K{r}+30*12', 14: 'M B Power'})
    # new units (20-Dec-26): DVC-CIL Chandrapura, JSW Salboni Ph-II, Vedanta Sakti U-2
    def newrow(tmpl, upd):
        v = {c: (None if c in (10, 11) else raw[tmpl][0].get(c)) for c in range(2, 33)}
        v.update(upd); return (v, raw[tmpl][1])
    NEW = {
     'CH1': newrow(113, {3: 'Jharkhand', 4: 'DVC-CIL JV (DVCCIL)', 5: 'Chandrapura TPS (DVC-CIL)', 7: 'U-1', 8: 800, 9: 'Awarded (main plant LNTP Oct-26)', 12: D(2032, 4, 30), 13: 'NO', 14: 'DVC'}),
     'CH2': newrow(113, {3: 'Jharkhand', 4: 'DVC-CIL JV (DVCCIL)', 5: 'Chandrapura TPS (DVC-CIL)', 7: 'U-2', 8: 800, 9: 'Awarded (main plant LNTP Oct-26)', 12: D(2032, 10, 31), 13: 'NO', 14: 'DVC'}),
     'SB3': newrow(168, {5: 'Salboni USCTPP Ph-II', 7: 'U-3', 8: 800, 9: 'PPA signed Jan-26; TG ordered (JSW)', 12: D(2032, 1, 31)}),
     'SB4': newrow(168, {5: 'Salboni USCTPP Ph-II', 7: 'U-4', 8: 800, 9: 'PPA signed Jan-26; TG ordered (JSW)', 12: D(2032, 7, 31)}),
     'VS2': newrow(166, {3: 'Chhattisgarh', 4: 'Vedanta', 5: 'Sakti TPP (ex-Athena Singhitarai)', 7: 'U-2', 8: 600, 9: 'Insolvency-resolved, under commissioning', 12: D(2027, 6, 30), 14: 'Vedanta'}),
    }
    # --- target order
    central = list(range(68, 97)) + [103, 104, 105, 106, 107] + list(range(109, 115)) + ['CH1', 'CH2']      # drops 97-102 (Obra, Anpara, Patratu-II), 108 (merged)
    state = list(range(116, 131))
    private = list(range(132, 138)) + [157, 158] + list(range(138, 145)) + ['ANU'] + list(range(145, 157)) + list(range(159, 167)) + ['VS2', 167, 168, 'SB3', 'SB4', 169]
    layout = []; t = 68
    for blk in (central, state, private):
        for s in blk: layout.append((t, s)); t += 1
        layout.append((t, None)); t += 1   # blank separator
    first = {'c': 68, 's': 68 + len(central) + 1, 'p': 68 + len(central) + 1 + len(state) + 1}
    last = {'c': first['c'] + len(central) - 1, 's': first['s'] + len(state) - 1, 'p': first['p'] + len(private) - 1}
    tr = lambda f, src, dst: Translator(f, origin=f'A{src}').translate_formula(f'A{dst}') if src != dst else f
    log = []
    for tgt, src in layout:
        if tgt > 169 and src is None: break
        if src is None:
            for c in range(2, 33): b.clear_cell(U, f'{gl(c)}{tgt}')
            continue
        vals, sty = (anu if src == 'ANU' else NEW[src] if src in NEW else raw[src])
        srow = 144 if src == 'ANU' else {'CH1': 113, 'CH2': 113, 'SB3': 168, 'SB4': 168, 'VS2': 166}.get(src, src)
        for c in range(2, 33):
            v = vals.get(c); ref = f'{gl(c)}{tgt}'; s = sty.get(c)
            if v is None: b.clear_cell(U, ref); continue
            if isinstance(v, str) and v.startswith('='):
                f = v.replace('{r}', str(tgt)) if src == 'ANU' and '{r}' in v else tr(v, srow, tgt)
                b.set_cell(U, ref, formula=f[1:], style=s)
            elif isinstance(v, D): b.set_cell(U, ref, value=ser(v), style=s)
            elif isinstance(v, (int, float)): b.set_cell(U, ref, value=v, style=s)
            else: b.set_cell(U, ref, string=v, style=s)
    for tgt in range(t, 170):
        for c in range(2, 33): b.clear_cell(U, f'{gl(c)}{tgt}')
    # sums
    for c, y in zip('GHIJKLMN', ['Y', 'Z', 'AA', 'AB', 'AC', 'AD', 'AE', 'AF']):
        b.set_cell(U, f'{c}188', formula=f'SUM({y}{first["c"]}:{y}{last["p"]})')
        b.set_cell(U, f'{c}189', formula=f'SUM({y}{first["c"]}:{y}{last["c"]})')
        b.set_cell(U, f'{c}190', formula=f'SUM({y}{first["s"]}:{y}{last["s"]})')
        b.set_cell(U, f'{c}191', formula=f'SUM({y}{first["p"]}:{y}{last["p"]})')
    b.set_cell(U, 'H170', formula=f'SUM(H{first["c"]}:H{last["p"]})')
    hs = b.style(bold=True)
    for col, txt in (('B', 'Coal & lignite units (CEA Broad Status Oct-26; company filings Oct-26)'), ('I', 'Status (Dec-26)'),
                     ('J', 'Orig. CoD (CEA)'), ('K', 'Ant. CoD (CEA Oct-26)'), ('L', 'Our CoD')):
        b.set_cell(U, f'{col}67', string=txt, style=hs)
    A = 'User, 20-Dec-26'; Dt = '20-Dec-2026'
    def L(cell, old, new, why): log.append(dict(sheet=U, cell=cell, old=old, new=new, why=why, approved=A, date=Dt))
    L('Rows 97-100', 'Obra / Anpara-D JV 4x800 (On Hold), Mar-33', 'Removed', '2d. Marked On Hold in model; not in NTPC Q2 FY27 thermal pipeline or CEA lists')
    L('Rows 101-102', 'Patratu Ph-II 2x800, Apr-32', 'Removed', '2d. Not in NTPC Q2 FY27 pipeline (UC 17.32 GW + 4.8 GW to be tendered) or CEA lists')
    L('Rows 94, 96', 'Khurja 800, Barauni-III 800 (Dec-32)', 'Talcher-Kaniha St-III U-1/U-2 2x800 (Dec-32)', '2d. Khurja (THDC 2x660) is already commissioned (in FY26 base); no source for an 800 MW Khurja or Barauni-III unit. Talcher-Kaniha St-III 1,600 MW is in NTPC tender list for H1 FY28 (Q2 FY27 earnings call, 31-Oct-26)')
    L('Rows 107-108', 'NLC TPS-II 2nd Exp 2x660, May-31/Nov-31', '1x1,000 MW, K Mar-31, L =K+12 months (Mar-32, FY32)', '2d. NLC Q2 FY27 presentation: TPS-II 2nd Expansion 1,000 MW, expected COD FY2030-31; your 12-month buffer kept')
    L('Korba Ph-II rows', 'Apr-28 both units (FY29)', 'U-3 Dec-26 (FY27), U-4 Jun-27 (FY28)', '2d. Adani Q2 FY27 call (26-Oct-26): first 660 MW unit grid-synchronised, COD shortly; second unit Q4 FY27 (+3 months buffer). PPA 1,320 MW Uttarakhand LoA Oct-26')
    L('Kawai Ph-III rows', 'Kawai Ph-III 2x800, Jan-33', 'Raipur Ext Ph-III 2x800, Jan-33', '2d. Adani Q2 FY27 presentation: Kawai Ph-III no longer in locked-in list; Raipur Ph-III 1,600 MW added (EC in progress)')
    L(f'Row {[tg for tg, s in layout if s == "ANU"][0]}', '-', 'Anuppur TPP Ph-II U-1 800 MW, K Jan-31, L =K+12 months', '2d. In CEA Broad Status Oct-26 UC list (M B Power / APPPL; PPA 800 MW MPPMCL 27-01-2026); missing from model')
    L(f'Rows 68-{last["p"]}', 'Mixed labels', 'Tidied', 'Format: State, plant and unit names per CEA; Status column (I) filled; CEA original CoD in J; H stored as numbers; block re-ordered (blank separators), formulas written per cell; sector sum ranges rows 188-191 and H170 updated')
    pos = {s: tg for tg, s in layout}
    L(f'Rows {pos["CH1"]}-{pos["CH2"]}', '-', 'DVC-CIL Chandrapura 2x800, Apr-32 / Oct-32 (FY33)', 'New: L&T limited notice to proceed for main plant from DVC-CIL JV, 7-Oct-26 (company filing). Dates = award + 66/72 months. Not yet in CEA list')
    L(f'Rows {pos["SB3"]}-{pos["SB4"]}', '-', 'JSW Salboni Ph-II 2x800, Jan-32 (FY32) / Jul-32 (FY33)', 'New: PPA with WBSEDCL Jan-26 (Rs5.81/kWh), TG ordered Sep-26; JSW reports 3,200 MW UC at Salboni (Q2 FY27). JSW company model runs to FY30 only, so dates = PPA + 72 months')
    L(f'Row {pos["VS2"]}', '-', 'Vedanta Sakti TPP U-2 600 MW, Jun-27 (FY28)', 'New: Vedanta Power Q2 FY27 presentation, 600 MW under commissioning (ex-Athena Singhitarai, CEA insolvency-resolved list); one quarter allowed')
    L('Note', '-', '-', 'Change_Log rows above this one that cite UC sheet row numbers (2b/2c) refer to the layout before this rebuild; the units are the same')
    return log, first, last, layout
