# ================================================================ 2. Splits (user format: Arial 9, width 9, light-grey background)
wsp = wb.create_sheet('Historical Analysis')
GREYBG = PatternFill('solid', fgColor='F2F2F2')
thin = Side(style='thin', color='000000')
YS = [2022, 2023, 2024, 2025, 2026, 2027]
def YREF(j_):                                       # criterion read from the year row (row 4); first column takes earlier years too
    c = L(3 + j_); return f'"<="&{c}$4' if j_ == 0 else f'{c}$4'
YSL = ['<=FY22', 'FY23', 'FY24', 'FY25', 'FY26', 'FY27YTD']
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
    for j_, lab in enumerate(YSL + (['Total'] if total_col else [])):
        c = L(3 + j_)
        v = lab if lab == 'Total' else f'=IF({j_}=0,"<=","")&"FY"&RIGHT({c}$4,2)&IF({c}$4={ASOF_FY},"YTD","")'
        sp(r, 3 + j_, v, bold=True, align='right', bottom=True)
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
ASOF_FY = f'(YEAR({IN["asof"]})+IF(MONTH({IN["asof"]})>3,1,0))'
sp(4, 2, 'Fiscal year (formulas read this row)'); wsp.cell(row=4, column=2).font = Font(name='Arial', size=8, italic=True, color='595959')
for j_, y in enumerate(YS):
    cc = sp(4, 3 + j_, y, fmt='0'); cc.font = Font(name='Arial', size=8, italic=True, color='595959')
note(3, 'Source: Renewable_All_Bids_Master (storage-linked awards), Avendus Spark Research. FY27 = YTD. Award FY derived from award month.')
r = 5
def seg_sum(col, lab, rr, j_):
    if lab == 'Standalone BESS': return f'=SUMIFS({RNG("SB", col)},{RNG("SB", "Award FY")},{YREF(j_)})'
    return f'=SUMIFS({RNG("RS", col)},{RNG("RS", "Segment")},$B{rr},{RNG("RS", "Award FY")},{YREF(j_)})'
MWF = lambda col: (lambda lab, y, rr, j_: seg_sum(col, lab, rr, j_))
t1_0, r = block(r, '1) Storage awarded by category, MW', SEG_ORDER, MWF('Storage MW'), NUM)
note(r, 'FDRE / RTC awards without storage in the tender: disclosed project size, else contracted MW x ratio (blue, Inputs D6:D7); MW = MWh / 4h where only MWh known.'); r += 2
t2_0, r = block(r, '2) Storage awarded by category, MWh', SEG_ORDER, MWF('Storage MWh'), NUM); r += 1
PMW = lambda col: (lambda lab, y, rr, j_: '=' + S2(col, ('Developer', f'$B{rr}'), ('Award FY', YREF(j_))))
t4a_0, r = block(r, '3a) Player-wise storage awarded, MW', PLAYERS, PMW('Storage MW'), NUM); t4a_tot = r - 1; r += 1
t4b_0, r = block(r, '3b) Player-wise storage awarded, MWh', PLAYERS, PMW('Storage MWh'), NUM); t4b_tot = r - 1; r += 1
def share(src0, srctot):
    return lambda lab, y, rr, j_: f'=IF(N({L(3+j_)}${srctot})>0,{L(3+j_)}{src0 + PLAYERS.index(lab)}/{L(3+j_)}${srctot},"")'
def share_tot(src0, srctot):
    return lambda lab, rr: f'=IF(N({L(3+len(YS))}${srctot})>0,{L(3+len(YS))}{src0 + PLAYERS.index(lab)}/{L(3+len(YS))}${srctot},"")'
_, r = block(r, '4a) Market share – storage MW awarded', PLAYERS, share(t4a_0, t4a_tot), PCT1, total_col_fn=share_tot(t4a_0, t4a_tot)); r += 1
_, r = block(r, '4b) Market share – storage MWh awarded', PLAYERS, share(t4b_0, t4b_tot), PCT1, total_col_fn=share_tot(t4b_0, t4b_tot)); r += 1
st_agg = collections.defaultdict(float)
for x in won: st_agg[x['state']] += (x['smwh'] or ((x['smw'] or 0) * 4 if x['est'] else 0))
STATES = [s for s, v in sorted(st_agg.items(), key=lambda t_: -t_[1])]
SMW = lambda col: (lambda lab, y, rr, j_: '=' + S2(col, ('State', f'$B{rr}'), ('Award FY', YREF(j_))))
_, r = block(r, '5a) State-wise storage awarded, MW', STATES, SMW('Storage MW'), NUM); r += 1
_, r = block(r, '5b) State-wise storage awarded, MWh', STATES, SMW('Storage MWh'), NUM)
note(r, 'Pan India (ISTS) = central-agency tenders (SECI / NTPC / NHPC / SJVN) with no single host state.'); r += 1
for rr in range(1, r + 2):
    for cc in range(1, NCOL + 1):
        wsp.cell(row=rr, column=cc).fill = GREYBG
wsp.freeze_panes = 'C5'
