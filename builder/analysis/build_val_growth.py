"""Builds Power_Valuation_vs_Growth.xlsx: sector PAT / EBITDA growth vs 1-yr forward P/E and EV/EBITDA.
Inputs are pasted as values with their source cell noted; every derived number is an Excel formula."""
import openpyxl, re, json, datetime as dt, sys
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.chart import BarChart, LineChart, Reference
R='/tmp/claude-0/s/825975579187/scratchpad/rates/'; C=R+'clean/'; M='/tmp/claude-0/s/825975579187/scratchpad/models/'
OUT=sys.argv[1] if len(sys.argv)>1 else '/home/user/Power/final/Power_Valuation_vs_Growth.xlsx'
# company: (label, model file, sheet, header row, EBITDA row, PAT row, valuation file, sheet, include in sector)
CO=[('NTPC','NTPC.xlsx',C+'NTPC.xlsx','Consol',3,24,58,'in/val.xlsx','NTPC',1),
    ('Power Grid','Power Grid.xlsx',C+'Power Grid.xlsx','Consolidated',2,20,45,'in/val.xlsx','PWGR',1),
    ('NHPC','NHPC.xlsx',C+'NHPC.xlsx','Consol',2,26,56,'in/val.xlsx','NHPC',1),
    ('Tata Power','Tata Power.xlsx',C+'Tata Power.xlsx','Consolidated',2,28,65,'in/val.xlsx','TPWR',1),
    ('JSW Energy','JSW Energy.xlsx',M+'JSW Energy.xlsx','Consol',2,36,68,'in/JSW.xlsx',None,1),
    ('Torrent Power','Torrent Power.xlsx',C+'Torrent Power.xlsx','Consolidated',2,17,42,'in/val.xlsx','TPW',1),
    ('CESC','CESC.xlsm',C+'CESC.xlsx','Consolidated',3,45,80,'in/val.xlsx','CESC',1),
    ('Adani Energy Solutions','Adani_Energy_Solutions (soft coverage).xlsx',C+'AESL.xlsx','Consolidated',2,28,51,'in/ADANIENS.xlsx',None,0)]
YRS=list(range(16,31))
def fyrow(path,sh,hr,row):
    ws=openpyxl.load_workbook(path,data_only=True,read_only=True)[sh]
    rows=list(ws.iter_rows(min_row=1,max_row=row,values_only=True)); H=rows[hr-1]; out={}
    for j,c in enumerate(H):
        if c is None: continue
        m=re.fullmatch(r"(?:FY|20)(\d{2})[AE]?",str(c).strip())
        if m:
            y=int(m.group(1))
            if y in YRS and y not in out:
                v=rows[row-1][j] if j<len(rows[row-1]) else None
                out[y]=(v if isinstance(v,(int,float)) else None, f"{L(j+1)}{row}")
    return out
def daily(path,sh):
    wb=openpyxl.load_workbook(R+path,data_only=True,read_only=True); best={}
    for ws in ([wb[sh]] if sh else wb.worksheets):
        d={}
        for r in ws.iter_rows(min_row=4,values_only=True):
            if len(r)<23 or not isinstance(r[16],dt.datetime): continue
            g=lambda v:v if isinstance(v,(int,float)) and v>0 else None
            d[r[16].date()]=(g(r[17]),g(r[19]),g(r[20]),g(r[22]))
        if len(d)>len(best): best=d
    return best
fin={c[0]:(fyrow(c[2],c[3],c[4],c[5]),fyrow(c[2],c[3],c[4],c[6])) for c in CO}
val={c[0]:daily(c[7],c[8]) for c in CO}
shares=json.load(open(R+'shares.json'))
SHN={'NTPC':'NTPC','Power Grid':'Power Grid','NHPC':'NHPC','Tata Power':'Tata Power','JSW Energy':'JSW Energy','Torrent Power':'Torrent Power','CESC':'CESC','Adani Energy Solutions':'Adani Energy Solutions'}
wb=openpyxl.Workbook(); wb.properties.creator='Dheeraj Kripalani'; wb.properties.lastModifiedBy='Dheeraj Kripalani'
NAVY='1F3864'; HF=PatternFill('solid',fgColor=NAVY); HFont=Font(bold=True,color='FFFFFF',name='Arial',size=9)
F9=Font(name='Arial',size=9); B9=Font(name='Arial',size=9,bold=True); BLUE=Font(name='Arial',size=9,color='0000FF')
def hdr(ws,r,vals,c0=1):
    for i,v in enumerate(vals): x=ws.cell(r,c0+i,v); x.fill=HF; x.font=HFont; x.alignment=Alignment(horizontal='center',wrap_text=True)
