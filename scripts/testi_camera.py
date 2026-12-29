"""Cosa chiedono le interrogazioni della Camera, con le parole del testo ufficiale.
Fonte: Allegato B ai resoconti dell'Assemblea (documenti.camera.it), un PDF per seduta. Nessun riassunto automatico: si taglia e basta.
Uso: python testi_camera.py CARTELLA_DATI [CARTELLA_PDF già scaricati, nome 0001.pdf]
Ogni giro legge solo le sedute nuove. Se il sito non risponde esce con codice 3 e resta ciò che c'era."""
import sys,os,re,json,html,glob,time,unicodedata,subprocess,tempfile,urllib.request,urllib.error
D=sys.argv[1]; U='https://documenti.camera.it/leg19/resoconti/assemblea/html/sed%04d/leg.19.sed%04d.allegato_b.pdf'; F=D+'/testi_camera.json'
try: S=json.load(open(F))
except OSError: S={'ultima':0,'riprova':[],'t':{}}
taglia=lambda s,k:s if len(s)<=k else s[:k].rsplit(' ',1)[0].rstrip(' ,;:')+'…'
OVVIO=re.compile(r"(a conoscenza|al corrente|informat[oaie]|consapevol[ei])\b",re.I)
VAGA=re.compile(r'fatti (?:esposti|riportati|descritti|illustrati|narrati|suddetti|citati|di cui)|in premessa|quanto (?:esposto|rappresentato|descritto|riportato|illustrato|sopra)|caso esposto|situazione (?:descritta|esposta)|vicenda')
nz=lambda x:re.sub(r'[^A-Z ]',' ',''.join(c for c in unicodedata.normalize('NFD',x.upper()) if not unicodedata.combining(c)))
TESTATA=re.compile(r'^(Atti Parlamentari|XIX LEGISLATURA.*|Camera dei Deputati|[—–-]? ?\d{0,5} ?[—–-]?|.*ALLEGATO B AI RESOCONTI.*|Atti Parlamentari.*Camera dei Deputati)$')
def leggi(pdf):
  """Testo nell'ordine giusto: pagina per pagina, prima la colonna sinistra poi la destra; un titolo a tutta larghezza chiude le colonne sopra."""
  x=subprocess.run(['pdftotext','-bbox-layout',pdf,'-'],check=True,capture_output=True).stdout.decode('utf-8','replace'); out=[]
  for pg in re.split(r'<page ',x)[1:]:
    mid=float(re.match(r'width="([\d.]+)"',pg)[1])/2; L=[]
    for m in re.finditer(r'<line xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</line>',pg,re.S):
      t=' '.join(html.unescape(w) for w in re.findall(r'<word [^>]*>(.*?)</word>',m[5])).strip()
      if t and not TESTATA.match(t): L.append((float(m[2]),float(m[1]),float(m[3]),t))
    fasce=sorted(l[0] for l in L if l[1]<mid-12 and l[2]>mid+12); f=lambda y:sum(b<=y+1 for b in fasce)
    L.sort(key=lambda l:(f(l[0]),0 if l[1]<mid-12 and l[2]>mid+12 else 1 if l[1]<mid-12 else 2,round(l[0]),l[1])); out+=[l[3] for l in L]
  return re.sub(r'(?:(?<=[a-zàèéìòù])[-\xad]\n(?=[a-zàèéìòù])|(?<=[A-ZÀ-Ý])[-\xad]\n(?=[A-ZÀ-Ý]))','','\n'+'\n'.join(out)+'\n')
def frase(b):
  """b = testo di un atto, dalla fine del precedente al suo numero."""
  imp=list(re.finditer(r'\bimpegna(?:no)?\s+(?:il|la|i)\s+(?:Governo|Presidente del Consiglio[^:]{0,40})\s*[:,]?\s',b))
  if imp:
    q=re.split(r';\s*\n',b[imp[-1].end():]); t=re.sub(r'\s+',' ',re.sub(r'^\s*(?:\d+\)|[a-z]\)|–|-)\s*','',q[0])).strip(' ,.;'); return 'Vuole impegnare il governo '+taglia(t,260) if len(t)>20 else ''
  k=list(re.finditer(r'[–—-]\s*:\s*\n?',b))
  if k: q=b[k[-1].end():]
  else:
    k=list(re.finditer(r'[Pp]er\s+(?:sapere|conoscere)\s*[,:–—-]*\s+(?!premesso)',b))
    if not k: return ''
    q=b[k[-1].end():]
  pz=[re.sub(r'\s+',' ',x).strip(' ,.;') for x in re.split(r';\s*(?:\n|$)|;\s+(?=se |quali |quale |come |quando )',q)]; pz=[x for x in pz if len(x)>12]
  if not pz or len(q)>9000 or not re.search(r"\b(se|qual\w*|quand\w*|come|cosa|chi|quant\w*|perché|dove|motiv\w+|ragion\w+)\b",pz[0][:70]) or re.match(r'[A-ZÀ-Ý]{3}',pz[0]): return ''
  if re.search(r'\* \* \*|\. [—–] (?:Al|Ai)\b',q): return ''
  pz=[re.sub(r"^se\b[^;]{0,90}?(?:a conoscenza|al corrente|informat[oaie]|consapevol[ei])\b[^;]{0,90}?,? e(?:,[^,]{0,50},)?(?: comunque,?| in caso affermativo,?)? (?=(?:se|quali|quale|come|cosa)\b)",'',x) for x in pz]
  utili=[x for x in pz if not(OVVIO.search(x[:110]) and len(x)<200)] or pz; t=utili[0]
  for x in utili[1:]:
    if len(t)+len(x)>230: break
    t+='; '+x
  if not VAGA.search(t): return 'Chiede '+taglia(t,260)
  p=list(re.finditer(r'premesso\s+che\s*:?\s*',b[:k[-1].start()])); p=re.sub(r'\s+',' ',b[p[-1].end():k[-1].start()]).strip() if p else ''
  return 'Chiede '+taglia(t,190 if p else 260).rstrip('.')+(' ¶ '+taglia(p.split(';')[0],170) if p else '')
