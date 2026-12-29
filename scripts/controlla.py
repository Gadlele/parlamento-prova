import json,sys,glob,collections as C,random,re
D=sys.argv[1]; S=json.load(open(D+'/testi_camera.json')); V={}; R={}
for p in glob.glob(D+'/g/*.json'):
  x=json.load(open(p)); m=p[-11:-5]
  for q in x['p']:
    if q[2]=='C' and q[3]!='o': V[q[1].replace('/','-')]=[m+q[0]]+q[3:8]
  for q in x['r']:
    if q[2]=='C': R[q[1].replace('/','-')]=m+q[0]
N=S['n']; random.seed(1); nz=lambda s:sorted(re.sub(r'\W',' ',s.lower()).split())
co=[i for i in N if i in V]; print('APERTE veri',len(V),'ricavati',len(N),'comuni',len(co),'solo nei PDF',sorted(set(N)-set(V))[-15:])
for j,nome in enumerate(('data','tipo','ministero','firma','gruppo')):
  z=[i for i in co if (nz(N[i][j])!=nz(V[i][j]) if j==3 else N[i][j]!=V[i][j])]; print('APERTE',nome,'diversi',len(z)); print('NO',[(i,N[i][j],V[i][j]) for i in random.sample(z,min(12,len(z)))])
print('APERTE per tipo mancanti',C.Counter(i[0] for i in V if i not in N),'di',C.Counter(i[0] for i in V))
print('APERTE mancanti ultimi 3 mesi',C.Counter(i[0] for i,v in V.items() if i not in N and v[0]>='202610'),'su',sum(v[0]>='202610' for v in V.values()))
r4=[i for i in R if i[0]=='4']; q=S['ris']; print('APERTE risposte vere 4-',len(r4),'ricavate',len(q),'comuni',len(set(q)&set(r4)),'stessa data',sum(q[i]==R[i] for i in set(q)&set(r4)),'solo PDF',[(i,q[i],V.get(i,['?'])[-1]) for i in sorted(set(q)-set(R))[-12:]])
z=[i for i in set(q)&set(r4) if q[i]!=R[i]]; print('NO date risposte',[(i,q[i],R[i]) for i in z[:10]]); print('NO perse',[(i,R[i]) for i in sorted(set(r4)-set(q))[-12:]])
from importlib.machinery import SourceFileLoader
import subprocess,os
def T(n):
  src=open('scripts/testi_camera.py').read(); a=src[src.index("TESTATA="):src.index("def frase")]; g={'re':re,'subprocess':subprocess,'html':__import__('html')}; exec(a,g); return g['leggi'](sys.argv[2]+'/%04d.pdf'%n)[0]
sn=lambda s:nz(s)[0:]
vere=[i for i in co if not set(nz(N[i][3]))&set(nz(V[i][3]))]; print('APERTE firme davvero diverse',len(vere)); print('NO',[(i,N[i][3],V[i][3]) for i in vere[:25]])
miss=[i for i,v in V.items() if i not in N and i[0] in '45' and v[0]>='202610']; n0=0
for n in range(767,700,-1):
  try: t=T(n)
  except Exception: continue
  for i in miss:
    k=t.find('('+i+')')
    if k<0 or n0>9: continue
    n0+=1; b=t[max(0,t.rfind('* * *',0,k)):k+30]; j=b.rfind('Al Min'); j=j if j>=0 else 0
    print('NO',i,V[i][3],V[i][2],'>>',repr(b[max(0,j-160):j+130]),'...',repr(b[-60:]))
  if n in (755,756,757,758,745,746,747): 
    for m in list(re.finditer(r'RISPOSTA|Risposta\.',t))[:2]: print('NO RISP',n,repr(t[max(0,m.start()-350):m.start()+200]))
    if n==756: print('NO coda',repr(t[-900:]))
print('NO miss trovati',sum(1 for _ in miss))
for i in ('4-09417','4-09351','4-09236'):
  for n in range(767,700,-1):
    try: t=T(n)
    except Exception: continue
    for m in re.finditer(re.escape(i),t): print('NO dove',i,n,repr(t[max(0,m.start()-200):m.start()+260]))
