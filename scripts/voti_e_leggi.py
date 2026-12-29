# Voti, leggi ed eletti, dalla raccolta aperta Bussola Parlamentare. Uso: python voti_e_leggi.py CARTELLA_DATI
import json,glob,re,html,os,sys,subprocess,tempfile,collections as C
OUT=sys.argv[1]; os.makedirs(OUT+'/v',exist_ok=True)
B=os.environ.get('BV') or tempfile.mkdtemp()+'/bv'
if not os.path.isdir(B): subprocess.run(['git','clone','-q','--depth','1','-b','dati','https://github.com/riccardolucifora07-web/bussola-parlamentare',B],check=True)
J=lambda p:json.load(open(B+'/'+p)); S=lambda o,p:json.dump(o,open(OUT+'/v/'+p,'w'),ensure_ascii=False,separators=(',',':'))
cl=lambda s:re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',s or ''))).strip()
cut=lambda s,n:s if len(s)<n else s[:n].rsplit(' ',1)[0]+'…'
at={k:cl(v) for k,v in J('camera/atti.json').items()}; X=J('leggi.json'); le=X['leggi']
for l in le:
  for f in l['fasi']:
    m=re.match(r'C\.(\d+)',f['f'])
    if m: at.setdefault(m[1],cl(l['tb'] or l['t']))
def tit(s):
  s=cl(s); s=re.sub(r'\s*\((?:[A-Z]\.?C?\.?\s*)?\d+[^()]*\)\s*$','',s); s=re.sub(r'\s*\((?:approvat|già approvat)[^()]*\)','',s,flags=re.I)
  m=re.search(r':?\s*["“«](.+)["”»]\s*$',s); return cut(m[1] if m else s,230)
def ob(s):
  s=cl(s)
  for a,b in((r'\bSUBEM\b','Subemendamento'),(r'\bART(?:\.|ICOLO)? AGG\.?','Articolo aggiuntivo'),(r'\bEM\b\.?','Emendamento'),(r'\bARTICOLO\b','Articolo'),(r'\bODG\b','Ordine del giorno'),(r'\bMOZ\b','Mozione'),(r'\bRIS\b','Risoluzione'),(r'\bVOTO FINALE\b','voto finale'),(r'\bRIF\b','(riformulato)'),(r'\bPREM\b','premessa'),(r'\bDISP\b','dispositivo')): s=re.sub(a,b,s)
  return cut(s,230)
