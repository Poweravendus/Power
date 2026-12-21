import sys, re
sys.path.insert(0,'/tmp/claude-0/s/825975579187/scratchpad/patch'); sys.path.insert(0,'/tmp/claude-0/s/825975579187/scratchpad/link')
from xlsxpatch import Book
from linktools import *
P='/home/user/Power/CI_Database_1_v2.xlsx'
b=Book(P)
names=[s.get('name') for s in b.wb.find(q('sheets'))]
frozen=[]
for sh in names:
    sd=b.sheet(sh).find(q('sheetData'))
    refs=[c.get('r') for c in sd.iter(q('c')) if c.find(q('f')) is not None and re.search(r'\[\d+\]', c.find(q('f')).text or '')]
    for r,f,v in freeze(b, sh, refs): frozen.append((sh,r,f,v))
# any external refs left anywhere?
left=[(sh,c.get('r')) for sh in names for c in b.sheet(sh).find(q('sheetData')).iter(q('c')) if c.find(q('f')) is not None and re.search(r'\[\d+\]', c.find(q('f')).text or '')]
assert not left, left[:5]
n=remove_all_links(b)
# change log rows
L='Change_Log'; sd=b.sheet(L).find(q('sheetData'))
last=max(int(r.get('r')) for r in sd.findall(q('row')))
t=b.style()
from collections import defaultdict
grp=defaultdict(list)
for sh,r,f,v in frozen: grp[(sh, re.search(r'\[(\d+)\]',f).group(1))].append(r)
src={'1':'India Power Sector_DataBase.xlsx','2':'C&I Database_ketan.xlsx','3':'India - Power Demand Supply Model_2.xlsx'}
i=last
for (sh,k),rs in grp.items():
    i+=1
    row=[str(i-3),sh,f'{rs[0]}..{rs[-1]} ({len(rs)} cells)','link to '+src.get(k,k),'value (cached)','Back-link frozen to its last value so data flows one way (C&I DB feeds the Power DB / model, never pulls from them). Linking plan, 21-Dec-26','Claude (user asked for one-prompt linking)','21-Dec-2026']
    for j,x in enumerate(row): b.set_cell(L, f'{"BCDEFGHI"[j]}{i}', string=x, style=t)
b.save(P)
print('frozen',len(frozen),'links removed',n, {k:len(v) for k,v in grp.items()})
