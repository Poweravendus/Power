"""Full industry deck: Parts 1-3 plus later block. Wraps build.py's sections and adds the outlook slides."""
import sys
sys.path.insert(0, '/tmp/claude-0/s/825975579187/scratchpad')
import build as BL
from build import Builder, part12, part_trans, part_markets
BL.Builder.DIVIDERS['Outlook'] = 'Demand–Supply Outlook'
import importlib, outlook as OL

def capture(B, fn, *a):
    buf = []; orig = B.slide
    B.slide = lambda *x, **k: buf.append((x, k))
    fn(*a); B.slide = orig
    return buf

import os
_OUT = os.environ.get('DECK_OUT', '/tmp/claude-0/s/825975579187/scratchpad/out/deck_full.pptx')
B = Builder(_OUT, _OUT.replace('.pptx', '_data.xlsx'))
B.import_slides('/home/user/Power/builder/inputs/Cover.pptx', 'Cover page')
B.import_slides('/home/user/Power/builder/inputs/Comps_Slides.pptx', 'Valuation and key metrics')
import rate_slide as _RS, val_in as _VI; B._last_section = 'Valuation'; _VI.add(B); _RS.rate_sens(B)
import outlook as _OLs; _OLs.key_matrix(B)
part12(B)
from thermal import part_thermal
from data12 import OUT, M, MON, idx
part_thermal(B, OUT)
OL.coal_outlook(B)
from conv import part_conv, fy_plf
OL.gas_slide(B, OUT, fy_plf, M, MON, idx)
cv = capture(B, part_conv, B)
for a, k in cv:
    if a[0] == 'Hydro': B.slide(*a, **k)
OL.hydro_uc(B); OL.psp(B); OL.hydro_outlook(B)
for a, k in cv:
    if a[0] == 'Nuclear':
        a = list(a); a[4] = [c for c in a[4] if 'not yet in our database' not in c]
        B.slide(*a, **k)
OL.nuclear_track(B); OL.nuclear_plan(B); OL.nuclear_ntpc(B); OL.nuclear_econ(B); OL.nuclear_outlook(B)
REm = importlib.import_module('re_slides')
sw = capture(B, REm.part_solar_wind, B)
for a, k in sw:
    if a[0] == 'Solar': B.slide(*a, **k)
OL.solar_plf(B); OL.re_grid(B); OL.solar_segments(B)
for a, k in sw:
    if a[0] == 'Wind':
        B.slide(*a, **k); _wn = globals().get('_wn', 0) + 1; globals()['_wn'] = _wn
        if _wn == 1: OL.wind_potential(B)
        if _wn == 2:
            import rebids as _RB; OL.wind_demand(B, _RB)
OL.wind_wtg(B); OL.re_developers(B)
OL.re_award(B); OL.re_complex(B); OL.re_tariffs(B); OL.re_pipeline(B); OL.re_delays(B)
OL.bess_awards(B); OL.bess_commissioned(B); OL.bess_outlook(B); OL.re_capacity_outlook(B)
OL.p3_base(B); OL.p3_table(B); OL.cap_additions(B); OL.p3_scen(B); OL.p3_energy(B)
sys.path.append('/home/user/Power/builder'); import firm_power_slide as FP; FP.firm_power(B)
import mfg_user_slides as MU; MU.mfg_module_tables(B); MU.mfg_dcr_p33(B, wide=True); MU.mfg_players(B); part_trans(B, header_only=True) if 'header_only' in part_trans.__code__.co_varnames else None; OL.trans_execution(B); OL.trans_tbcb(B); OL.trans_outlook(B); import iex_slides as IX; IX.part_iex(B)
B.save()
import postfix; print('date runs fixed', postfix.run(B.out_pptx))
print('slides', B.n)
import subprocess
subprocess.run(['python3', '-I', '/home/user/Power/builder/chart_polish.py', B.out_pptx])
if not os.environ.get('DECK_OUT'): subprocess.run(['python3', '-I', '/home/user/Power/builder/make_source_register.py', B.out_pptx, B.out_xlsx, '/home/user/Power/Source_Register.xlsx'])
