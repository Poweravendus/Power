"""All series for Part 1-2 slides, read from India_Power_Sector_DataBase.xlsx."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/825975579187/scratchpad')
from mdb import *
MON=list(row("Supply Demand",9)[2].keys())
def M(sheet,r): return row(sheet,r)[2]
def F(sheet,r): return row(sheet,r)[1]
def idx(k): return MON.index(k)
def window(m,end,n): i=idx(end); return [m[k] for k in MON[i-n+1:i+1]]
def ytd_sum(m,end='Nov-26',n=8):
    i=idx(end); return sum(m[k] or 0 for k in MON[i-n+1:i+1]), sum(m[k] or 0 for k in MON[i-n-11:i-11])
OUT={}
# ---------------- Demand ----------------
FYS=[f"FY{y}" for y in range(15,27)]
bd=F("Supply Demand",9); bm=M("Supply Demand",9); pk=F("Supply Demand",5); pm=M("Supply Demand",5)
c,p=ytd_sum(bm)
OUT['base_annual']=dict(cats=[f.replace('FY','FY') for f in FYS]+['8MFY27'],vals=[bd[f]/1000 for f in FYS]+[c/1000],
    g=[bd[f]/bd[f"FY{int(f[2:])-1:02d}"]-1 for f in FYS]+[c/p-1])
L24=MON[idx('Dec-24'):idx('Nov-26')+1]
OUT['base_monthly']=dict(cats=L24,vals=[bm[k]/1000 for k in L24],g=[bm[k]/bm[MON[idx(k)-12]]-1 for k in L24])
pky=max(pm[k] for k in MON[idx('Apr-26'):idx('Nov-26')+1]); pkp=max(pm[k] for k in MON[idx('Apr-25'):idx('Nov-25')+1])
OUT['peak_annual']=dict(cats=FYS+['8MFY27'],vals=[pk[f] for f in FYS]+[pky],g=[pk[f]/pk[f"FY{int(f[2:])-1:02d}"]-1 for f in FYS]+[pky/pk['FY26']-1])
OUT['peak_monthly']=dict(cats=L24,vals=[pm[k] for k in L24],g=[pm[k]/pm[MON[idx(k)-12]]-1 for k in L24])
# deficit
pdm=M("Supply Demand",11); edm=M("Supply Demand",12); pmet=M("Supply Demand",6)
FYD=[f"FY{y:02d}" for y in range(8,27)]
pd_=F("Supply Demand",11); ed_=F("Supply Demand",12)
OUT['deficit_annual']=dict(cats=FYD,peak=[-pd_[f] for f in FYD],energy=[-ed_[f] for f in FYD])
OUT['deficit_monthly']=dict(cats=L24,peak_gw=[(pm[k]-pmet[k]) for k in L24],peak_pct=[-pdm[k] for k in L24],energy_pct=[-edm[k] for k in L24])
# regions & states
ws=WB["Supply Demand"]
states={}
for r in range(48,95):
    name=ws.cell(r,1).value or ws.cell(r,2).value or ws.cell(r,3).value
    if not name or name=='Others': continue
    states[name]=r
OUT['states']={}
for n,r in states.items():
    fy=F("Supply Demand",r); m=M("Supply Demand",r)
    c,p=ytd_sum(m)
    OUT['states'][n]=dict(fy26=fy['FY26'],fy25=fy['FY25'],ytd=c,ytdp=p)
# ---------------- Capacity ----------------
def capv(sheet,r,per):
    _,fy,m,_,_=row(sheet,r)
    if per=='FY25': return m['Mar-25']            # FY25 annual column holds Apr-25 values -> use Mar-25
    return (fy.get(per) if per.startswith('FY') else m.get(per)) or 0
PER=[f"FY{y}" for y in range(16,27)]+['Oct-26']
S={'Coal & Lignite':("India - Installed Capacity",5),'Gas':("India - Installed Capacity",6),'Hydro':("India - Installed Capacity",8),
   'Nuclear':("India - Installed Capacity",9),'Solar':("Renewables",10),'Wind':("Renewables",6),'RE':("India - Installed Capacity",10),
   'Diesel':("India - Installed Capacity",7),'Total':("India - Installed Capacity",11)}
C={k:[capv(s,r,p)/1000 for p in PER] for k,(s,r) in S.items()}
C['Other RE']=[t-s-w for t,s,w in zip(C['RE'],C['Solar'],C['Wind'])]
C['Gas & Diesel']=[g+d for g,d in zip(C['Gas'],C['Diesel'])]
OUT['cap']=dict(cats=[p if p!='Oct-26' else 'Oct-26' for p in PER],**C)
OUT['nonfossil']=[(h+n+r)/t for h,n,r,t in zip(C['Hydro'],C['Nuclear'],C['RE'],C['Total'])]
# additions FY17..FY26 + 7MFY27 vs 7MFY26 (Apr-Oct); FY26 coal & gas exclude Apr-25 CEA reclassification
def add_series(k):
    v=C[k]; a=[v[i]-v[i-1] for i in range(1,len(v)-1)]
    return a
ADD={k:add_series(k) for k in ['Coal & Lignite','Gas','Hydro','Nuclear','Solar','Wind','Other RE']}
recl={}
for k,(s,r) in [('Coal & Lignite',S['Coal & Lignite']),('Gas',S['Gas'])]:
    m=row(s,r)[2]; recl[k]=(m['Apr-25']-m['Mar-25'])/1000
    ADD[k][-1]-=recl[k]                                   # FY26 = Mar-26 - Apr-25
OUT['recl']=recl
OUT['add']=dict(cats=[f"FY{y}" for y in range(17,27)],**ADD)
def ytd_add(sheet,r,a,b): m=row(sheet,r)[2]; return ((m[b] or 0)-(m[a] or 0))/1000
YT={}
for k in ['Coal & Lignite','Gas','Hydro','Nuclear','Solar','Wind','RE']:
    s,r=S[k]; YT[k]=(ytd_add(s,r,'Mar-26','Oct-26'), ytd_add(s,r,'Mar-25','Oct-25'))
YT['Coal & Lignite']=(YT['Coal & Lignite'][0], YT['Coal & Lignite'][1]-recl['Coal & Lignite'])
YT['Gas']=(YT['Gas'][0], YT['Gas'][1]-recl['Gas'])
YT['Other RE']=(YT['RE'][0]-YT['Solar'][0]-YT['Wind'][0], YT['RE'][1]-YT['Solar'][1]-YT['Wind'][1])
OUT['ytd_add']=YT
# ownership (FY25; FY26 RE ownership missing in DB)
own={}
for src,rows in {'Coal':(19,20,21),'Gas':(23,24,25),'Hydro':(35,36,37),'Nuclear':(39,40,41),'Renewables':(43,44,45),'Total':(47,48,49)}.items():
    own[src]={y:[(F("India - Installed Capacity",r).get(y) or 0)/1000 for r in rows] for y in ('FY16','FY20','FY24','FY25')}
OUT['own']=own
# ---------------- Generation ----------------
GY=[f"FY{y}" for y in range(16,27)]
gen={'Coal & Lignite':F("Generation",8),'Gas':F("Generation",11),'Nuclear':F("Generation",18),'Hydro':F("Generation",19),
     'RE':F("Generation",26),'Solar':F("Renewables",41),'Wind':F("Renewables",37),'Bhutan':F("Generation",25),'Total':F("Generation",27)}
G={k:[(v.get(y) or 0)/1000 for y in GY] for k,v in gen.items()}
G['Other RE']=[r-s-w for r,s,w in zip(G['RE'],G['Solar'],G['Wind'])]
gm={'Coal & Lignite':[M("Generation",9),M("Generation",10)],'Gas':[M("Generation",11)],'Nuclear':[M("Generation",18)],'Hydro':[M("Generation",19)],
    'RE':[M("Generation",26)],'Total':[M("Generation",27)],'Solar':[M("Renewables",41)],'Wind':[M("Renewables",37)]}
def gsum(k,end,n): 
    c=p=0
    for m in gm[k]:
        a,b=ytd_sum(m,end,n); c+=a; p+=b
    return c/1000,p/1000
GYTD={k:gsum(k,'Nov-26',8) for k in ['Coal & Lignite','Gas','Nuclear','Hydro','RE','Total']}
GYTD7={k:gsum(k,'Oct-26',7) for k in ['Solar','Wind','RE']}
OUT['gen']=dict(cats=GY,**G); OUT['gen_ytd']=GYTD; OUT['gen_ytd7']=GYTD7
# CUF/PLF FY16..FY26: gen / (avg capacity * 8760)
def avgcap(k,i):
    v=C[k]; return (v[i]+v[i-1])/2 if i>0 else v[i]
PLF={}
coalplf=F("PLFs",9); PLF['Coal & Lignite']=[coalplf[y] for y in GY]
for k in ['Gas','Hydro','Nuclear','Solar','Wind']:
    PLF[k]=[None]+[G[k][i]*1000/(avgcap(k,i)*8760) for i in range(1,len(GY))]
OUT['plf']=dict(cats=GY,**PLF)
OUT['re_share_gen']=[r/t for r,t in zip(G['RE'],G['Total'])]
OUT['nf_share_gen']=[(r+h+n)/t for r,h,n,t in zip(G['RE'],G['Hydro'],G['Nuclear'],G['Total'])]
if __name__=='__main__':
    import json
    def rnd(x):
        if isinstance(x,float): return round(x,3)
        if isinstance(x,list): return [rnd(i) for i in x]
        if isinstance(x,dict): return {k:rnd(v) for k,v in x.items()}
        if isinstance(x,tuple): return tuple(rnd(i) for i in x)
        return x
    for k,v in OUT.items():
        if k=='states': continue
        print(k, json.dumps(rnd(v))[:900])
    top=sorted(OUT['states'].items(), key=lambda kv: -(kv[1]['fy26'] or 0))[:20]
    for n,v in top: print('STATE',n, round(v['fy26']/1000,1), round(v['fy26']/v['fy25']-1,3), round(v['ytd']/v['ytdp']-1,3))
