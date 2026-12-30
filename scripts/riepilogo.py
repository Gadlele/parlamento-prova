"""Conti finali su tutti gli atti (dati aperti più resoconti): statistiche del governo e attività di ogni eletto. Uso: python riepilogo.py CARTELLA_DATI"""
import sys,os,shutil,json,glob,re,unicodedata,statistics as S,collections as C
from datetime import date,timedelta
D=sys.argv[1]; J=lambda p:json.load(open(D+'/'+p)); dt=lambda s:date(int(s[:4]),int(s[4:6]),int(s[6:8]))
def scrivi(o,p): json.dump(o,open(D+'/'+p+'.tmp','w'),ensure_ascii=False,separators=(',',':')); os.replace(D+'/'+p+'.tmp',D+'/'+p)
P=[];R={}
for f in sorted(glob.glob(D+'/g/*.json')):
  m=os.path.basename(f)[:6]; x=json.load(open(f)); P+=[[m+q[0]]+q[1:] for q in x['p']]
  for q in x['r']: R[q[2],q[1]]=m+q[0]
V=J('v/domande.json'); ultimo=V['al']
if os.path.exists(D+'/testi_camera.json'): ultimo=max(ultimo,J('testi_camera.json').get('al',''))
A=[dict(sen=q[2]=='S',m=q[4] or 'Altri',d=q[0],e=R.get((q[2],q[1]),'') if q[7]=='r' else '',st=q[7]) for q in P if q[3]=='i' and re.match(r'4[-/]',q[1])]
def stat(X):
  r=[w for w in X if w['st']=='r']; t=[(dt(w['e'])-dt(w['d'])).days for w in r if w['e']]
  return dict(n=len(X),r=len(r),o=sum(w['st']=='o' for w in X),x=sum(w['st']=='x' for w in X),t=round(S.median(t)) if t else None)
lim=dt(ultimo)-timedelta(180); sem=lambda d:d[:4]+('-1' if d[4:6]<'07' else '-2')
def andamento(X):
  T=C.defaultdict(lambda:[0,0])
  for w in X:
    if dt(w['d'])<=lim: z=T[sem(w['d'])]; z[0]+=1; z[1]+=bool(w['e'] and (dt(w['e'])-dt(w['d'])).days<=180)
  return [[k,*T[k]] for k in sorted(T) if T[k][0]>=20]
ST={}
for k,f in(('tutte',lambda w:1),('camera',lambda w:not w['sen']),('senato',lambda w:w['sen'])):
  X=[w for w in A if f(w)]; B=C.defaultdict(list)
  for w in X: B[w['m']].append(w)
  ST[k]=dict(stat(X),a=andamento(X),m=[dict(stat(v),a=andamento(v),k=m) for m,v in B.items() if len(v)>=30 and m!='Altri'])
ST['al']=ultimo; ST['base']=V.get('base',V['tutte']['n']); scrivi(ST,'v/domande.json')
# per ogni eletto: domande al governo di cui è primo firmatario (interrogazioni e interpellanze) e quante hanno avuto risposta
nz=lambda x:''.join(c if c.isalnum() else ' ' for c in unicodedata.normalize('NFD',x.lower()) if not unicodedata.combining(c)).split()
N=C.defaultdict(lambda:[0,0]); Q=C.defaultdict(list)
for q in P:
  if q[3] in 'ip': z=N[q[2],q[5]]; z[0]+=1; z[1]+=q[7]=='r'; Q[q[2],q[5]].append([q[0],q[1],q[3],q[4],q[7],R.get((q[2],q[1]),'') if q[7]=='r' else '',q[8]])
E=[(p[2],nz(p[0]),nz(p[1]),str(p[11])) for p in J('v/persone.json')]; at={}; persi=0; F=C.defaultdict(list); X=set()
for (ramo,chi),(n,r) in N.items():
  w=nz(chi); c=[e for e in E if e[0]==ramo and w[:len(e[1])]==e[1]]
  if len(c)>1: c=[e for e in c if set(w[len(e[1]):])&set(e[2])] or c
  if len(c)>1: c=[e for e in c if w[len(e[1]):]==e[2]]
  if len(c)!=1: persi+=n; continue
  k=ramo+c[0][3]
  if k not in at: # nome della pagina personale, stabile nel tempo: camera-cognome-nome
    f='-'.join(['camera' if ramo=='C' else 'senato',*c[0][1],*c[0][2]]); f=f if f not in X else f+'-2'; X.add(f); at[k]=[0,0,f]
  z=at[k]; z[0]+=n; z[1]+=r; F[z[2]]+=Q[ramo,chi]
# un file per eletto con tutte le sue domande: data, numero, tipo, ministero, stato, data della risposta, testo
shutil.rmtree(D+'/v/p',ignore_errors=True); os.makedirs(D+'/v/p')
for f,L in F.items(): scrivi(sorted(L,key=lambda q:(q[0],q[1]),reverse=True),f'v/p/{f}.json')
scrivi(at,'v/attivita.json'); print('Riepilogo al',ultimo,'-',len(A),'interrogazioni scritte;',len(at),'eletti con domande, atti senza eletto riconosciuto',persi)
