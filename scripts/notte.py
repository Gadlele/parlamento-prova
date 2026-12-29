"""Giro automatico: aggiorna i dati, li controlla e scrive com'è andata. Uso: python notte.py CARTELLA_DATI
Se una fonte non risponde restano i dati di prima. Esce con errore (e GitHub manda una mail) solo quando serve guardarci."""
import sys,os,json,shutil,subprocess,tempfile,datetime as DT
D=sys.argv[1]; Q=os.path.dirname(os.path.abspath(__file__)); ora=DT.datetime.now(DT.timezone.utc); oggi=ora.date().isoformat(); guai=[]; note=[]
def leggi(p,d=None):
  try: return json.load(open(D+'/'+p))
  except (OSError,ValueError): return d
def giro(s,T): r=subprocess.run([sys.executable,'-I',f'{Q}/{s}',T],capture_output=True,text=True,timeout=1500); print(r.stdout[-1500:],r.stderr[-1500:]); return r.returncode
def copia(T):
  for c,_,ff in os.walk(T):
    for f in ff:
      json.load(open(c+'/'+f)); b=D+'/'+os.path.relpath(c,T); os.makedirs(b,exist_ok=True); shutil.copy(c+'/'+f,b)
# voti, leggi, eletti
prima=leggi('v/stato.json',{}); T=tempfile.mkdtemp()
try:
  if giro('voti_e_leggi.py',T): guai.append('Voti e leggi: il programma si è fermato')
  else:
    n=json.load(open(T+'/v/stato.json'))
    if n['voti']<prima.get('voti',0) or n['leggi']<prima.get('leggi',0): guai.append('Voti e leggi: i totali sono scesi, dati nuovi scartati')
    else: copia(T)
except Exception as e: guai.append(f'Voti e leggi: {type(e).__name__}')
# interrogazioni: un solo tentativo al giorno sul file ufficiale
sal=leggi('salute.json',{}); prov=sal.get('interrogazioni_provato')
if prov!=oggi:
  T=tempfile.mkdtemp(); os.makedirs(T+'/v'); shutil.copy(D+'/v/leggi.json',T+'/v/'); prov=oggi
  try:
    c=giro('interrogazioni.py',T)
    if c==3: note.append('Interrogazioni: il servizio dati della Camera non è disponibile')
    elif c: guai.append('Interrogazioni: file ricevuto ma non leggibile')
    elif sum(json.load(open(T+'/v/domande.json'))['tutte'][k] for k in('n',))<leggi('v/domande.json').get('base',0): guai.append('Interrogazioni: totali scesi, dati nuovi scartati')
    else: copia(T)
  except Exception as e: guai.append(f'Interrogazioni: {type(e).__name__}')
else: note+=[x for x in sal.get('note',[]) if x.startswith('Interrogazioni')]
# testi delle interrogazioni della Camera, dai resoconti ufficiali
try:
  c=giro('testi_camera.py',D)
  if c==3: note.append('Testi della Camera: resoconti non raggiungibili, si riprova al prossimo giro')
  elif c: guai.append('Testi della Camera: il programma si è fermato')
except Exception as e: guai.append(f'Testi della Camera: {type(e).__name__}')
try:
  if giro('riepilogo.py',D): guai.append('Riepilogo: il programma si è fermato')
except Exception as e: guai.append(f'Riepilogo: {type(e).__name__}')
# controlli di freschezza
F=leggi('v/fonte.json',{}); s=leggi('v/stato.json',{}); al=leggi('v/domande.json',{}).get('al',''); al=al and f'{al[:4]}-{al[4:6]}-{al[6:]}'; PR=leggi('prossimi.json',{}).get('fino',{})
gg=lambda d:(ora.date()-DT.date.fromisoformat(d[:10])).days if d else 999
if gg(F.get('aggiornato',''))>4: guai.append('La raccolta di voti e leggi è ferma da più di 4 giorni')
RIAPRE='2027-02-01' # la Camera ha annunciato la riapertura entro il 25 gennaio 2027
if F.get('rami',{}).get('camera',{}).get('errore'):
  note.append('Voti: il servizio dati della Camera non è disponibile')
  if oggi>=RIAPRE: guai.append('Voti della Camera ancora fermi')
if oggi>=RIAPRE and gg(al)>14: guai.append('Interrogazioni ferme da più di due settimane')
for k,n in(('C','della Camera'),('S','del Senato')):
  if k in PR and gg(PR[k])>-5: note.append(f'Calendario {n}: finito o quasi, va aggiunto quello nuovo')
reg=[r for r in sal.get('registro',[]) if r[0]!=oggi]; vecchi=[r for r in sal.get('registro',[]) if r[0]==oggi]
reg.append([oggi,int(not guai),'; '.join(guai)])
json.dump({'giro':ora.isoformat(timespec='minutes'),'votiCamera':s.get('votiC'),'votiSenato':s.get('votiS'),'leggi':s.get('leggiAl'),'interrogazioni':al,'interrogazioni_provato':prov,'resoconti':leggi('testi_camera.json',{}).get('al',''),'calendario':PR,'guai':guai,'note':sorted(set(note)),'registro':reg[-120:]},open(D+'/salute.json','w'),ensure_ascii=False,indent=1)
print('GUAI:',guai,'NOTE:',note); sys.exit(1 if guai else 0)