# ---------- Notes
N=wb.active; N.title='Notes'
notes=['Power utilities – profit growth vs valuation (1-yr forward P/E and EV/EBITDA)','',
'Inputs (blue font = pasted values):',
' Fin_Inputs: consolidated EBITDA and consolidated PAT after minority from each Avendus Spark model (cell reference given next to every row).',
' Daily_Val: Bloomberg 12M blended forward (BF) P/E and EV/EBITDA, price (PX_LAST) and enterprise value (CURR_ENTP_VAL), daily, from the analyst\'s Bloomberg valuation files.',
' Shares (bn): current share count = market cap / CMP from the comps table; used only to weight companies in the sector P/E (market cap = shares x split-adjusted price).',
'',
'Calculations (all formulas):',
' Calc_Daily: per day, sector forward P/E = total market cap / total forward earnings; sector forward EV/EBITDA = total EV / total forward EBITDA.',
'   A day counts only if every company flagged "Include = 1" has data that day (constant group, no listing bias).',
' Annual: financial-year (Apr–Mar) average of the daily sector multiples; sector PAT and EBITDA = sum of included companies; YoY growth; correlations.',
' FY27 multiple = Apr-26 to latest date; FY27E PAT/EBITDA = model estimates.',
'',
'Group: NTPC, Power Grid, NHPC, Tata Power, JSW Energy, Torrent Power, CESC (Include = 1). Adani Energy Solutions is in the inputs with Include = 0:',
' its forward P/E was 130–190x in FY22–FY23 and would dominate the sector average. Set its flag to 1 in Fin_Inputs to include it.',
'Change any Include flag (Fin_Inputs column C) and the whole workbook recalculates.']
for i,t in enumerate(notes,1): N.cell(i,1,t).font=B9 if i in (1,3,8) else F9
N.column_dimensions['A'].width=140
# ---------- Fin_Inputs
FI=wb.create_sheet('Fin_Inputs')
hdr(FI,1,['Company','Metric','Include','Shares, bn','Source (model › sheet)']+[f'FY{y}' if y<=26 else f'FY{y}E' for y in YRS]+['Source cells'])
r=2; FROW={}
for c in CO:
    name=c[0]; e,p=fin[name]
    for met,ser in (('EBITDA, Rs mn',e),('PAT after minority, Rs mn',p)):
        FI.cell(r,1,name).font=F9; FI.cell(r,2,met).font=F9
        if met.startswith('EBITDA'):
            FI.cell(r,3,c[9]).font=BLUE; FI.cell(r,4,round(shares[SHN[name]],4)).font=BLUE
        else:
            FI.cell(r,3,f'=C{r-1}').font=F9; FI.cell(r,4,f'=D{r-1}').font=F9
        FI.cell(r,5,f'{c[1]} › {c[3]}').font=F9
        for i,y in enumerate(YRS):
            v=ser.get(y,(None,''))[0]
            x=FI.cell(r,6+i,v); x.font=BLUE; x.number_format='#,##0'
        FI.cell(r,6+len(YRS),f"row {c[5] if met.startswith('EBITDA') else c[6]}; FY16 col {ser.get(16,(None,'-'))[1]}").font=F9
        FROW[(name,met[:3])]=r; r+=1
FI.column_dimensions['A'].width=24; FI.column_dimensions['B'].width=24; FI.column_dimensions['E'].width=34
for i in range(len(YRS)): FI.column_dimensions[L(6+i)].width=10
FI.freeze_panes='F2'
# ---------- Daily_Val
DV=wb.create_sheet('Daily_Val')
names=[c[0] for c in CO]; n=len(names)
dates=sorted(set().union(*[set(val[k]) for k in names]))
dates=[d for d in dates if d>=dt.date(2016,4,1) and d<=min(max(val[k]) for k in names)]
blocks=['Fwd P/E','Fwd EV/EBITDA','Price','EV (Rs mn)']
DV.cell(1,1,'Date').font=HFont; DV.cell(1,1).fill=HF
for b,bl in enumerate(blocks):
    for i,k in enumerate(names):
        col=2+b*n+i; x=DV.cell(1,col,f'{bl} | {k}'); x.fill=HF; x.font=HFont; x.alignment=Alignment(wrap_text=True)
