# ================================================================ 2. Splits (user format: Arial 9, width 9, light-grey background)
wsp = wb.create_sheet('Splits')
GREYBG = PatternFill('solid', fgColor='F2F2F2')
thin = Side(style='thin', color='000000')
YS = [2022, 2023, 2024, 2025, 2026, 2027]
def YC(y): return '"<=2022"' if (FILLED and y == 2022) else y
YSL = ['<=FY22' if FILLED else 'FY22', 'FY23', 'FY24', 'FY25', 'FY26', 'FY27YTD']
NCOL = 2 + len(YS) + 1                                   # B label, C..H years, I total
wsp.sheet_view.showGridLines = False
wsp.sheet_format.defaultRowHeight = 12; wsp.sheet_format.customHeight = True
wsp.column_dimensions['A'].width = 2; wsp.column_dimensions['B'].width = 34
for c in range(3, 30): wsp.column_dimensions[L(c)].width = 9
def sp(r, c, v, bold=False, fmt=None, align=None, indent=0, top=False, bottom=False):
    cell = wsp.cell(row=r, column=c, value=v)
    cell.font = Font(name='Arial', size=9, bold=bold)
    if fmt: cell.number_format = fmt
    cell.alignment = Alignment(horizontal=align, indent=indent, vertical='center')
    if top or bottom: cell.border = Border(top=thin if top else None, bottom=thin if bottom else None)
    return cell
def note(r, txt):
    sp(r, 2, txt); wsp.cell(row=r, column=2).font = Font(name='Arial', size=8, italic=True, color='595959')
PCT1 = '0.0%_);(0.0%);"–"_)'
def block(r, title_txt, rows, fn, fmt, total=True, total_col=True, total_col_fn=None, total_label='Total'):
    sp(r, 2, title_txt, bold=True)
    for j_, lab in enumerate(YSL + (['Total'] if total_col else [])): sp(r, 3 + j_, lab, bold=True, align='right', bottom=True)
    wsp.cell(row=r, column=2).border = Border(bottom=thin)
    r += 1; r1 = r
    for lab in rows:
        sp(r, 2, lab, indent=1)
        for j_, y in enumerate(YS): sp(r, 3 + j_, fn(lab, y, r, j_), fmt=fmt)
        if total_col: sp(r, 3 + len(YS), total_col_fn(lab, r) if total_col_fn else f'=SUM(C{r}:{L(2+len(YS))}{r})', fmt=fmt)
        r += 1
    if total:
        sp(r, 2, total_label, bold=True, top=True)
        for j_ in range(len(YS) + (1 if total_col else 0)):
            c = L(3 + j_); sp(r, 3 + j_, f'=SUM({c}{r1}:{c}{r-1})', bold=True, fmt=fmt, top=True)
        r += 1
    return r1, r
sp(2, 2, 'India – storage tenders awarded, by award year (FY of LoA)', bold=True)
note(3, 'Source: Renewable_All_Bids_Master (storage-linked awards), Avendus Spark Research. FY27 = YTD.')
r = 5
MWF = lambda col: (lambda lab, y, rr, j_: f'=SUMIFS({RNG(col)},{RNG("Segment")},"{lab}",{RNG("Award FY")},{YC(y)})')
t1_0, r = block(r, '1) Storage awarded by category, MW', SEG_ORDER, MWF('Storage MW'), NUM)
note(r, 'FDRE / RTC awards without storage in the tender: disclosed project size, else contracted MW x ratio (blue, Model!P14:P15); MW = MWh / 4h where only MWh known.'
     if FILLED else 'Storage MW excludes awards where the tender states no storage size (some FDRE / RTC rounds).'); r += 2
t2_0, r = block(r, '2) Storage awarded by category, MWh', SEG_ORDER, MWF('Storage MWh'), NUM); r += 1
def _cond(lab, y):
    seg = 'Standalone BESS' if (lab == 'Standalone BESS' or lab.startswith('of which')) else lab
    c = f'({RNG("Segment")}="{seg}")'
    if y: c += f'*({RNG("Award FY")}<=2022)' if (FILLED and y == 2022) else f'*({RNG("Award FY")}={y})'
    if lab.endswith('2h'): c += f'*({RNG("Duration (h)")}<=2.6)'
    if lab.endswith('4h'): c += f'*({RNG("Duration (h)")}>2.6)*({RNG("Duration (h)")}<=4.5)'
    return c
def _wavg(lab, y):
    c = _cond(lab, y)
    if lab == 'Standalone BESS' or lab.startswith('of which'):   # MWh-weighted storage cost (text "" counts as 0 in comma-separated SUMPRODUCT)
        v, w = RNG("Storage cost (Rs/kWh)"), RNG("Storage MWh")
    else:                                                        # contracted-MW-weighted energy tariff
        v, w = RNG("Tariff"), RNG("Contracted MW")
    return f'=IFERROR(SUMPRODUCT({c},{w},{v})/SUMPRODUCT({c}*ISNUMBER({v}),{w}),"")'
