import json,sys,random,gzip,glob,re
D=sys.argv[1]; a=json.load(open(D+'/aperte.json')); c=[x for x in a if x[1]=='C']; ok=[x for x in c if x[7].startswith('Chiede')]
no=[x for x in c if not x[7].startswith('Chiede')]
print('APERTE CAMERA',len(c),'con domanda',len(ok),'con caso',sum('¶' in x[7] for x in ok))
random.seed(4)
for x in random.sample(ok,45): print('OK',x[0],x[7])
import collections; print('SENZA per anno',collections.Counter(x[2][:4] for x in no))
S=random.sample(no,min(12,len(no))); T=0
t=json.load(open(D+'/testi_camera.json'))['t']
for x in S: print('NO',x[0],x[2],x[4],t.get(x[0]))
g=[r for f in glob.glob(D+'/g/*.json') for r in json.load(open(f))['p'] if r[2]=='C' and r[3]!='o']
print('APERTE tutti gli atti Camera non odg',len(g),'con testo',sum(r[8].startswith(('Chiede','Vuole')) for r in g)); print('NO tipi',collections.Counter(r[3] for r in g if not r[8].startswith(('Chiede','Vuole'))))
for r in random.sample([r for r in g if r[3] in 'mr' and r[8].startswith('Vuole')],5): print('OK',r[1],r[8])

print('APERTE residui',sum(bool(re.search(r'— \d|\d —|- —',x[7])) for x in ok))
