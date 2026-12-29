"""Interrogazioni e altri atti: dal file ufficiale della Camera (aic-19.rdf) ai dati del sito.
Uso: python interrogazioni.py CARTELLA_DATI [FILE.zip|FILE.rdf]
Senza file prova a scaricarlo da dati.camera.it. Se il sito rifiuta o non risponde, esce con codice 3
e i dati esistenti restano come sono: non si aggira mai un rifiuto."""
import sys,os,re,json,html,io,zipfile,unicodedata,urllib.request,urllib.error,statistics as S,collections as C
from datetime import date,timedelta
OUT=sys.argv[1]; Q=os.path.dirname(os.path.abspath(__file__))+'/../config/'
URL=os.environ.get('AIC_URL','https://dati.camera.it/ocd/dump/aic-19_rdf.zip')
def apri():
  if len(sys.argv)>2: b=open(sys.argv[2],'rb')
  else:
    try: b=io.BytesIO(urllib.request.urlopen(urllib.request.Request(URL,headers={'User-Agent':'parlamento-prova/1.0'}),timeout=300).read())
    except (urllib.error.URLError,OSError) as e: print('Camera non disponibile:',e); sys.exit(3)
  if zipfile.is_zipfile(b):
    z=zipfile.ZipFile(b); return io.TextIOWrapper(z.open(next(n for n in z.namelist() if n.endswith('.rdf'))),encoding='utf-8',errors='replace')
  b.seek(0); return io.TextIOWrapper(b,encoding='utf-8',errors='replace')
P=re.compile(r'^<([^>]+)>\s+<([^>]+)>\s+(.*) \.\s*$'); D={}; n=0
for l in apri():
  m=P.match(l)
  if m: n+=1; D.setdefault(m[1],{}).setdefault(re.split('[/#]',m[2])[-1],[]).append(m[3])
D={k:v for k,v in D.items() if 'identifier' in v}
if len(D)<40000: sys.exit(f'File incompleto o in un formato nuovo: solo {len(D)} atti letti')
R=json.load(open(Q+'regole.json')); N=R['ministeri']; STOP=set(R['argomenti_generici']); LB=json.load(open(Q+'eurovoc_it.json'))
g=lambda v,p:(v.get(p,[''])[0].split('^^')[0]).strip('"')
u=lambda s:html.unescape(re.sub(r'\\u([0-9A-Fa-f]{4})',lambda m:chr(int(m[1],16)),s).replace('\\"','"').replace('\\n',' ').replace('\\t',' '))
dt=lambda s:date(int(s[:4]),int(s[4:6]),int(s[6:8]))
ty=lambda v:next((t.strip('"') for t in v['type'] if t[0]=='"'),'')
KI=lambda t:'i' if 'INTERROG' in t else 'p' if 'INTERPELL' in t else 'm' if 'MOZIONE' in t else 'r' if 'RISOLUZ' in t else 'o' if 'ODG' in t else '?'
GR=(('MOVIMENTO 5','M5S'),('DEMOCRATICO','Pd'),('VERDI','Avs'),('FRATELLI','FdI'),('LEGA','Lega'),('FORZA ITALIA','FI'),('+EUROPA','+Europa'),('AZIONE-POPOLARI','Azione'),('MISTO-AZIONE','Azione'),('AZIONE-RENEW','Azione'),('AZIONE','Az-Iv'),('ITALIA VIVA','Iv'),('NOI MODERATI','Noi moderati'),('AUTONOMIE','Autonomie'),('MISTO','Misto'))
G=lambda x:next((v for k,v in GR if k in x.upper()),'')
nm=lambda s:re.sub(r'[^\W\d_]+',lambda m:m[0].capitalize(),s)
taglia=lambda s,k:s if len(s)<=k else s[:k].rsplit(' ',1)[0]+'…'
def premessa(s):
  p=re.split(r'(?:Premesso|premesso|Per sapere)[^:]{0,60}:\s*',s,maxsplit=1)
  return taglia((p[1] if len(p)>1 else re.sub(r'^.*?seduta n\.\s*\d+\s*','',s)).strip(),170)