def seduta(x):
  a=0; r={}
  for m in re.finditer(r'\n\s*\(([1-7]-\d{5})\)',x):
    b=x[a:m.start()]; a=m.end(); f=frase(b) if m[1] not in S['t'] else ''
    h=re.findall(r'\n([^\n]*(?:\n[^\n]*){0,8}?)\.\s*[—–]\s*A[li]\b',b); firme=nz(h[-1])[-150:] if h and m[1][0] in '345' else nz(x[a:a+300]) if m[1][0] in '1267' else ''
    if f: r[m[1]]=[f,re.sub(' +',' ',firme).strip()]
  return r
def prendi(n):
  for t in range(2):
    try: d=urllib.request.urlopen(urllib.request.Request(U%(n,n),headers={'User-Agent':'parlamento-prova/1.0'}),timeout=90).read(); break
    except urllib.error.HTTPError as e:
      if e.code==404: return ''
      if t: raise
    except OSError:
      if t: raise
    time.sleep(15)
  if d[:4]!=b'%PDF': return ''
  with tempfile.TemporaryDirectory() as T:
    open(T+'/a.pdf','wb').write(d); return leggi(T+'/a.pdf')
esito=0; nuove=0
if len(sys.argv)>2:
  L=[(int(os.path.basename(f)[:4]),f) for f in sorted(glob.glob(sys.argv[2]+'/*.pdf'))]
  for n,f in L: S['t'].update(seduta(leggi(f))); S['ultima']=n
  S['riprova']=[]; nuove=len(L)
else:
  try:
    fine=time.time()+900
    for n in list(S['riprova']): # sedute recenti il cui allegato non c'era ancora
      x=prendi(n); time.sleep(1.5)
      if x: S['t'].update(seduta(x)); S['riprova'].remove(n); nuove+=1
    n=S['ultima']; vuote=0
    while vuote<6 and time.time()<fine:
      n+=1; x=prendi(n); time.sleep(1.5)
      if x: S['riprova']+=range(S['ultima']+1,n); S['t'].update(seduta(x)); S['ultima']=n; vuote=0; nuove+=1
      else: vuote+=1
    S['riprova']=[k for k in S['riprova'] if k>S['ultima']-15]
  except (urllib.error.URLError,OSError,subprocess.CalledProcessError) as e: print('Testi della Camera non disponibili:',e); esito=3
def scrivi(o,p): json.dump(o,open(p+'.tmp','w'),ensure_ascii=False,separators=(',',':')); os.replace(p+'.tmp',p)
if nuove: scrivi(S,F)
scarti=set()
def applica(p,righe,i,j):
  try: X=json.load(open(p))
  except OSError: return
  c=0
  for r in righe(X):
    t=S['t'].get(r[i].replace('/','-')) if r[i+1]=='C' else None
    if not t: continue
    if not any(w in t[1].split() for w in nz(r[i+4 if i else 4]).split() if len(w)>2): scarti.add(r[i]); continue # la firma non corrisponde: meglio niente che la domanda di un altro
    t=t[0]
    if t and r[j]!=t and not(t.startswith('Chiede') and r[i+2] in('m','r')): r[j]=t; c+=1
  if c: scrivi(X,p)
applica(D+'/aperte.json',lambda X:X,0,7)
for p in glob.glob(D+'/g/*.json'): applica(p,lambda X:X['p']+X['r'],1,8)
print('Testi Camera:',len(S['t']),'atti, ultima seduta',S['ultima'],'lette ora',nuove,'- firma diversa, scartati',len(scarti),sorted(scarti)[:8]); sys.exit(esito)