I=C.defaultdict(list);NM=C.defaultdict(dict);mem={};ult={};n=fid=0
for r,c in(('camera','C'),('senato','S')):
  m=J(r+'/membri.json')['membri']; assert [x['i'] for x in m]==list(range(len(m)))
  gs=J(r+'/gruppi.json')['gruppi']; mem[c]={'g':{x['id']:x['breve'] for x in gs},'m':[[x['cognome']+' '+x['nome'],x['adesioni']] for x in m]}
  ix=J(r+'/indice.json'); q=ix['campi'].index('atto'); atto={x[0]:str(x[q] or '') for x in ix['righe']}
  for f in sorted(glob.glob(f'{B}/{r}/votazioni/*.json')):
    cur=(None,'','')
    for v in sorted(json.load(open(f))['votazioni'],key=lambda v:(v['d'],int(re.sub(r'\D','',v['s'].split('_')[-1])),v['n'])):
      if v['c']=='numero_legale': continue
      t=tit(v['t']); num=''; h=re.search(r'\b(?:DDL|PDL|TU)\s*(\d+)',v['o'])
      if c=='C':
        k=re.search(r'\((\d+)[^()]*\)\s*$',cl(v['t']))
        if h: cur=(v['s'],tit(at.get(h[1],'')),h[1])
        elif t: cur=(v['s'],t,k[1] if k else '')
        if cur[0]==v['s'] and (h or t or re.match(r'(SUB)?EM\b|ART',v['o'])): t=t or cur[1]; num=cur[2]
      else: num=(re.match(r'\d+',atto.get(v['id'],'')) or [''])[0]
      n+=1; fid+=v['c']=='fiducia'; ult[c]=max(ult.get(c,''),v['d']); k=v['d'][:4]+'q'+str((int(v['d'][5:7])+2)//3)
      I[k].append([v['d'].replace('-',''),c,v['id'],v['n'],t,ob(v['o']),v['c'],1 if 'S' in v['f'] else 0,v['e'],*v['tot'][2:5],c+num if num else '']); NM[k][v['id']]=v['v']
for k in I: S(I[k],k+'.json'); S(NM[k],k+'-nomi.json')
S(mem,'membri.json')
S({'temi':X['temi'],'stadi':X['stadi'],'r':[[cut(cl(l['t']),260),cl(l['tb']),l['ini'][:1],cl(l['chi']),l['st'],cl(l['s']),l['ds'],l['legge'],' → '.join(f['f'] for f in l['fasi'][:5]),l['fasi'][-1]['u'] if l['fasi'] else '',l['temi']] for l in sorted(le,key=lambda l:l['ds'] or '',reverse=True)]},'leggi.json')
vt={v[12] for k in I for v in I[k] if v[12]}; pe={}
for l in le:
  fs=[re.match(r'([CS])\.(\d+)',f['f']) for f in l['fasi']]; fs=[m[1]+m[2] for m in fs if m]
  for x in sorted(set(fs)&vt): pe[x]=[l['st'],''.join(y[0] for y in fs),cut(cl(l['tb'] or l['t']),160),cl(l['s'])]
# proposte assorbite: si mostra il percorso della legge con lo stesso titolo breve che le contiene
tb=C.defaultdict(list)
for l in le:
  if l['tb'] and l['st'] in('legge','approvato'): tb[cl(l['tb'])].append(l)
for l in le:
  z=tb.get(cl(l['tb']),[]) if l['st']=='chiuso' and 'assorbit' in l['s'] and l['tb'] else []
  if len(z)==1:
    for f in l['fasi']:
      m=re.match(r'([CS])\.(\d+)',f['f'])
      if m and m[1]+m[2] in vt: pe[m[1]+m[2]]=[z[0]['st'],''.join(y['f'][0] for y in z[0]['fasi']),cut(cl(l['tb']),160),cl(z[0]['s'])]
S(pe,'percorso.json')
P=[]
for r,c in(('camera','C'),('senato','S')):
  b=mem[c]['g']
  for y in J(r+'/membri.json')['membri']:
    s=y['st']; ad=y['adesioni']; P.append([y['cognome'],y['nome'],c,b.get(ad[-1][0],'') if ad else '',int(bool(y['mandati']) and y['mandati'][-1][1] is None),s['tot'],s['pres'],s['mis'],s['ass'],s['cmp'],s['dis'],y['i'],len({a[0] for a in ad})])
P.sort(key=lambda p:(p[0],p[1])); S(P,'persone.json')
L=lambda i,ok=0:sum(l['ini']==i and (not ok or l['st']=='legge') for l in le)
st=dict(leggi=sum(l['st']=='legge' for l in le),gov=L('Governo',1),govt=L('Governo'),par=L('Parlamentare',1),part=L('Parlamentare'),dl=sum(l['st']=='legge' and 'decreto-legge' in l['nat'] for l in le),voti=n,fid=fid,votiC=ult['C'],votiS=ult['S'],leggiAl=X['aggiornato'][:10])
S(st,'stato.json'); print(st)
fin=[v for v in I[max(I)] if v[6]=='finale'][-12:]
print('ultimi voti finali:',[(v[0],v[12],v[4][:80]) for v in fin])
# scadenze dei decreti-legge ancora da convertire: 60 giorni dalla data del decreto (la pubblicazione può slittare di poco)
import datetime as DT
ME=dict(zip('gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre'.split(),range(1,13))); sc={}
for l in le:
  m=re.search(r'decreto-legge (\d+)°? (\w+) (\d{4}), n\. (\d+)',cl(l['t']))
  if m and m[2] in ME and l['st'] not in('legge','chiuso'):
    d=DT.date(int(m[3]),ME[m[2]],int(m[1]))+DT.timedelta(60)
    if d>=DT.date.today(): sc[m[4]+'/'+m[3]]={'data':d.isoformat(),'ramo':'CS','tipo':'scadenza','dove':'Camera e Senato','cosa':f"Termine per convertire in legge il decreto-legge {m[4]}/{m[3]}"+(' ('+cl(l['tb']).split(' - ',1)[-1]+')' if l['tb'] else '')+'. Data calcolata: può spostarsi di uno o due giorni'}
S(sorted(sc.values(),key=lambda x:x['data']),'scadenze.json')
S(J('meta.json'),'fonte.json')