OVVIO=re.compile(r"(a conoscenza|al corrente|informat[oaie]|consapevol[ei])\b",re.I)
def richiesta(d):
  """La domanda vera e propria, con le parole dell'atto: ciò che segue l'ultimo 'si chiede di sapere'."""
  d=re.sub(r'\s*\(\d[-/]\d+\)\s*$','',re.sub(r'\s+',' ',d)).strip()
  ms=list(re.finditer(r'\b(?:si )?chied(?:e|ono|esi)(?: (?:di|per|altresì di) sapere| di conoscere)?\s*[:,]?\s*(?=(?:se|quali|quale|quando|come|perché|per quale|per quali|che cosa|cosa|quanti|quante|quanto|in che|in quali|in quale|a quanto|a quali|a che|con quali|con quale|entro|chi|qual|di)\b)',d,re.I))
  if not ms: return ''
  pz=[x.strip(' ,.') for x in re.split(r';\s*',d[ms[-1].end():]) if len(x.strip(' ,.'))>12]
  if not pz: return ''
  utili=[x for x in pz if not(OVVIO.search(x[:90]) and len(x)<190)] or pz
  t=utili[0]
  for x in utili[1:]:
    if len(t)+len(x)>230: break
    t+='; '+x
  t=re.sub(r"\bil Ministro in indirizzo\b",'il ministro',re.sub(r"\bi Ministri in indirizzo\b",'i ministri',t))
  return 'Chiede '+taglia(t,260)
def domanda(d):
  """Richiesta; se rimanda genericamente ai 'fatti esposti' aggiunge l'inizio della premessa."""
  q=richiesta(d)
  if re.search(r'fatti (?:esposti|riportati|descritti|illustrati|narrati|suddetti|citati)|in premessa|quanto (?:esposto|rappresentato|descritto|riportato|illustrato)|caso esposto|situazione (?:descritta|esposta)|vicenda',q): q=taglia(q,170).rstrip('.')+' ¶ '+taglia(premessa(d).rstrip('…'),150)
  return q
def impegno(d):
  d=re.sub(r'\s+',' ',d); ms=list(re.finditer(r'\b[Ii](?:mpegna|MPEGNA)\s+(il [Gg]overno|il GOVERNO|IL GOVERNO|il Consiglio di [Pp]residenza|l.Ufficio di Presidenza)\s*[:,]?\s*',d))
  if not ms: return ''
  t=re.sub(r'^(?:\d\)|[a-z]\)|-)\s*','',d[ms[-1].end():].strip(' :-–')); t=re.split(r'\s*\(?\b[09]\s*/\s*(?:\d|DOC)|\s*\(numerazione',t)[0].strip()
  return ('Vuole impegnare il governo ' if 'gov' in ms[-1][1].lower() else 'Vuole impegnare la presidenza ')+taglia(t,260) if len(t)>25 else ''
nz=lambda s:re.sub(r"['’]",' ',''.join(c for c in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(c)))
REG=[(t['codice'],[re.compile(x) for x in t['regole']]) for t in json.load(open(Q+'temi.json'))]; fr=C.Counter(x for v in D.values() for x in v.get('subject',[]))
def temi(v):
  ls=[LB.get(x.split('/')[-1].strip('>'),'') for x in sorted(v.get('subject',[]),key=lambda x:fr[x])]; s=nz(' ; '.join(ls))
  return [l for l in ls if l and l not in STOP][:5],[a for a,r in REG if any(q.search(s) for q in r)]