for ri,d in enumerate(dates,2):
    DV.cell(ri,1,d).number_format='dd-mmm-yy'
    for i,k in enumerate(names):
        t=val[k].get(d)
        if t:
            for b in range(4):
                if t[b] is not None: DV.cell(ri,2+b*n+i,t[b])
DV.freeze_panes='B2'; DV.row_dimensions[1].height=40
last=len(dates)+1
# ---------- Calc_Daily
CD=wb.create_sheet('Calc_Daily')
heads=['Date','FY']+[f'Mcap | {k}' for k in names]+[f'Fwd earnings | {k}' for k in names]+[f'Fwd EBITDA | {k}' for k in names]+['Included cos with P/E','Included cos with EV/EBITDA','Sector fwd P/E','Sector fwd EV/EBITDA']
hdr(CD,1,heads); CD.row_dimensions[1].height=40
inc=lambda i:f"Fin_Inputs!$C${FROW[(names[i],'EBI')]}"
shr=lambda i:f"Fin_Inputs!$D${FROW[(names[i],'EBI')]}"
nInc='SUM(' + ','.join(inc(i) for i in range(n)) + ')'
for ri in range(2,last+1):
    CD.cell(ri,1,f'=Daily_Val!A{ri}').number_format='dd-mmm-yy'
    CD.cell(ri,2,f'=MOD(YEAR(A{ri})+IF(MONTH(A{ri})>=4,1,0),100)')
    for i in range(n):
        pe=f'Daily_Val!{L(2+i)}{ri}'; em=f'Daily_Val!{L(2+n+i)}{ri}'; px=f'Daily_Val!{L(2+2*n+i)}{ri}'; ev=f'Daily_Val!{L(2+3*n+i)}{ri}'
        CD.cell(ri,3+i,f'=IF(ISNUMBER({px}),{shr(i)}*{px}*1000,"")')          # Rs mn (shares bn x Rs)
        CD.cell(ri,3+n+i,f'=IF(AND(ISNUMBER({pe}),ISNUMBER({px})),{L(3+i)}{ri}/{pe},"")')
        CD.cell(ri,3+2*n+i,f'=IF(AND(ISNUMBER({em}),ISNUMBER({ev})),{ev}/{em},"")')
    c0=3+3*n
    cntP='+'.join(f'{inc(i)}*ISNUMBER({L(3+n+i)}{ri})' for i in range(n))
    cntE='+'.join(f'{inc(i)}*ISNUMBER({L(3+2*n+i)}{ri})' for i in range(n))
    CD.cell(ri,c0,f'={cntP}'); CD.cell(ri,c0+1,f'={cntE}')
    sm=lambda off:'+'.join(f'{inc(i)}*N({L(off+i)}{ri})' for i in range(n))
    CD.cell(ri,c0+2,f'=IF({L(c0)}{ri}={nInc},({sm(3)})/({sm(3+n)}),"")').number_format='0.0'
    evs='+'.join(f'{inc(i)}*N(Daily_Val!{L(2+3*n+i)}{ri})' for i in range(n))
    CD.cell(ri,c0+3,f'=IF({L(c0+1)}{ri}={nInc},({evs})/({sm(3+2*n)}),"")').number_format='0.0'
CD.freeze_panes='C2'
PEc=L(3+3*n+2); EVc=L(3+3*n+3)
# ---------- Annual
A=wb.create_sheet('Annual',1)
ys=list(range(17,28))
A['A1']='Power utilities (Include = 1 group): profit growth vs 1-yr forward multiples'; A['A1'].font=Font(name='Arial',size=11,bold=True)
hdr(A,3,['Rs mn / x']+[f'FY{y}' if y<=26 else 'FY27E' for y in ys])
lab=['Sector PAT after minority, Rs mn','PAT growth, % YoY','Sector EBITDA, Rs mn','EBITDA growth, % YoY',
     '1-yr fwd P/E, FY average, x','1-yr fwd EV/EBITDA, FY average, x','Trading days used (P/E)','Trading days used (EV/EBITDA)',
     'P/E vs its FY17–FY26 average, x','EV/EBITDA vs its FY17–FY26 average, x']
for i,t in enumerate(lab): A.cell(4+i,1,t).font=B9 if i in (0,2,4,5) else F9
yc=lambda y:6+YRS.index(y)   # Fin_Inputs column for FY
def ssum(met,y):
    return 'SUMPRODUCT(' + f"Fin_Inputs!$C$2:$C${r-1}" + ',' + f"--(Fin_Inputs!$B$2:$B${r-1}=\"{met}\")" + ',' + f"Fin_Inputs!{L(yc(y))}$2:{L(yc(y))}${r-1}" + ')'
