"""29-Nov-2026 model restructure, pasted values (after qual_restructure.py and qual_restructure_valuation.py).

Runs bear / base / bull, the floor (base with committed-only fill) and the base sensitivities on COPIES of the model,
then pastes (blue values):
  - each scenario tab: 'What this scenario produces' FY27E-FY30E (snapshot, run 29-Nov-2026);
  - Valuations rows 51-53 (FY29E scenario table), rows 57-65 (floor), rows 90-96 (sensitivities);
  - Valuation_Matrix rows 35-38 (FY29E EPS, BVPS, EBITDA, FY28E net debt for floor / bear / base / bull).
Usage: python3 qual_restructure_paste.py <model.xlsx> <workdir> [run date label, default 29-Nov-2026]
"""
import sys, os, json, shutil, subprocess
import openpyxl
from openpyxl.styles import Font

R = '/root/.claude/skills/synced/593953b5-e569-4bc3-b4b6-3872b98e3292_8cf91ca0-2d35-4644-8101-30affa8a602c/xlsx/scripts/recalc.py'
HERE = os.path.dirname(os.path.abspath(__file__))
RM = json.load(open(os.path.join(HERE, 'qual_restructure_rowmap.json')))
ROW = RM['rowmap']; SNAP = RM['snaprow']
FC = list('FGHI')     # P&L FY27E..FY30E
TC = list('GHIJ')     # tab FY27E..FY30E


def run(src, wd, name, scen, changes=None):
    F = os.path.join(wd, f'{name}.xlsx'); shutil.copy(src, F)
    wb = openpyxl.load_workbook(F); wb['Drivers']['C3'] = scen
    for (sh, ref), val in (changes or {}).items():
        wb[sh][ref] = val
    wb.save(F)
    o = subprocess.run(['python3', R, F, '60'], capture_output=True, text=True).stdout
    j = json.loads(o[o.index('{'):])
    w = openpyxl.load_workbook(F, data_only=True); p = w['P&L']; v = w['Valuations']
    g = lambda r: [p[f'{c}{r}'].value for c in FC]
    out = dict(errors=j['total_errors'], rev=g(3), g=g(4), ebitda=g(15), ebm=g(17), pat=g(27), eps=g(33),
               ox_pct=[p[f'{c}12'].value / p[f'{c}3'].value for c in FC],
               bvps=[p[f'{c}40'].value / p[f'{c}32'].value for c in FC], roe=g(111), cfo=g(83), nd=g(115),
               nd_fy28=p['G115'].value, tp=v['C26'].value, up=v['C27'].value, rating=v['C28'].value, ev_val=v['C36'].value,
               label=w['Drivers']['D3'].value)
    chk = [abs(p[f'{c}30'].value or 0) for c in FC] + [abs(p[f'{c}73'].value or 0) for c in 'BCDEFGHI'] + \
          [abs(p[f'{c}98'].value or 0) for c in 'BCDEFGHI'] + [abs(w['Segments'][f'{c}10'].value or 0) for c in 'BCDEFGH'] + \
          [abs(w['Segments'][f'{c}18'].value or 0) for c in 'BCDEFGH'] + [abs(w['Segments'][f'{c}44'].value or 0) for c in 'BCD'] + \
          [abs(w['Half-yearly'][f'{c}21'].value or 0) for c in 'BCDEF'] + [abs(w['Half-yearly']['E22'].value or 0)]
    out['max_check'] = max(chk)
    return out


