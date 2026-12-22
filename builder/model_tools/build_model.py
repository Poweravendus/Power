import sys, openpyxl
sys.path.insert(0,'/tmp/claude-0/s/825975579187/scratchpad/patch'); sys.path.insert(0,'/tmp/claude-0/s/825975579187/scratchpad/link')
from xlsxpatch import Book, q
import linktools as LT
SRC='/tmp/claude-0/s/825975579187/scratchpad/rewire/India_Power_Demand_Supply_Model.xlsx'
DBV='/tmp/claude-0/s/825975579187/scratchpad/remodel/lo/India_Power_Sector_DataBase.xlsx'
OUT='/tmp/claude-0/s/825975579187/scratchpad/remodel/India_Power_Demand_Supply_Model.xlsx'
COLS=list('GHIJKLMN')
dv=openpyxl.load_workbook(DBV,data_only=True,keep_links=False,read_only=True)['RE Model']
vals={}
for r in (38,39,40,41,42,77):
    row=list(dv.iter_rows(min_row=r,max_row=r,min_col=7,max_col=14,values_only=True))[0]
    for c,v in zip(COLS,row): vals[f'{c}{r}']=v or 0
m=Book(SRC); U='Under Construction Power Plants'
idx=[i for i,v in LT.ext_links(m).items() if 'India_Power_Sector_DataBase' in v[2]][0]
for ref,v in vals.items(): LT.set_ext_cache(m,idx,'RE Model',ref,v,add_sheet=True)
mp={224:39,225:38,227:40,228:41,229:42}
for r,src in mp.items():
    st=m.get_cell(U,f'G{r}').get('s')
    for c in COLS: m.set_cell(U,f'{c}{r}',formula=f"'[{idx}]RE Model'!{c}{src}",style=st)
st=m.get_cell(U,'G263').get('s')
for c in COLS: m.set_cell(U,f'{c}263',formula=f"'[{idx}]RE Model'!{c}77/1000",style=st)
m.set_cell(U,'P222',string="<< Solar and wind additions read Power DB sheet 'RE Model' (feed rows 38-42 solar, 77 wind)",style=m.get_cell(U,'P222').get('s'))
rows=[]

# required coal PLF line (Model with Storage row 26)
W='Model with Storage'
lab_s=m.get_cell(W,'B25').get('s'); pct_s=m.get_cell(W,'AC25').get('s')
m.set_cell(W,'B26',string='Coal PLF required to meet energy demand',style=lab_s)
for c in ['AC','AD','AE','AF','AG','AH','AI','AJ']:
    p_=chr(ord(c[1])-1); prev='A'+p_ if c!='AA' else 'Z'
    m.set_cell(W,f'{c}26',formula=f'{c}196-{c}24/(1-$Y$279)/(AVERAGE({c}116,{prev}116)*8.76)',style=pct_s)
rows.append(('Model with Storage B26:AJ26','-','Coal PLF that closes the energy gap','Energy deficit read as extra coal generation: coal PLF + gap / (1-aux) / (avg coal capacity x 8.76)'))

# gas availability at evening peak: ~50% (MoP: ~10 GW gas in summer non-solar hours; Grid-India 25-Apr-26 ~9.1 GW)
gs=m.get_cell(W,'AC227').get('s')
m.set_cell(W,'AC227',value=0.5,style=m.get_cell(W,'AC134').get('s'))
for c in ['AD','AE','AF','AG','AH','AI','AJ']:
    p_='A'+chr(ord(c[1])-1)
    m.set_cell(W,f'{c}227',formula=f'{p_}227',style=gs)
ak=m.get_cell(W,'AK227')
m.set_cell(W,'AK227',string="<< FY27+: 50% of gas capacity at evening peak (~9.5 GW). MoP: ~10 GW of gas in summer non-solar hours (PIB, Mar-26); Grid-India 25-Apr-26 evening peak ~9.1 GW",style=ak.get('s') if ak is not None else None)
rows.append(('Model with Storage AC227:AJ227','35.8% (FY27 32.8%)','50%, held flat','Gas at evening peak: MoP ~10 GW in summer non-solar hours; Grid-India 25-Apr-26 ~9.1 GW'))

