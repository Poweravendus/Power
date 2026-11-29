"""Scenario runner after the 29-Nov-2026 restructure (replaces brun.py, whose floor override and FY27E paste no longer apply).
Usage: python3 rs_run_2026-11-29.py <model.xlsx> <out.json> [--paste]
Pass 1: selector 1/2/3/4 (bear/base/bull/floor), recalculate with LibreOffice, read results.
--paste: writes (blue) the Valuations scenario table rows 47-49 and floor memo rows 54-60, the Valuation_Matrix
scenario table, and the 'What this scenario produces' snapshot on each Drivers_<scenario> tab.
Pass 2: re-runs every scenario and reports formula errors and every CHECK row on every sheet; selector back to 2.
"""
import openpyxl, subprocess, json, sys
from openpyxl.styles import Font
RECALC = '/root/.claude/skills/synced/593953b5-e569-4bc3-b4b6-3872b98e3292_8cf91ca0-2d35-4644-8101-30affa8a602c/xlsx/scripts/recalc.py'
FN, OUTJ = sys.argv[1], sys.argv[2]
PASTE = '--paste' in sys.argv
RUN_DATE = '29-Nov-2026'
TABS = {1: 'Drivers_Bear', 2: 'Drivers_Base', 3: 'Drivers_Bull', 4: 'Drivers_Floor'}
SKIP = ('CHECK: live revenue vs guidance', 'CHECK: live margin minus guidance', 'CHECK-ish')
BLUEF = Font(name='Arial', size=9, color='0000FF')


def recalc(fn):
    o = subprocess.run(['python3', RECALC, fn, '90'], capture_output=True, text=True).stdout
    return json.loads(o[o.index('{'):])


def set_sel(sel):
    wb = openpyxl.load_workbook(FN); wb['Drivers']['C3'] = sel; wb.save(FN)


def label_rows(ws, col='B'):
    return {str(ws[f'{col}{r}'].value).strip(): r for r in range(1, ws.max_row + 1) if ws[f'{col}{r}'].value}


def read():
    wb = openpyxl.load_workbook(FN, data_only=True)
    p, v, m, d = wb['P&L'], wb['Valuations'], wb['Valuation_Matrix'], wb['Drivers']
    row = lambda r: [p.cell(row=r, column=c).value for c in range(2, 10)]   # FY23A..FY30E
    eq, sh, nc = row(46), row(27), row(79)
    out = dict(scenario=d['D3'].value, rev=row(3), growth=row(4), ebitda=row(14), ebm=row(15), patc=row(23), eps=row(28),
               bvps=[a / b for a, b in zip(eq, sh)], roe=row(80), cfo=row(60), netdebt=[-x for x in nc],
               tp=v['C21'].value, up=v['C22'].value, rating=v['C23'].value, ev_tp=v['C33'].value,
               m_ev=m['H24'].value, m_pbv=m['H31'].value, m_tp=m['H17'].value, pe=v['C18'].value)
    checks = []
    for ws in wb.worksheets:
        for r in range(1, ws.max_row + 1):
            for col in ('A', 'B'):
                lab = ws[f'{col}{r}'].value
                if isinstance(lab, str) and lab.strip().upper().startswith('CHECK') and not lab.startswith(SKIP):
                    nums = [ws.cell(row=r, column=c).value for c in range(2 if col == 'A' else 3, ws.max_column + 1)]
                    nums = [x for x in nums if isinstance(x, (int, float)) and not isinstance(x, bool)]
                    checks.append((ws.title, r, lab[:70], max([abs(x) for x in nums], default=0.0)))
    out['checks'] = checks
    out['max_check'] = max(c[3] for c in checks)
    return out


def run_all(tag):
    res = {}
    for sel in (1, 2, 3, 4):
        set_sel(sel); j = recalc(FN); r = read()
        r['errors'] = j['total_errors']; r['err_detail'] = j.get('error_summary'); res[sel] = r
        worst = sorted(r['checks'], key=lambda c: -c[3])[:3]
        print(f'[{tag}] sel {sel} {r["scenario"]}: formula errors {j["total_errors"]}, checks {len(r["checks"])}, max |check| {r["max_check"]:.6f}; '
              f'FY28E EPS {r["eps"][5]:.2f} target {r["tp"]:.1f} ({r["up"]:+.1%}) {r["rating"]}; worst {worst}')
    return res


