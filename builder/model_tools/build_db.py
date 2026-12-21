import sys, re
sys.path.insert(0,'/tmp/claude-0/s/825975579187/scratchpad/patch')
from xlsxpatch import Book, q
from lxml import etree
SRC='/tmp/claude-0/s/825975579187/scratchpad/rewire/India_Power_Sector_DataBase.xlsx'
OUT='/tmp/claude-0/s/825975579187/scratchpad/remodel/India_Power_Sector_DataBase.xlsx'
b=Book(SRC); S='RE Model'

# ---- new external link: Renewable_All_Bids_Master.xlsx (one-way, historical awards only) ----
def add_ext_link(b, fname, folder, sheet, cache):
    NSM='http://schemas.openxmlformats.org/spreadsheetml/2006/main'; RN='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
    n=1
    while f'xl/externalLinks/externalLink{n}.xml' in b.files: n+=1
    part=f'xl/externalLinks/externalLink{n}.xml'; rels=f'xl/externalLinks/_rels/externalLink{n}.xml.rels'
    rows={}
    for ref,v in cache.items():
        rn=''.join(ch for ch in ref if ch.isdigit()); rows.setdefault(int(rn),[]).append((ref,v))
    sd=''.join(f'<row r="{r}">'+''.join(f'<cell r="{ref}"><v>{v}</v></cell>' for ref,v in sorted(cells))+'</row>' for r,cells in sorted(rows.items()))
    xml=(f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><externalLink xmlns="{NSM}"><externalBook xmlns:r="{RN}" r:id="rId1">'
         f'<sheetNames><sheetName val="{sheet}"/></sheetNames><sheetDataSet><sheetData sheetId="0">{sd}</sheetData></sheetDataSet></externalBook></externalLink>')
    rx=('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        f'<Relationship Id="rId1" Type="{RN}/externalLinkPath" Target="{folder}{fname}" TargetMode="External"/></Relationships>')
    b.files[part]=xml.encode(); b.order.append(part); b.files[rels]=rx.encode(); b.order.append(rels)
    rid='rId'+str(max(int(r.get('Id')[3:]) for r in b.rels if r.get('Id','').startswith('rId'))+1)
    r=etree.SubElement(b.rels,'{http://schemas.openxmlformats.org/package/2006/relationships}Relationship'); r.set('Id',rid)
    r.set('Type',f'{RN}/externalLink'); r.set('Target',f'externalLinks/externalLink{n}.xml')
    o=etree.SubElement(b.ct,'{http://schemas.openxmlformats.org/package/2006/content-types}Override'); o.set('PartName','/'+part)
    o.set('ContentType','application/vnd.openxmlformats-officedocument.spreadsheetml.externalLink+xml')
    er=b.wb.find(q('externalReferences')); e=etree.SubElement(er,q('externalReference')); e.set(f'{{{RN}}}id',rid)
    return len(er)
FOLDER='file:///Y:\\9%20Broking\\Bharani\\2026\\96%20(Nov)%203QFY27%20REPORT\\Power%20Sector%20Update\\Power%20Sector%20Models\\'
BIDS_CACHE={'P4':30.858,'Q4':9.882,'R4':0.725,'S4':2.9,'P5':1.254,'Q5':3.809,'R5':2.6,'S5':2.095,'P6':14.622,'Q6':26.534,'R6':10.82,'S6':9.74}
BX=add_ext_link(b,'Renewable_All_Bids_Master.xlsx',FOLDER,'Charts',BIDS_CACHE)
BIDCOL={'FY24':'P','FY25':'Q','FY26':'R'}

# ================= rebuild RE_CEA_UC: C&I removed, undated -> FY29 in the row, clean columns, dates mmm-yy =================
import openpyxl as _ox, datetime as _dt, re as _re
_src=_ox.load_workbook(SRC,read_only=True)['RE_CEA_UC']
_rows=[r for r in _src.iter_rows(min_row=6,max_row=605,values_only=True) if r[14]!='Y']
def _pdate(x):
    if isinstance(x,_dt.datetime): return x
    t=str(x or '').strip()
    m=_re.search(r'(\d{1,2})[-./](\d{1,2})[-./](\d{4})',t)
    if m:
        try: return _dt.datetime(int(m.group(3)),int(m.group(2)),int(m.group(1)))
        except ValueError: pass
    m=_re.search(r"([A-Za-z]{3})[a-z]*[' -]*(\d{2,4})",t)
    if m:
        y=int(m.group(2)); y=y+2000 if y<100 else y
        try:
            mo=_dt.datetime.strptime(m.group(1).title(),'%b').month
            import calendar as _cal; return _dt.datetime(y,mo,_cal.monthrange(y,mo)[1])
        except ValueError: pass
    return None
CU='RE_CEA_UC'; _p=b.sheet_path(CU)
NSM='http://schemas.openxmlformats.org/spreadsheetml/2006/main'
_xml=(f'<worksheet xmlns="{NSM}"><sheetViews><sheetView workbookViewId="0" showGridLines="0"><pane xSplit="2" ySplit="5" topLeftCell="C6" activePane="bottomRight" state="frozen"/></sheetView></sheetViews>'
      '<sheetFormatPr defaultColWidth="8.7109375" defaultRowHeight="12" customHeight="1"/><cols/><sheetData/>'
      '<pageMargins left="0.7" right="0.7" top="0.75" bottom="0.75" header="0.3" footer="0.3"/></worksheet>')
b.sheets[_p]=etree.fromstring(_xml.encode())
U_BASE=b.style(); U_TTL=b.style(bold=True,size=11); U_SRC=b.style(italic=True,color='7F7F7F')
U_HDR=b.style(bold=True,bottom=True,wrap=True,halign='center'); U_HDRL=b.style(bold=True,bottom=True,wrap=True)
U_TXT=b.style(); U_NUM=b.style(fmt='#,##0_);(#,##0)'); U_DT=b.style(fmt='mmm-yy',halign='right'); U_TXTR=b.style(halign='right')
U_FY=b.style(halign='center'); U_FYB=b.style(halign='center',color='0000FF'); U_TOT=b.style(bold=True,fmt='#,##0_);(#,##0)'); U_TOTL=b.style(bold=True)
_cols=b.sheet(CU).find(q('cols'))
for mn,mx,wd in ((1,1,2.7),(2,2,5),(3,3,34),(4,4,34),(5,5,26),(6,6,14),(7,7,8),(8,10,11),(11,12,10),(13,13,8),(14,16384,8.7)):
    e=etree.SubElement(_cols,q('col')); e.set('min',str(mn)); e.set('max',str(mx)); e.set('width',str(wd)); e.set('style',str(U_BASE)); e.set('customWidth','1')
b.set_cell(CU,'B1',string='CEA - Under-construction RE projects (excl. C&I)',style=U_TTL)
b.set_cell(CU,'B2',string='Source: CEA RPM Division, Quarterly Report on Under-construction RE Projects, Sep-2026 (as on 30-Sep-26)',style=U_SRC)
for c,t in zip('BCDEFGHIJKLM',['Sl','Agency / scheme','Developer / SPV','Location','State','Type','Awarded (MW)','Commissioned (MW)','Under construction (MW)','Scheduled COD','Anticipated COD','FY due']):
    b.set_cell(CU,f'{c}5',string=t,style=U_HDRL if c in 'BCDEF' else U_HDR)
r=6
for i,x in enumerate(_rows,1):
    b.set_cell(CU,f'B{r}',value=i,style=U_TXT)
    for c,k in zip('CDEF',(2,3,4,5)): 
        if x[k] not in (None,''): b.set_cell(CU,f'{c}{r}',string=' '.join(str(x[k]).split()),style=U_TXT)
    b.set_cell(CU,f'G{r}',string=str(x[6]),style=U_TXT)
    for c,k in zip('HIJ',(7,8,9)):
        try: v=float(str(x[k]).replace(',',''))
        except (TypeError,ValueError): v=None
        if v is not None: b.set_cell(CU,f'{c}{r}',value=v,style=U_NUM)
    sd=_pdate(x[10]); ad=x[12] if isinstance(x[12],_dt.datetime) else None
    if sd: b.set_cell(CU,f'K{r}',value=(sd-_dt.datetime(1899,12,30)).days,style=U_DT)
    elif x[10] not in (None,''): b.set_cell(CU,f'K{r}',string=str(x[10]),style=U_TXTR)
    if ad:
        b.set_cell(CU,f'L{r}',value=(ad-_dt.datetime(1899,12,30)).days,style=U_DT)
        b.set_cell(CU,f'M{r}',formula=f'IF(L{r}<=DATE(2027,3,31),"FY27","FY"&TEXT(MOD(YEAR(L{r})+IF(MONTH(L{r})>3,1,0),100),"00"))',style=U_FY)
    else:
        b.set_cell(CU,f'M{r}',string='FY29',style=U_FYB)
    r+=1
LAST=r-1
b.set_cell(CU,f'B{r+1}',string='Total',style=U_TOTL)
for c in 'HIJ': b.set_cell(CU,f'{c}{r+1}',formula=f'SUM({c}6:{c}{LAST})',style=U_TOT)
b.set_cell(CU,f'B{r+2}',string='CEA printed total (incl. C&I)',style=U_TXT); b.set_cell(CU,f'J{r+2}',value=140529.152,style=U_NUM)
print('RE_CEA_UC rows',LAST-5,'last row',LAST)
FY=['FY24','FY25','FY26','FY27','FY28','FY29','FY30','FY31','FY32','FY33','FY34']
COL=dict(zip(FY,list('DEFGHIJKLMN')))
REN=dict(zip(FY[:9],['AA','AB','AC','AD','AE','AF','AG','AH','AI']))
FCST=FY[3:]
NUM='#,##0_);(#,##0)'
st=lambda **k: b.style(fmt=k.pop('fmt',NUM),**k)
T_TITLE=b.style(bold=True,size=11); T_SRC=b.style(italic=True,color='7F7F7F')
T_SEC=b.style(bold=True,size=10,bottom=True); T_SUB=b.style(bold=True)
T_LBL=b.style(); T_LBLI=b.style(); T_HDR=b.style(bold=True,halign='right',bottom=True)
F_BLK=st(); F_GRN=st(color='008000'); F_BLU=st(color='0000FF'); F_TOT=st(bold=True)
F_PCT=b.style(fmt='0%'); F_PCTG=b.style(fmt='0%',color='008000'); F_X=b.style(fmt='0.0"x"',color='008000'); F_XB=b.style(fmt='0.0"x"',color='0000FF')
F_NOTE=T_SRC; F_CHK=st(italic=True,color='7F7F7F')
b.add_sheet(S,widths={'A':2,'B':58,'C':30,**{c:9 for c in 'DEFGHIJKLMN'},'O':2,'P':70},gridlines=False,freeze='D5')
# move new sheet before Renewables
sheets=b.wb.find(q('sheets')); new=sheets[-1]; sheets.remove(new)
names=[s.get('name') for s in sheets]; ren_i=names.index('Renewables'); sheets.insert(ren_i,new)
def put(ref,v=None,f=None,s=None,t=None):
    if t is not None: b.set_cell(S,ref,string=t,style=s)
    elif f is not None: b.set_cell(S,ref,formula=f,style=s)
    else: b.set_cell(S,ref,value=v,style=s)
def lab(r,text,s=None,src=None,note=None):
    put(f'B{r}',t=text,s=s or T_LBL)
    pass
put('B1',t='RE Model – solar and wind capacity additions, India (MW)',s=T_TITLE)
put('B2',t='Source: MNRE, Renewable Bids Master, C&I Database, CEA',s=T_SRC)
lab(4,'MW',T_HDR)
for fy in FY: put(f'{COL[fy]}4',t=fy,s=T_HDR)
def rowf(r,fn,s,years=FCST):
    for fy in years: put(f'{COL[fy]}{r}',f=fn(fy),s=s)
prev=lambda fy:FY[FY.index(fy)-1]
# ================= SOLAR =================
CEA_SUM=lambda typ,c: f'SUMIFS(RE_CEA_UC!$J:$J,RE_CEA_UC!$G:$G,"{typ}",RE_CEA_UC!$M:$M,{c}$4)'
AW=FCST[:6]   # award input years FY27E-FY32E
lag=lambda fy:COL[FY[FY.index(fy)-2]]
lab(6,'SOLAR',T_SEC)
lab(8,'Installed capacity',T_SUB)
lab(9,'Solar capacity')
for fy,c in (('FY24','FX'),('FY25','GJ'),('FY26','GV')): put(f'{COL[fy]}9',f=f'Renewables!{c}10',s=F_GRN)
rowf(9,lambda fy:f'{COL[prev(fy)]}9+{COL[fy]}43',F_BLK)
lab(10,'Solar additions')
for fy in ('FY25','FY26'): put(f'{COL[fy]}10',f=f'{COL[fy]}9-{COL[prev(fy)]}9',s=F_BLK)
rowf(10,lambda fy:f'{COL[fy]}43',F_BLK)
lab(12,'CEA pipeline (under construction)',T_SUB)
lab(13,'Solar projects due');   rowf(13,lambda fy:CEA_SUM('Solar',COL[fy]),F_GRN)
lab(14,'Hybrid / complex projects due'); rowf(14,lambda fy:CEA_SUM('Hybrid',COL[fy]),F_GRN)
lab(15,'Oversizing factor'); [put(f'{COL[fy]}15',v=1.5,s=F_XB) for fy in FCST]
lab(16,'Solar capacity due',T_SUB); rowf(16,lambda fy:f'{COL[fy]}13+{COL[fy]}14*{COL[fy]}15',F_TOT)
lab(19,'New awards',T_SUB)
lab(20,'Solar'); [put(f'{COL[fy]}20',v=v,s=F_BLU) for fy,v in zip(AW,[4500,5000,5000,5000,5000,5000])]
lab(21,'Hybrid / complex'); [put(f'{COL[fy]}21',v=v,s=F_BLU) for fy,v in zip(AW,[15000,20000,25000,30000,20000,15000])]
lab(22,'Solar capacity awarded',T_SUB); rowf(22,lambda fy:f'{COL[fy]}20+{COL[fy]}21*{COL[fy]}15',F_TOT,AW)
lab(23,'Entering pipeline (2 years after award)'); rowf(23,lambda fy:f'{lag(fy)}22',F_BLK,FCST[2:])
lab(25,'Build engine',T_SUB)
lab(26,'Carried from previous year'); put('G26',v=0,s=F_BLU); rowf(26,lambda fy:f'{COL[prev(fy)]}30',F_BLK,FCST[1:])
lab(27,'Available to build'); rowf(27,lambda fy:f'{COL[fy]}26+{COL[fy]}16+N({COL[fy]}23)',F_BLK)
lab(28,'Build rate'); [put(f'{COL[fy]}28',v=v,s=b.style(fmt='0%',color='0000FF')) for fy,v in zip(FCST,[0.29,0.35,0.40,0.45,0.50,0.50,0.50,0.50])]
lab(29,'Utility solar built',T_SUB); rowf(29,lambda fy:f'{COL[fy]}27*{COL[fy]}28',F_TOT)
lab(30,'Carried forward'); rowf(30,lambda fy:f'{COL[fy]}27-{COL[fy]}29',F_BLK)
lab(32,'Solar additions',T_SUB)
CAP=dict(zip(FCST,['AD','AE','AF','AG','AH','AI','AJ','AK']))
lab(33,'C&I solar (incl. rooftop)'); [put(f'{COL[fy]}33',f=f'[1]Captive!{CAP[fy]}46',s=F_GRN) for fy in FCST]
lab(34,'  of which rooftop'); lab(35,'Rooftop - residential'); lab(36,'KUSUM A/B/C')
for fy,a_,bb,c in zip(FCST,[4400,2000,2000,2000,2000,2000,2000,2000],[14800,10000,7500,5000,5000,5000,5000,5000],[6000,5000,4000,3000,2000,2000,2000,2000]):
    put(f'{COL[fy]}34',v=a_,s=F_BLU); put(f'{COL[fy]}35',v=bb,s=F_BLU); put(f'{COL[fy]}36',v=c,s=F_BLU)
lab(37,'Feed to model',T_SUB)
for rr,t,fn in [(38,'Utility ground-mounted',lambda c:f'{c}29'),(39,'C&I ground-mounted',lambda c:f'{c}33-{c}34'),(40,'Rooftop - residential',lambda c:f'{c}35'),(41,'Rooftop - C&I',lambda c:f'{c}34'),(42,'KUSUM A/B/C',lambda c:f'{c}36')]:
    lab(rr,t); rowf(rr,lambda fy,fn=fn:fn(COL[fy]),F_BLK)
lab(43,'Total solar additions',T_SUB); rowf(43,lambda fy:f'SUM({COL[fy]}38:{COL[fy]}42)',F_TOT)
# ================= WIND =================
lab(46,'WIND',T_SEC)
lab(48,'Installed capacity',T_SUB)
lab(49,'Wind capacity')
for fy,c in (('FY24','FX'),('FY25','GJ'),('FY26','GV')): put(f'{COL[fy]}49',f=f'Renewables!{c}6',s=F_GRN)
rowf(49,lambda fy:f'{COL[prev(fy)]}49+{COL[fy]}77',F_BLK)
lab(50,'Wind additions')
for fy in ('FY25','FY26'): put(f'{COL[fy]}50',f=f'{COL[fy]}49-{COL[prev(fy)]}49',s=F_BLK)
rowf(50,lambda fy:f'{COL[fy]}77',F_BLK)
lab(52,'CEA pipeline (under construction)',T_SUB)
lab(53,'Wind projects due'); rowf(53,lambda fy:CEA_SUM('Wind',COL[fy]),F_GRN)
lab(54,'Hybrid / complex projects due'); rowf(54,lambda fy:f'{COL[fy]}14',F_BLK)
lab(55,'Oversizing factor'); [put(f'{COL[fy]}55',v=0.3,s=F_XB) for fy in FCST]
lab(56,'Wind capacity due',T_SUB); rowf(56,lambda fy:f'{COL[fy]}53+{COL[fy]}54*{COL[fy]}55',F_TOT)
lab(58,'New awards',T_SUB)
lab(59,'Wind'); [put(f'{COL[fy]}59',v=v,s=F_BLU) for fy,v in zip(AW,[2000,2500,3000,2500,2000,1500])]
lab(60,'Hybrid / complex'); rowf(60,lambda fy:f'{COL[fy]}21',F_BLK,AW)
lab(61,'Wind capacity awarded',T_SUB); rowf(61,lambda fy:f'{COL[fy]}59+{COL[fy]}60*{COL[fy]}55',F_TOT,AW)
lab(62,'Entering pipeline (2 years after award)'); rowf(62,lambda fy:f'{lag(fy)}61',F_BLK,FCST[2:])
lab(64,'Build engine',T_SUB)
lab(65,'Carried from previous year'); put('G65',v=0,s=F_BLU); rowf(65,lambda fy:f'{COL[prev(fy)]}69',F_BLK,FCST[1:])
lab(66,'Available to build'); rowf(66,lambda fy:f'{COL[fy]}65+{COL[fy]}56+N({COL[fy]}62)',F_BLK)
lab(67,'Build rate'); [put(f'{COL[fy]}67',v=v,s=b.style(fmt='0%',color='0000FF')) for fy,v in zip(FCST,[0.27,0.30,0.30,0.35,0.35,0.35,0.35,0.35])]
lab(68,'Utility wind built',T_SUB); rowf(68,lambda fy:f'{COL[fy]}66*{COL[fy]}67',F_TOT)
lab(69,'Carried forward'); rowf(69,lambda fy:f'{COL[fy]}66-{COL[fy]}68',F_BLK)
lab(71,'Wind additions',T_SUB)
lab(72,'C&I wind'); [put(f'{COL[fy]}72',f=f'[1]Captive!{CAP[fy]}47',s=F_GRN) for fy in FCST]
lab(74,'Feed to model',T_SUB)
lab(75,'Utility wind'); rowf(75,lambda fy:f'{COL[fy]}68',F_BLK)
lab(76,'C&I wind'); rowf(76,lambda fy:f'{COL[fy]}72',F_BLK)
lab(77,'Total wind additions',T_SUB); rowf(77,lambda fy:f'SUM({COL[fy]}75:{COL[fy]}76)',F_TOT)
# ================= MEMO =================
lab(80,'FY27 awards YTD (memo)',T_SEC)
lab(81,'Solar'); put('G81',f=f"'[{BX}]Charts'!S4*1000",s=F_GRN)
lab(82,'Hybrid / complex'); put('G82',f=f"'[{BX}]Charts'!S6*1000",s=F_GRN)
lab(83,'Wind'); put('G83',f=f"'[{BX}]Charts'!S5*1000",s=F_GRN)
# ================= formatting as per model: grey label/history block, light-blue forecast block =================
from openpyxl.utils import column_index_from_string as _ci, get_column_letter as _gl
import copy as _copy
GREY='F2F2F2'; BLUE='E3EDF6'
_fills=b.styles.find(q('fills'))
def _fill_id(rgb):
    for i,f in enumerate(_fills):
        pf=f.find(q('patternFill'))
        if pf is not None and pf.get('patternType')=='solid':
            fg=pf.find(q('fgColor'))
            if fg is not None and fg.get('rgb')=='FF'+rgb: return i
    el=etree.fromstring(f'<fill xmlns="{q("x")[1:q("x").index("}")]}"><patternFill patternType="solid"><fgColor rgb="FF{rgb}"/><bgColor indexed="64"/></patternFill></fill>')
    _fills.append(el); _fills.set('count',str(len(_fills))); return len(_fills)-1
_xfs=b.styles.find(q('cellXfs')); _cache={}
BASE=b.style()
def _with_fill(sidx,rgb):
    key=(sidx,rgb)
    if key in _cache: return _cache[key]
    xf=_copy.deepcopy(_xfs[int(sidx)]); xf.set('fillId',str(_fill_id(rgb))); xf.set('applyFill','1')
    _xfs.append(xf); _xfs.set('count',str(len(_xfs))); _cache[key]=len(_xfs)-1; return _cache[key]
last_row=83
for r in range(1,last_row+1):
    for col in range(_ci('B'),_ci('N')+1):
        ref=f'{_gl(col)}{r}'; rgb=GREY if col<=_ci('F') else BLUE
        c=b.get_cell(S,ref)
        sidx=c.get('s') if (c is not None and c.get('s')) else str(BASE)
        if c is None: c=b.set_cell(S,ref,style=_with_fill(sidx,rgb))
        else: c.set('s',str(_with_fill(sidx,rgb)))
ws=b.sheet(S); cols=ws.find(q('cols'))
for el in list(cols): cols.remove(el)
for mn,mx,w in ((1,1,2.7109375),(2,2,58),(3,3,3),(4,14,9.7109375),(15,15,2.7109375),(16,16,8.7109375),(17,16384,8.7109375)):
    e=etree.SubElement(cols,q('col')); e.set('min',str(mn)); e.set('max',str(mx)); e.set('width',str(w)); e.set('style',str(BASE)); e.set('customWidth','1')

# ================= repoint Renewables =================
R='Renewables'; RMAP={'AD':'G','AE':'H','AF':'I','AG':'J','AH':'K','AI':'L'}
for rc,mc in RMAP.items():
    for rr,src in ((71,'45'),(74,'46'),(75,'47'),(77,'48'),(109,'44'),(141,'89')):
        cell=b.get_cell(R,f'{rc}{rr}'); sty=cell.get('s') if cell is not None else None
        b.set_cell(R,f'{rc}{rr}',formula=f"'RE Model'!{mc}{src}",style=sty)
for rc,mc in (('AJ','M'),('AK','N')):
    for rr,src in ((109,'44'),(141,'89')):
        cell=b.get_cell(R,f'{rc}{rr}'); sty=cell.get('s') if cell is not None else None
        b.set_cell(R,f'{rc}{rr}',formula=f"'RE Model'!{mc}{src}",style=sty)
n=0
# ================= delete RE_Hub =================
left=0
for p,x in b.sheets.items():
    for f in x.iter(q('f')):
        if f.text and 'RE_Hub' in f.text: left+=1
print('CEA formulas repointed',n,'remaining',left,[(c.getparent().get('r'),c.text) for x in b.sheets.values() for c in x.iter(q('f')) if c.text and 'RE_Hub' in c.text][:10])
sheets=b.wb.find(q('sheets')); el=[s for s in sheets if s.get('name')=='RE_Hub'][0]
RNS='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
rid=el.get(f'{{{RNS}}}id'); sheets.remove(el)
rel=[r for r in b.rels if r.get('Id')==rid][0]; tgt='xl/'+rel.get('Target').replace('/xl/','').lstrip('/'); b.rels.remove(rel)
for o in list(b.ct):
    if o.get('PartName')=='/'+tgt: b.ct.remove(o)
del b.files[tgt]; b.order.remove(tgt); b.sheets.pop(tgt,None)
# sheet index metadata
names=[s.get('name') for s in sheets]; ni=names.index(S)
dn=b.wb.find(q('definedNames'))
if dn is not None:
    for d in dn:
        if d.get('localSheetId') and int(d.get('localSheetId'))>=ni: d.set('localSheetId',str(int(d.get('localSheetId'))+1))
bv=b.wb.find(q('bookViews'))[0]; bv.set('activeTab',str(ni)); bv.set('firstSheet',str(max(0,ni-3)))
# RE_Change_Log
L='RE_Change_Log'; T760='760'
rows=[(28,'RE Model','new sheet','-','Solar and wind sections: MNRE capacity (linked), awards (linked to Renewables), oversizing 1.5x solar / 0.3x wind, execution 50/50 in year+2/+3 (solar) and 1/3 in year+2/+3/+4 (wind), feed block','Restores the original Renewables-sheet method (RE_Hub had dropped standalone solar awards and hybrid oversizing). FY27 = MNRE Apr-Nov run-rate.'),
      (29,'Renewables','AD71:AI77, AD109:AI109, AD141:AI141','RE_Hub links',"'RE Model' feed lines",'Renewables reads RE Model'),
      (30,'RE_CEA_UC','Q:R hybrid share','RE_Hub!$F$29',"'RE Model'!$D$94",'CEA list kept as cross-check (RE Model memo block)'),
      (31,'RE_Hub','sheet','-','deleted','Replaced by RE Model; no remaining references'),
      (32,'RE_CEA_UC','sheet','600 rows incl. C&I; FY due formula with No date','580 rows (20 C&I removed); undated rows FY29 in the row; dates mmm-yy','RE Model reads SUMIFS(MW, Type, FY due) only')]
for i,(no,*vals) in enumerate(rows):
    rr=31+i
    b.set_cell(L,f'B{rr}',value=no,style=T760)
    for c,v in zip('CDEFG',vals): b.set_cell(L,f'{c}{rr}',string=v,style=T760)
b.save(OUT); print('saved')
