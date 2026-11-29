"""Restructure 29-Nov-2026: scenario runner for the restructured PASUPTAC_Model_v2.xlsx (replaces pal_run.py, whose paste
layout is the old FY28E basis). Switches Drivers!C3 to 4 floor, 1 bear, 3 bull, 2 base; recalculates with LibreOffice; pastes
(blue values): the 'What this scenario produces' snapshot on each Drivers_<scenario> tab, the scenario table on Valuations
(rows 28-39) and on Valuation_Matrix, and the bull/floor rows on Drivers (93-96). Sets the selector back to 2 and recalculates.
Usage: python3 -I rs_run.py <model.xlsx> <tabmap.json> <vm.json> <out.json>"""
import openpyxl, subprocess, json, sys
from openpyxl.styles import Font
RECALC = '/root/.claude/skills/synced/593953b5-e569-4bc3-b4b6-3872b98e3292_8cf91ca0-2d35-4644-8101-30affa8a602c/xlsx/scripts/recalc.py'
FN, TJ, VJ, OUTJ = sys.argv[1:5]
TM, VM = json.load(open(TJ)), json.load(open(VJ))
HISTM, FCM = list('GHIJK'), list('LMNO')     # model columns FY22A-FY26A, FY27E-FY30E
HISTT, FCT = list('CDEFG'), list('IJKL')     # tab columns
BLUE = lambda: Font(name='Arial', size=9, color='0000FF')


def recalc():
    o = subprocess.run(['python3', RECALC, FN, '90'], capture_output=True, text=True).stdout
    return json.loads(o[o.index('{'):])


def set_sel(v):
    wb = openpyxl.load_workbook(FN); wb['Drivers']['C3'].value = v; wb.save(FN)


def read():
    wb = openpyxl.load_workbook(FN, data_only=True)
    pl, bs, cf, rt, dv, va, vm = (wb[n] for n in ['P&L', 'BS', 'CF', 'Ratios', 'Drivers', 'Valuations', 'Valuation_Matrix'])
    cols = HISTM + FCM
    g = lambda ws, r: [ws[f'{c}{r}'].value for c in cols]
    o = dict(rev=g(pl, 5), gr=g(pl, 6), eb=g(pl, 16), ebm=g(pl, 17), pat=g(pl, 27), eps=g(pl, 31), bvps=g(rt, 14), roe=g(rt, 8),
             cfo=g(cf, 6), nd=g(bs, 20))
    o['cmp'] = va['C3'].value
    o['tp'] = vm['H13'].value; o['tp_ev'] = vm['H20'].value; o['tp_pb'] = vm['H27'].value
    o['pe_m'] = vm['K13'].value; o['ev_m'] = vm['K20'].value; o['pb_m'] = vm['K27'].value
    o['up'] = o['tp'] / o['cmp'] - 1
    o['val'] = dict(rev29=pl['N5'].value, eb29=pl['N16'].value, ebm29=pl['N17'].value, pat29=pl['N27'].value, eps29=pl['N31'].value,
                    rev28=pl['M5'].value, pat28=pl['M27'].value, rev30=pl['O5'].value, pat30=pl['O27'].value)
    o['bs_max'] = max(abs(bs[f'{c}18'].value or 0) for c in 'BCDEFGHIJKLMNO')
    o['d_rev'] = [dv[f'{c}87'].value for c in 'CDEF']; o['d_eb'] = [dv[f'{c}88'].value for c in 'CDEF']
    o['label'] = dv['D3'].value
    return o


res = {}
for sel, nm in [(4, 'floor'), (1, 'bear'), (3, 'bull'), (2, 'base')]:
    set_sel(sel); rc = recalc(); res[nm] = read(); res[nm]['errors'] = rc.get('total_errors')
    r = res[nm]
    print(f"{nm:5s} errors {rc.get('total_errors')} | FY29E EPS {r['val']['eps29']:.2f} | TP {r['tp']:.1f} @ {r['pe_m']}x | up {r['up']:+.1%} | "
          f"EV tgt {r['tp_ev']:.1f} @ {r['ev_m']}x | P/BV tgt {r['tp_pb']:.1f} @ {r['pb_m']}x | bs {r['bs_max']}")

wb = openpyxl.load_workbook(FN)
# 1. scenario tabs
for nm in ['bear', 'base', 'bull', 'floor']:
    ws = wb[f'Drivers_{nm.capitalize()}']; s0 = TM['SNAP'][nm]; r = res[nm]
    keys = [('rev', '#,##0.0'), ('gr', '0.0%'), ('eb', '#,##0.0'), ('ebm', '0.0%'), ('pat', '#,##0.0'), ('eps', '0.00'), ('bvps', '0.0'),
            ('roe', '0.0%'), ('cfo', '#,##0.0'), ('nd', '#,##0.0')]
    for i, (k, fm) in enumerate(keys):
        for j, tc in enumerate(HISTT + FCT):
            v = r[k][j]
            if v is None: continue
            c = ws[f'{tc}{s0 + 2 + i}']; c.value = v; c.number_format = fm; c.font = BLUE()
    t = s0 + 2 + len(keys)
    c = ws[f'K{t}']; c.value = r['tp']; c.number_format = '#,##0'; c.font = BLUE()
    ws[f'A{t}'] = f"FY29E target price at the peer-average P/E ({r['pe_m']:.0f}x FY29E EPS Rs.{r['val']['eps29']:.2f}; snapshot)"
    c = ws[f'K{t + 1}']; c.value = r['up']; c.number_format = '0.0%'; c.font = BLUE()
# 2. Valuations scenario table rows 28-39
va = wb['Valuations']
for col, nm in zip('CDEF', ['floor', 'bear', 'base', 'bull']):
    r = res[nm]; v = r['val']
    vals = [v['rev29'], v['eb29'], v['ebm29'], v['pat29'], v['eps29'], r['tp'], r['up'], v['rev28'], v['pat28'], v['rev30'], v['pat30'], r['bs_max']]
    fm = ['#,##0.0', '#,##0.0', '0.0%', '#,##0.0', '0.00', '#,##0.0', '0.0%', '#,##0.0', '#,##0.0', '#,##0.0', '#,##0.0', '0.000']
    for i, x in enumerate(vals):
        c = va[f'{col}{28 + i}']; c.value = x; c.number_format = fm[i]; c.font = BLUE()
# 3. Valuation_Matrix scenario table
vm = wb['Valuation_Matrix']; S0 = VM['S0']
for col, nm in zip('CDEF', ['floor', 'bear', 'base', 'bull']):
    r = res[nm]
    for i, (x, fm) in enumerate([(r['val']['eps29'], '0.00'), (r['tp'], '#,##0'), (r['up'], '0.0%'), (r['tp_ev'], '#,##0'), (r['tp_pb'], '#,##0')]):
        c = vm[f'{col}{S0 + 2 + i}']; c.value = x; c.number_format = fm; c.font = BLUE()
# 4. Drivers bull / floor rows (93-96)
dv = wb['Drivers']
for j, col in enumerate('CDEF'):
    for row, nm, key in [(93, 'bull', 'd_rev'), (94, 'bull', 'd_eb'), (95, 'floor', 'd_rev'), (96, 'floor', 'd_eb')]:
        c = dv[f'{col}{row}']; c.value = res[nm][key][j]; c.number_format = '#,##0.0'; c.font = BLUE()
dv['C3'].value = 2
wb.save(FN)
rc = recalc()
print('final: selector 2, errors', rc.get('total_errors'), 'formulas', rc.get('total_formulas'))
json.dump(res, open(OUTJ, 'w'), indent=1, default=str)