res = run_all('pass 1')
rating = lambda u: 'BUY' if u > 0.15 else ('HOLD' if u >= -0.05 else 'SELL')
if PASTE:
    wb = openpyxl.load_workbook(FN)
    v, m = wb['Valuations'], wb['Valuation_Matrix']
    def w(ws, ref, val, fmt):
        c = ws[ref]; c.value = val; c.font = BLUEF; c.number_format = fmt
    # Valuations scenario table (bear, base, bull) - FY28E basis
    for i, sel in enumerate((1, 2, 3)):
        r = res[sel]; row = 47 + i
        vals = [r['rev'][5], r['ebitda'][5], r['patc'][5], r['eps'][5], r['tp'], r['up'], r['rating'], r['ev_tp'], r['eps'][6]]
        for j, val in enumerate(vals):
            w(v, f'{"CDEFGHIJK"[j]}{row}', val, ['#,##0', '#,##0', '#,##0', '0.00', '0', '0.0%', 'General', '0', '0.00'][j])
    fl = res[4]
    for j, c in enumerate('CDEFG'):
        for i, key in enumerate(['rev', 'ebitda', 'patc', 'eps']):
            w(v, f'{c}{54 + i}', fl[key][3 + j], '0.00' if key == 'eps' else '#,##0')
    w(v, 'C58', fl['tp'], '0'); w(v, 'C59', fl['up'], '0.0%'); w(v, 'C60', fl['rating'], 'General')
    v['B45'].value = f'Scenario results (values pasted from model runs by scripts/rs_run_2026-11-29.py on {RUN_DATE}; re-run after changing drivers). Valuation year FY28E (Dec-2028).'
    # Valuation_Matrix scenario table
    ML = {str(m[f'B{r}'].value): r for r in range(45, 60) if m[f'B{r}'].value}
    for nm, sel in [('Floor (memo)', 4), ('Bear', 1), ('Base', 2), ('Bull', 3)]:
        r = res[sel]; row = ML[nm]
        for col, val, fmt in [('D', r['eps'][5], '0.00'), ('E', r['tp'], '#,##0'), ('F', r['up'], '0.0%'), ('G', r['m_ev'], '#,##0'),
                              ('H', r['m_pbv'], '#,##0'), ('I', r['rating'], 'General')]:
            w(m, f'{col}{row}', val, fmt)
        m[f'I{row}'].alignment = openpyxl.styles.Alignment(horizontal='right')
    hdr = [r for r in range(45, 52) if isinstance(m[f'A{r}'].value, str) and m[f'A{r}'].value.startswith('Scenario targets')][0]
    m[f'A{hdr}'].value = m[f'A{hdr}'].value.replace('run dd-mmm-yyyy', f'run {RUN_DATE}')
    # scenario tab snapshots
    for sel, tab in TABS.items():
        ws = wb[tab]; r = res[sel]
        TL = {str(ws[f'A{x}'].value).strip(): x for x in range(60, ws.max_row + 1) if ws[f'A{x}'].value}
        hrow = [x for k, x in TL.items() if k.startswith('What this scenario produces')][0]
        ws[f'A{hrow}'].value = ws[f'A{hrow}'].value.replace('run dd-mmm-yyyy', f'run {RUN_DATE}')
        for lab, key, fmt in [('Revenue', 'rev', '#,##0.0'), ('growth', 'growth', '0.0%'), ('EBITDA (excl. other income)', 'ebitda', '#,##0.0'),
                              ('EBITDA margin', 'ebm', '0.0%'), ('PAT (continuing)', 'patc', '#,##0.0'), ('EPS (Rs.)', 'eps', '0.00'),
                              ('BVPS (Rs.)', 'bvps', '0.0'), ('ROE', 'roe', '0.0%'), ('Cash from operations', 'cfo', '#,##0.0'),
                              ('Net debt (negative = net cash)', 'netdebt', '#,##0.0')]:
            x = TL[lab]
            for col, val in zip('CDEHIJKL', r[key]):
                if val is not None: w(ws, f'{col}{x}', val, fmt)
        x = [v_ for k, v_ in TL.items() if k.startswith('Target price: FY28E EPS')][0]
        ws[f'A{x}'].value = f'Target price: FY28E EPS (year to Dec-2028 = our FY29E equivalent) x {r["pe"]:.0f}x peer-average P/E (Rs.)'
        w(ws, f'J{x}', r['tp'], '#,##0'); w(ws, f'J{x + 1}', r['up'], '0.0%')
        ws[f'K{x}'] = f'({r["pe"]:.0f}x Rs.{r["eps"][5]:.2f})'; ws[f'K{x}'].font = Font(name='Arial', size=9, italic=True)
    wb['Drivers']['C3'] = 2
    wb.save(FN)
    res = {'pass1': res, 'pass2': run_all('pass 2')}
    base, bull, bear, flo = res['pass1'][2]['tp'], res['pass1'][3]['tp'], res['pass1'][1]['tp'], res['pass1'][4]['tp']
    print(f'targets FY28E: floor {flo:.1f} bear {bear:.1f} base {base:.1f} bull {bull:.1f}; chance in price {(803.25 - base) / (bull - base):.1%}')
set_sel(2); j = recalc(FN)
print('final: selector 2, formula errors', j['total_errors'], 'formulas', j.get('total_formulas'))
json.dump(res, open(OUTJ, 'w'), indent=1, default=str)