# Peak availability factors: FY27 calibrated to actual FY27 peaks; FY28+ follow the original model's year-on-year steps
COLS8=['AC','AD','AE','AF','AG','AH','AI','AJ']
prevc=lambda c:'A'+chr(ord(c[1])-1)
inp=m.get_cell(W,'AC134').get('s'); pct=m.get_cell(W,'AD229').get('s')
def stepped(rr,base,steps):
    m.set_cell(W,f'AC{rr}',value=base,style=inp)
    for c,st in zip(COLS8[1:],steps):
        m.set_cell(W,f'{c}{rr}',formula=f'{prevc(c)}{rr}'+(f'{st:+.0%}'.replace('+','+') if st else ''),style=pct)
# solar-hour factors: back to the ORIGINAL model's formulas (solar 55% -> 58%, coal = evening coal less 3-5 pts, others as original)
import openpyxl as _ox
_orig=_ox.load_workbook('/tmp/claude-0/s/825975579187/scratchpad/dsm/m.xlsx')['Model with Storage']
for rr in (210,211,212,214,216,217,218,219,220):
    for c in COLS8:
        m.set_cell(W,f'{c}{rr}',formula=str(_orig[f'{c}{rr}'].value).lstrip('='),style=pct)
# evening factors (except gas): back to the ORIGINAL model
for rr in (223,224,225,228,229,230,231,233):
    for c in COLS8:
        ov=_orig[f'{c}{rr}'].value
        if isinstance(ov,str) and ov.startswith('='): m.set_cell(W,f'{c}{rr}',formula=ov[1:],style=pct)
        else: m.set_cell(W,f'{c}{rr}',value=ov,style=inp if c=='AC' else pct)
ns=m.get_cell(W,'AK223').get('s')
m.set_cell(W,'AK210',string='<< Solar-hour peak: original method (solar 55%, 58% from FY29; coal = evening coal less 3-5 pts; gas 7%, hydro 39.6%, wind 20%, nuclear 73%)',style=ns)
m.set_cell(W,'AK223',string='<< Evening peak: original factors (coal by sector with annual steps, hydro 57%, wind 47%); gas 50% (row 227)',style=ns)
# Option B (22-Dec-26): evening coal availability eases 1 pt a year to FY31, then flat (was -4/-2 pt steps)
for rr in (223,224,225):
    for c in COLS8[1:]:
        step='-1%' if c in ('AD','AE','AF','AG') else ''
        m.set_cell(W,f'{c}{rr}',formula=f'{prevc(c)}{rr}{step}',style=pct)
m.set_cell(W,'AK223',string='<< Evening peak: coal by sector FY27 as original, then -1 pt a year to FY31 and flat (tight market keeps plants available); hydro 57%, wind 47%; gas 50% (row 227)',style=ns)
rows.append(('Model with Storage AD223:AJ225','Central -4/-4/-2, State -2/-2/-2, Private -4/-2/-2 pt steps','-1 pt a year FY28-FY31 for each sector, flat after','User call (Option B): coal stays available at the evening peak in tight years; FY06-10 coal PLF was 74-79%'))
rows.append(('Model with Storage AC223:AJ231 (evening)','Grid-controller 2022 factors with annual steps','Original factors kept (evening and solar-hour); only gas evening changed to 50%','Original model peak factors retained'))


# Energy PLF: FY27 as per YTD trend (unchanged); FY28 solar 18% +2 pts to 23% (old model max), wind 24% flat
_inp=m.get_cell(W,'AC134').get('s'); _pct=m.get_cell(W,'AE202').get('s')
m.set_cell(W,'AC202',formula='AB202+1.1%',style=m.get_cell(W,'AC202').get('s')); m.set_cell(W,'AD202',value=0.18,style=_inp); m.set_cell(W,'AD201',value=0.24,style=_inp)
for c in COLS8[2:]:
    m.set_cell(W,f'{c}202',formula=f'MIN({prevc(c)}202+2%,23%)',style=_pct)
    m.set_cell(W,f'{c}201',formula=f'{prevc(c)}201',style=_pct)
m.set_cell(W,'AK202',string='<< FY27 as per YTD trend, FY26 +1.1 pts (16.7%); FY28 18%, +2 pts a year, capped at 23% (old model max)',style=ns)
m.set_cell(W,'AK201',string='<< FY27 as per YTD trend (22.3%); FY28 onwards 24%, held flat',style=ns)
rows.append(('Model with Storage AD201:AJ202','Solar +0.5pt to 19%; wind 5-yr avg 20.4%','FY27 YTD trend; FY28 solar 18% +2pt to 23%, wind 24% flat','User call: PLFs toward old model levels from FY28'))