def tar(lab, y, rr, j_):
    if lab == 'Standalone BESS – incl. charging':
        return f'=IF(ISNUMBER({L(3+j_)}{rr-1}),{L(3+j_)}{rr-1}+Model!$P$10*(1+Model!$P$11),"")'
    return _wavg(lab, y)
def tar_all(lab, rr):
    if lab == 'Standalone BESS – incl. charging':
        return f'=IF(ISNUMBER({L(3+len(YS))}{rr-1}),{L(3+len(YS))}{rr-1}+Model!$P$10*(1+Model!$P$11),"")'
    return _wavg(lab, None)
TROWS = ['Standalone BESS', 'Standalone BESS – incl. charging', 'of which 2h', 'of which 4h'] + SEG_ORDER[1:]
sp(r, 2, '3) Avg tariff by category, Rs/unit', bold=True)
for j_, lab in enumerate(YSL + ['FY22-27']): sp(r, 3 + j_, lab, bold=True, align='right', bottom=True)
wsp.cell(row=r, column=2).border = Border(bottom=thin); r += 1
for lab in TROWS:
    sp(r, 2, ('storage cost, ' + lab) if lab.startswith('of which') else lab, indent=2 if ('incl.' in lab or lab.startswith('of which')) else 1)
    for j_, y in enumerate(YS): sp(r, 3 + j_, tar(lab, y, r, j_), fmt=DEC)
    sp(r, 3 + len(YS), tar_all(lab, r), fmt=DEC); r += 1
for txt in ('Standalone: capacity charge converted to Rs/unit of storage – (Rs/MW/month x 12) / (365 x 24 x hours/24 x 1,000), one cycle a day (BESS_PSP_Master method); MWh-weighted.',
            'Incl. charging adds charging power at Rs 2.50/unit + 10% losses (Model!P10:P11). RE + storage: energy tariff as bid, weighted by contracted MW.',
            'Blended standalone row mixes 2h and 4h awards, so read the 2h / 4h rows for the like-for-like trend.' + ('' if FILLED else ' RTC / peak tariffs include rounds with no stated storage size (0 MW in tables 1-2).')):
    note(r, txt); r += 1
r += 1
PMW = lambda col: (lambda lab, y, rr, j_: f'=SUMIFS({RNG(col)},{RNG("Developer")},"{lab}",{RNG("Award FY")},{YC(y)})')
t4a_0, r = block(r, '4a) Player-wise storage awarded, MW', PLAYERS, PMW('Storage MW'), NUM); t4a_tot = r - 1; r += 1
t4b_0, r = block(r, '4b) Player-wise storage awarded, MWh', PLAYERS, PMW('Storage MWh'), NUM); t4b_tot = r - 1; r += 1
def share(src0, srctot):
    return lambda lab, y, rr, j_: f'=IF(N({L(3+j_)}${srctot})>0,{L(3+j_)}{src0 + PLAYERS.index(lab)}/{L(3+j_)}${srctot},"")'
def share_tot(src0, srctot):
    return lambda lab, rr: f'=IF(N({L(3+len(YS))}${srctot})>0,{L(3+len(YS))}{src0 + PLAYERS.index(lab)}/{L(3+len(YS))}${srctot},"")'
_, r = block(r, '5a) Market share – storage MW awarded', PLAYERS, share(t4a_0, t4a_tot), PCT1, total_col_fn=share_tot(t4a_0, t4a_tot)); r += 1
_, r = block(r, '5b) Market share – storage MWh awarded', PLAYERS, share(t4b_0, t4b_tot), PCT1, total_col_fn=share_tot(t4b_0, t4b_tot)); r += 1
st_agg = collections.defaultdict(float)
for x in won: st_agg[x['state']] += (x['smwh'] or ((x['smw'] or 0) * 4 if x['est'] else 0))
STATES = [s for s, v in sorted(st_agg.items(), key=lambda t_: -t_[1])]
SMW = lambda col: (lambda lab, y, rr, j_: f'=SUMIFS({RNG(col)},{RNG("State")},"{lab}",{RNG("Award FY")},{YC(y)})')
_, r = block(r, '6a) State-wise storage awarded, MW', STATES, SMW('Storage MW'), NUM); r += 1
_, r = block(r, '6b) State-wise storage awarded, MWh', STATES, SMW('Storage MWh'), NUM)
note(r, 'Pan India (ISTS) = central-agency tenders (SECI / NTPC / NHPC / SJVN) with no single host state.'); r += 1
for rr in range(1, r + 2):
    for cc in range(1, NCOL + 1):
        wsp.cell(row=rr, column=cc).fill = GREYBG
wsp.freeze_panes = 'C5'
