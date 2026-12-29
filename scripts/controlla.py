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