# Coal FY28 ~70%: State and Private held at FY27 YTD level in FY28; FY29 re-anchored so FY29+ unchanged
for ref,fml in (('AD194','AC194'),('AD195','AC195'),('AE194','AB194+4%'),('AE195','AB195')):
    m.set_cell(W,ref,formula=fml,style=m.get_cell(W,ref).get('s'))
m.set_cell(W,'AK196',string='<< FY28: State and Private held at FY27 YTD level (coal ~70%); FY29 onward as before',style=ns)
rows.append(('Model with Storage AD194:AE195','FY28 State FY26+2%, Private = FY26','FY28 State and Private = FY27 YTD level; FY29 re-anchored to FY26 base','User call: FY28 coal ~70% to close the FY28 energy gap'))
# BESS FY28: remove the +5,000 MW calibration -> purely from BESS Database
c185=m.get_cell(W,'AD185'); f185=c185.find(q('f')).text
assert f185.endswith('+5000'), f185
m.set_cell(W,'AD185',formula=f185[:-5],style=c185.get('s'))
ak=m.get_cell(W,'AK185')
m.set_cell(W,'AK185',string='<< Row 185 FY27-FY32 from India BESS Database (BESS Estimates row 51); FY33-FY34 typed',style=ak.get('s') if ak is not None else None)
rows.append(('Model with Storage AD185',"='[3]BESS Estimates'!H51+5000","='[3]BESS Estimates'!H51",'FY28 BESS +5,000 MW calibration removed; BESS purely from BESS Database'))


# Nuclear (22-Dec-26, user approved): PFBR added FY28; Kudankulam 3 FY29, 4 FY30 (buffer 12 months on CEA dates instead of 36)
from openpyxl.formula.translate import Translator as _Tr
from openpyxl.utils import get_column_letter as _gl
import re as _re2
UCS2='Under Construction Power Plants'
_ucf=_ox.load_workbook(SRC)[UCS2]
for ci in range(13, 33):
    col=_gl(ci); v=_ucf[f'{col}183'].value
    if isinstance(v,str) and v.startswith('='):
        m.set_cell(UCS2,f'{col}184',formula=_Tr(v,origin=f'{col}183').translate_formula(f'{col}184')[1:],style=m.get_cell(UCS2,f'{col}183').get('s'))
for col,val in (('B','Central'),('C','Tamil Nadu'),('D','BHAVINI'),('E','Prototype Fast Breeder Reactor, Kalpakkam'),('G','PFBR')):
    m.set_cell(UCS2,f'{col}184',string=val,style=m.get_cell(UCS2,f'{col}183').get('s'))
m.set_cell(UCS2,'H184',value=500,style=m.get_cell(UCS2,'H183').get('s'))
import datetime as _dt
m.set_cell(UCS2,'K184',value=(_dt.date(2026,12,31)-_dt.date(1899,12,30)).days,style=m.get_cell(UCS2,'K183').get('s'))
m.set_cell(UCS2,'L184',formula='K184+30*9',style=m.get_cell(UCS2,'L183').get('s'))
m.set_cell(UCS2,'L174',formula='K174+30*12',style=m.get_cell(UCS2,'L174').get('s'))
m.set_cell(UCS2,'L175',formula='K175+30*12',style=m.get_cell(UCS2,'L175').get('s'))
for ci in range(7, 15):
    col=_gl(ci); v=_ucf[f'{col}261'].value
    if isinstance(v,str): m.set_cell(UCS2,f'{col}261',formula=_re2.sub(r'([A-Z]+)173:([A-Z]+)183', r'\g<1>173:\g<2>184', v[1:]),style=m.get_cell(UCS2,f'{col}261').get('s'))
for ref,fml in (('L176','K176+30*24'),('L177','K177+30*24'),('L178','DATE(2032,9,30)'),('L179','DATE(2033,9,30)'),('L182','DATE(2032,11,30)'),('L183','DATE(2033,5,31)')):
    m.set_cell(UCS2,ref,formula=fml,style=m.get_cell(UCS2,ref).get('s'))
