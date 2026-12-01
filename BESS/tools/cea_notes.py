# ================================================================ CEA – BESS capacity targets (simple)
wc = wb.create_sheet('CEA'); std(wc, {'B': 40, 'C': 10, 'D': 10, 'E': 10, 'F': 14, 'G': 12, 'H': 64})
title(wc, 2, 'CEA – India BESS capacity requirement vs BESS Estimates')
header(wc, 4, 2, ['Target', 'BESS GW', 'BESS GWh', 'Hours', 'BESS Estimates (GWh)', 'Estimate vs target', 'Source'])
CAPR = R['capMWh'] + 2 + NP          # India row of installed MWh in BESS Estimates
TGT = [('FY27 (2026-27)', 2027, 8.68, 34.72, 'CEA National Electricity Plan 2022-32 (May-2023), base case'),
       ('FY30 (2029-30)', 2030, 41.65, 208.25, 'CEA Optimal Generation Capacity Mix 2029-30 (Apr-2023); reaffirmed in govt roadmap Feb-2026'),
       ('FY32 (2031-32) – base case', 2032, 47.24, 236.22, 'CEA National Electricity Plan 2022-32 (May-2023), base case'),
       ('FY32 (2031-32) – high-RE scenario', 2032, 66.78, 333.91, 'CEA National Electricity Plan 2022-32, alternative scenario')]
for i, (lab, y, gw, gwh, src) in enumerate(TGT):
    r = 5 + i
    put(wc, r, 2, lab); put(wc, r, 3, gw, fmt=DEC1); put(wc, r, 4, gwh, fmt=DEC1); put(wc, r, 5, f'=D{r}/C{r}', fmt=DEC1)
    put(wc, r, 6, f"='BESS Estimates'!{ycol(FYS.index(y))}{CAPR}/1000", fmt=DEC1); put(wc, r, 7, f'=F{r}/D{r}', fmt=PCT); put(wc, r, 8, src, FI)
put(wc, 10, 2, 'BESS only (pumped hydro excluded). Total storage requirement incl. pumped hydro: FY30 60.63 GW / 336.4 GWh; FY32 73.93 GW / 411.4 GWh.', FI)