def main(path, wd, runlabel='29-Nov-2026'):
    os.makedirs(wd, exist_ok=True)
    res = {s: run(path, wd, f'scen{s}', s) for s in (1, 2, 3)}
    B = 'Drivers_Base'
    floor_ch = {(B, f'G{ROW["util_ex"]}'): 0.80, (B, f'H{ROW["util_ex"]}'): 0.82, (B, f'I{ROW["util_ex"]}'): 0.82, (B, f'J{ROW["util_ex"]}'): 0.82,
                (B, f'H{ROW["util_new"]}'): 0.12, (B, f'I{ROW["util_new"]}'): 0.25, (B, f'J{ROW["util_new"]}'): 0.40}
    res['floor'] = run(path, wd, 'floor', 2, floor_ch)
    sens = {
        'price1400': {(B, f'{c}{ROW["price_new"]}'): 1400 for c in TC},
        'price1600': {(B, f'{c}{ROW["price_new"]}'): 1600 for c in TC},
        'price1960': {(B, f'{c}{ROW["price_new"]}'): 1960 for c in TC},
        'mgmt_fill': {(B, f'H{ROW["util_new"]}'): 0.325, (B, f'I{ROW["util_new"]}'): 0.6, (B, f'J{ROW["util_new"]}'): 0.9},
    }
    for k, ch in sens.items():
        res[k] = run(path, wd, k, 2, ch)
    for k, r in res.items():
        print(k, r['label'], 'err', r['errors'], 'chk %.1e' % r['max_check'], 'FY29E EPS %.3f' % r['eps'][2], 'TP %.2f' % r['tp'], 'up %.3f' % r['up'], r['rating'])
    json.dump(res, open(os.path.join(wd, 'paste_runs.json'), 'w'), indent=1, default=str)

    wb = openpyxl.load_workbook(path)
    blue = lambda sz=10: Font(name='Arial', size=sz, color='FF0000FF')
    # scenario tabs
    for s, t in ((1, 'Drivers_Bear'), (2, 'Drivers_Base'), (3, 'Drivers_Bull')):
        w = wb[t]; r = res[s]
        w.cell(SNAP['rev'] - 2, 1).value = f'What this scenario produces (snapshot, run {runlabel}, selector = {s}; FY24A-1HFY27A are links to the history)'
        for k, rr in SNAP.items():
            for j, col in enumerate(TC):
                w[f'{col}{rr}'] = r[k][j]; w[f'{col}{rr}'].font = blue()
    # Valuations scenario table (FY29E = index 2)
    v = wb['Valuations']
    for s, rr in ((1, 51), (2, 52), (3, 53)):
        r = res[s]
        for col, val in zip('CDEFGHIJ', [r['rev'][2], r['ebitda'][2], r['pat'][2], r['eps'][2], r['tp'], r['up'], r['rating'], r['ev_val']]):
            v[f'{col}{rr}'] = val
    v['J51'].number_format = v['J52'].number_format = v['J53'].number_format = '#,##0'
    v['K51'] = 'Bear FY29E is a loss: the P/E target is below zero (n.m.); see the P/BV and EV/EBITDA values on Valuation_Matrix rows 35-38.' if res[1]['eps'][2] <= 0 else None
    if v['K51'].value: v['K51'].font = Font(name='Arial', size=8, color='FF595959')
    # floor
    f = res['floor']
    for j, col in enumerate('CDEF'):
        v[f'{col}59'] = f['rev'][j]; v[f'{col}60'] = f['ebitda'][j]; v[f'{col}61'] = f['pat'][j]; v[f'{col}62'] = f['eps'][j]
    v['C63'] = f['tp']; v['C64'] = f['tp'] / v['C2'].value - 1
    v['C65'] = 'BUY' if v['C64'].value > 0.15 else ('HOLD' if v['C64'].value >= -0.05 else 'SELL')
    v['J59'] = ('Re-based floor (24-Nov-2026): existing plant 80% FY27 then 82%, Rs.1,975 a piece; new unit filled 0/12/25/40% at Rs.1,100 a piece with 54% material and 22% labour; '
                f'existing-plant labour Rs.400/420/435/450 a piece; other drivers as base. Re-run {runlabel} (scripts/qual_restructure_paste.py) on the restructured model: '
                'the same revenue, EBITDA, PAT and EPS as the 24-Nov run. What is visible today with no new customer won faster than a trickle.')
    # sensitivities: target on FY29E EPS x peer-average P/E
    v['C90'] = res[2]['tp']; v['C91'] = res['price1400']['tp']; v['C92'] = res['price1600']['tp']
    v['C93'] = res['price1960']['tp']; v['C94'] = res['mgmt_fill']['tp']
    v['C95'] = 12 * res[2]['eps'][2]; v['C96'] = 26 * res[2]['eps'][2]
    # Valuation_Matrix scenario table rows 35-38: floor, bear, base, bull
    m = wb['Valuation_Matrix']
    for rr, key in ((35, 'floor'), (36, 1), (37, 2), (38, 3)):
        r = res[key]
        m[f'C{rr}'] = r['eps'][2]; m[f'F{rr}'] = r['bvps'][2]; m[f'H{rr}'] = r['ebitda'][2]; m[f'I{rr}'] = r['nd_fy28']
    m['B39'] = f'Values pasted from runs on {runlabel} (scripts/qual_restructure_paste.py). Floor = base with existing plant 80% / 82% and new-unit fill 12% / 25% / 40%.'
    m['B39'].font = Font(name='Arial', size=8, color='FF595959')
    wb.save(path)
    return res


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], *(sys.argv[3:4]))