m.set_cell(W,'AK120',string='<< Nuclear: RAPP-8 and PFBR FY28, Kudankulam-3 FY29, Kudankulam-4 FY30, Kudankulam 5-6 FY32-33, Gorakhpur 1-2 and Mahi Banswara 1-2 FY33-34 (Nuclear_Database.xlsx)',style=ns)
rows.append(('UC L174:L175, row 184, row 261','KKNPP-3/4 CEA+36 months (FY31/FY32); PFBR not in list','KKNPP-3 FY29, KKNPP-4 FY30 (CEA+12 months); PFBR 500MW FY28; KKNPP-5/6 FY32/33, GHAVP-1/2 FY33/34, MBRAPP-1/2 FY33/34','User approved: nuclear dates from Nuclear_Database (minister 2026-27, parl. committee 2030; PFBR criticality Apr-26)'))
# ---------- Clean-up (21-Dec-26) ----------
import re as _re
_o=_ox.load_workbook('/tmp/claude-0/s/825975579187/scratchpad/dsm/m.xlsx',data_only=True)['Model without Storage']
CH='Charts'
_mp={258:259,259:260,260:261,261:262,262:263,266:267}
for rr in range(39,45):
    for ci in range(4,40):
        from openpyxl.utils import get_column_letter as _gl
        ref=f'{_gl(ci)}{rr}'; c=m.get_cell(CH,ref)
        if c is None: continue
        f=c.find(q('f'))
        if f is None or f.text is None or 'Model without Storage' not in f.text: continue
        nt=_re.sub(r"'Model without Storage'!(\$?[A-Z]+\$?)(\d+)",lambda mm:f"'Model with Storage'!{mm.group(1)}{_mp[int(mm.group(2))]}",f.text)
        m.set_cell(CH,ref,formula=nt,style=c.get('s'))
for ci in range(11,22):
    ref=f'{_gl(ci)}57'; c=m.get_cell(CH,ref); f=c.find(q('f')).text
    mm=_re.match(r"'Model without Storage'!([A-Z]+)382(.*)",f)
    val=_o[f'{mm.group(1)}382'].value or 0
    m.set_cell(CH,ref,formula=f'{val}{mm.group(2)}',style=c.get('s'))
for ref in ('F61','S103'): m.clear_cell(CH,ref)
# Model with Storage: dead references / empty-year divisions
for ref in ['A379']+[f'{_gl(ci)}474' for ci in range(26,33)]+[f'{_gl(ci)}465' for ci in range(17,26)]:
    m.clear_cell(W,ref)
# round-trip efficiency also defined for FY24-26 (removes #DIV/0 in history columns)
for col in ('Z','AA','AB'):
    m.set_cell(W,f'{col}133',formula='$AC133',style=m.get_cell(W,'AC133').get('s'))
    m.set_cell(W,f'{col}134',formula='$AC134',style=m.get_cell(W,'AC134').get('s'))
m.set_cell(W,'B133',string='Round-trip efficiency - Pumped Storage Hydro',style=m.get_cell(W,'B133').get('s'))
m.set_cell(W,'B134',string='Round-trip efficiency - Battery Energy Storage',style=m.get_cell(W,'B134').get('s'))
# UC: dead references in old blocks
UCS='Under Construction Power Plants'
for ref in ('AB319','AC319','AB320','AC320','AB322','AC322','D357','E357','F357','D361','E361','F361','D362','E362','F362'):
    m.clear_cell(UCS,ref)
# Charts with Storage BU/BV: efficiency now defined in history -> no change needed
rows.append(('Clean-up','Model without Storage, Charts without storage, Sheet4; #REF! cells','Sheets deleted; Charts rows 39-44 -> Model with Storage (same history), row 57 typed govt forecast; dead #REF! cells cleared; Sheet1 renamed Thermal Equipment','Model clean-up before freeze'))
C='Change_Log'
rows+=[('G224:N229, G263:N263',"[DB]RE_Hub block H","[DB]'RE Model' feed rows 38-42 (solar), 77 (wind)","Solar/wind from RE Model: CEA under-construction list + new awards (2-yr lag), oversizing 1.5x/0.3x on both, build rate 29%->50% solar, 24%->35% wind")]
cl=openpyxl.load_workbook(SRC)['Change_Log']
last=max(r for r in range(1,cl.max_row+300) if cl.cell(r,2).value is not None)
n0=cl.cell(last,2).value
for i,(cell,old,new,why) in enumerate(rows):
    r=last+1+i
    for c,v,s in (('B',n0+1+i,'468'),('C',U,'421'),('D',cell,'421'),('E',old,'469'),('F',new,'469'),('G',why,'421'),('H','User, 21-Dec-26','421'),('I','21-Dec-2026','421')):
        if isinstance(v,int): m.set_cell(C,f'{c}{r}',value=v,style=s)
        else: m.set_cell(C,f'{c}{r}',string=v,style=s)
m.save(OUT); print('ok',idx,last)
