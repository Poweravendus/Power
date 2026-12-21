import sys, re
sys.path.insert(0,'/tmp/claude-0/s/825975579187/scratchpad/patch'); sys.path.insert(0,'/tmp/claude-0/s/825975579187/scratchpad/link')
from xlsxpatch import Book
from linktools import *
import openpyxl
SRC='/tmp/claude-0/s/825975579187/scratchpad/patch/out_v2s5.xlsx'; OUT='/home/user/Power/India_Power_Sector_DataBase_v2.xlsx'
b=Book(SRC)
L=ext_links(b)
idx={k:v for k,v in L.items()}
find=lambda s: [k for k,(p,rp,t) in L.items() if s.lower() in t.lower().replace('%20',' ').replace('&amp;','&')]
ci_idx=find('C&I Database.xlsx'); print('C&I link idx', ci_idx, [L[k][2] for k in ci_idx])
assert len(ci_idx)==1; ci_idx=ci_idx[0]
R='Renewables'
groups=[('AD71:AI71','Demand-Supply Model_2 (back-link)'),('AD74:AI75','Demand-Supply Model_2 (back-link)'),('AD77:AI77','Demand-Supply Model_2 (back-link)'),
        ('U150:X150','Demand-Supply Model_Bear'),('W151:X152','Demand-Supply Model_Bear'),
        ('AD82:AI83','Renewables_Master (old award-lag inputs)'),('AD114:AI115','Renewables_Master (old award-lag inputs)'),
        ('R82:AC83','Renewable_All Bids Master (award history)'),('R114:AC114','Renewable_All Bids Master (award history)')]
log=[]
for rng,src in groups:
    fr=freeze(b,R,cells_in(rng))
    log.append((R,rng,f'links to {src} ({len(fr)} cells)','values (cached)','Frozen so data flows one way; these rows no longer drive RE (RE_Hub does). Linking plan 21-Dec-26'))
old=set_link_target(b, ci_idx, 'CI_Database.xlsx')
log.append(('(external link)',f'link #{ci_idx}',old,'CI_Database.xlsx','C&I link repointed to the clean file name (same folder)'))
ciw=openpyxl.load_workbook('/home/user/Power/CI_Database_1_v2.xlsx',data_only=True)['Captive']
H='RE_Hub'
green=b.style(color='008000', fmt='#,##0_);(#,##0)')
for hc,cc in zip('FGHIJKLM',['AD','AE','AF','AG','AH','AI','AJ','AK']):
    for hr,cr in ((21,46),(25,47)):
        b.set_cell(H,f'{hc}{hr}',formula=f"'[{ci_idx}]Captive'!{cc}{cr}",style=green)
        set_ext_cache(b, ci_idx, 'Captive', f'{cc}{cr}', ciw[f'{cc}{cr}'].value)
log.append((H,'F21:M21, F25:M25','typed C&I values','=CI_Database Captive AD46:AK46 / AD47:AK47 (green = link)','C&I solar and wind now linked from the C&I Database (one way)'))
b.set_cell(H,'N21',string='<< Linked to CI_Database.xlsx, Captive row 46 (green); row 25 = Captive row 47',style=b.style(italic=True,color='7F7F7F'))
# append to RE_Change_Log
CL='RE_Change_Log'; sd=b.sheet(CL).find(q('sheetData')); last=max(int(r.get('r')) for r in sd.findall(q('row'))); t=b.style()
for i,(sh,cell,o,n,why) in enumerate(log,start=1):
    for j,x in enumerate([str(last-3+i),sh,cell,o,n,why]): b.set_cell(CL,f'{gl(2+j)}{last+i}',string=x,style=t)
b.save(OUT); print('saved; log rows',len(log))