for j,y in enumerate(ys):
    col=2+j; cl=L(col); pl=L(col-1)
    A.cell(4,col,f'={ssum("PAT after minority, Rs mn",y)}').number_format='#,##0'
    A.cell(5,col,f'={cl}4/{ssum("PAT after minority, Rs mn",y-1)}-1').number_format='0.0%'
    A.cell(6,col,f'={ssum("EBITDA, Rs mn",y)}').number_format='#,##0'
    A.cell(7,col,f'={cl}6/{ssum("EBITDA, Rs mn",y-1)}-1').number_format='0.0%'
    A.cell(8,col,f'=AVERAGEIFS(Calc_Daily!${PEc}$2:${PEc}${last},Calc_Daily!$B$2:$B${last},{y},Calc_Daily!${PEc}$2:${PEc}${last},">0")').number_format='0.0"x"'
    A.cell(9,col,f'=AVERAGEIFS(Calc_Daily!${EVc}$2:${EVc}${last},Calc_Daily!$B$2:$B${last},{y},Calc_Daily!${EVc}$2:${EVc}${last},">0")').number_format='0.0"x"'
    A.cell(10,col,f'=COUNTIFS(Calc_Daily!$B$2:$B${last},{y},Calc_Daily!${PEc}$2:${PEc}${last},">0")')
    A.cell(11,col,f'=COUNTIFS(Calc_Daily!$B$2:$B${last},{y},Calc_Daily!${EVc}$2:${EVc}${last},">0")')
    A.cell(12,col,f'={cl}8-$B$16').number_format='0.0"x"'; A.cell(13,col,f'={cl}9-$B$17').number_format='0.0"x"'
for rr in range(4,14):
    for cc in range(2,2+len(ys)): A.cell(rr,cc).font=F9
A['A15']='Statistics (FY17–FY26)'; A['A15'].font=B9
st_=[('FY17–FY26 average fwd P/E, x','=AVERAGE(B8:K8)','0.0"x"'),('FY17–FY26 average fwd EV/EBITDA, x','=AVERAGE(B9:K9)','0.0"x"'),
     ('Correlation: P/E vs PAT growth, same year','=CORREL(B8:K8,B5:K5)','0.00'),('Correlation: P/E vs PAT growth, next year','=CORREL(B8:J8,C5:K5)','0.00'),
     ('Correlation: EV/EBITDA vs EBITDA growth, same year','=CORREL(B9:K9,B7:K7)','0.00'),('Correlation: EV/EBITDA vs EBITDA growth, next year','=CORREL(B9:J9,C7:K7)','0.00'),
     ('PAT CAGR FY17–FY26','=(K4/B4)^(1/9)-1','0.0%'),('EBITDA CAGR FY17–FY26','=(K6/B6)^(1/9)-1','0.0%')]
for i,(t,f,nf) in enumerate(st_):
    A.cell(16+i,1,t).font=F9; x=A.cell(16+i,2,f); x.number_format=nf; x.font=B9
A.column_dimensions['A'].width=46
for j in range(len(ys)): A.column_dimensions[L(2+j)].width=11
# charts
def combo(title,bar_row,line_row,anchor,ylab1,ylab2):
    b=BarChart(); b.title=title; b.y_axis.title=ylab1; b.y_axis.number_format='0%'
    b.add_data(Reference(A,min_col=1,max_col=1+len(ys),min_row=bar_row),from_rows=True,titles_from_data=True)
    b.set_categories(Reference(A,min_col=2,max_col=1+len(ys),min_row=3)); b.height=8; b.width=22
    l=LineChart(); l.add_data(Reference(A,min_col=1,max_col=1+len(ys),min_row=line_row),from_rows=True,titles_from_data=True)
    l.y_axis.axId=200; l.y_axis.title=ylab2; l.y_axis.crosses='max'; l.y_axis.number_format='0.0'
    b+=l; A.add_chart(b,anchor)
combo('Sector PAT growth vs 1-yr forward P/E',5,8,'A26','PAT growth, % YoY','Fwd P/E, x')
combo('Sector EBITDA growth vs 1-yr forward EV/EBITDA',7,9,'A44','EBITDA growth, % YoY','Fwd EV/EBITDA, x')
wb.save(OUT); print('saved',OUT,'daily rows',len(dates),'fin rows',r-2)