A=[];M=C.defaultdict(lambda:{'p':[],'r':[]}); ultimo=''
for s,v in D.items():
  sen=s.endswith('_S'); t=ty(v); k=KI(t); d=g(v,'startDate') or g(v,'date'); e=g(v,'endDate')
  if not re.fullmatch(r'\d{8}',d): continue
  dl=sorted((re.search(r'delegato_(\d+)_(\d+)',x).group(2,1) for x in v.get('rif_delegato',[]))); mm=N.get(dl[-1][1],'Altri') if dl else ''
  a=u(g(v,'creator')); q=re.match(r'(.*?)\s*\((.*)\)\s*$',a); chi,gr=(nm(q[1]),G(q[2])) if q else (nm(a),'')
  risp='risposta' in v; st='r' if risp else 'x' if g(v,'concluso')=='1' else 'o'; ar,te=temi(v); arg='Argomenti: '+', '.join(ar) if ar else ''
  de=u(g(v,'description')); tx=(impegno(de) if k=='o' and de else (k in 'ip' and domanda(de) or premessa(de)) if sen and k!='o' else '') or (arg if k=='o' or not sen else '')
  idn=g(v,'identifier'); ultimo=max(ultimo,d); row=[idn,'S' if sen else 'C',k,mm,chi,gr,st,tx]
  M[d[:6]]['p'].append([d[6:]]+row)
  if risp and re.fullmatch(r'\d{8}',e) and k in 'ip': M[e[:6]]['r'].append([e[6:]]+row+[d]); ultimo=max(ultimo,e)
  if re.search(r'aic4_\d+_19(_S)?$',s) and 'INTERROGAZIONE A RISPOSTA SCRITTA' in ''.join(v['type']): A.append(dict(id=idn,sen=sen,m=mm or 'Altri',d=d,e=e if risp and re.fullmatch(r'\d{8}',e) else '',st=st,riga=[idn.replace('/','-'),'S' if sen else 'C',d,mm or 'Altri',chi,gr,te,tx]))
def stat(X):
  r=[w for w in X if w['st']=='r']; t=[(dt(w['e'])-dt(w['d'])).days for w in r if w['e']]
  return dict(n=len(X),r=len(r),o=sum(w['st']=='o' for w in X),x=sum(w['st']=='x' for w in X),t=round(S.median(t)) if t else None)
# andamento: domande presentate in ogni semestre e risposte arrivate entro 180 giorni (confronto alla pari nel tempo)
fine=dt(ultimo); lim=fine-timedelta(180); sem=lambda d:d[:4]+('-1' if d[4:6]<'07' else '-2')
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
ST['al']=ultimo; ST['base']=len(A)
def scrivi(o,p): os.makedirs(os.path.dirname(OUT+'/'+p) or '.',exist_ok=True); json.dump(o,open(OUT+'/'+p+'.tmp','w'),ensure_ascii=False,separators=(',',':')); os.replace(OUT+'/'+p+'.tmp',OUT+'/'+p)
for m,x in M.items():
  for z in x.values(): z.sort(key=lambda r:(r[0],'ipmro?'.index(r[3]),r[1]))
  scrivi(x,f'g/{m}.json')
scrivi([w['riga'] for w in sorted(A,key=lambda w:w['d']) if w['st']=='o'],'aperte.json'); scrivi(ST,'v/domande.json')
# titoli delle leggi citate negli impegni richiesti
I={}
for r in json.load(open(OUT+'/v/leggi.json'))['r']:
  for a,x in re.findall(r'([CS])\.(\d+)',r[8]): I[a+x]=r[1] or r[0]
use={}
for x in M.values():
  for r in x['p']:
    m=re.match(r'0*(\d+)',r[1].split('/')[1]) if r[3]=='o' and '/' in r[1] else None
    if m and r[2]+m[1] in I: use[r[2]+m[1]]=I[r[2]+m[1]]
use['XXIV,NN.45-46-47-48']="Risoluzioni sulle intese per l'autonomia differenziata delle regioni"; scrivi(use,'v/titoli.json')
print(len(D),'atti,',len(A),'interrogazioni scritte, dati fino al',ultimo)
