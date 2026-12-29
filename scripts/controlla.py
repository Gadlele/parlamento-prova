import json,sys,random,gzip,glob,re
D=sys.argv[1]; a=json.load(open(D+'/aperte.json')); c=[x for x in a if x[1]=='C']; ok=[x for x in c if x[7].startswith('Chiede')]
no=[x for x in c if not x[7].startswith('Chiede')]
print('APERTE CAMERA',len(c),'con domanda',len(ok),'con caso',sum('¶' in x[7] for x in ok))
random.seed(4)
for x in random.sample(ok,45): print('OK',x[0],x[7])
import collections; print('SENZA per anno',collections.Counter(x[2][:4] for x in no))
S=random.sample(no,min(12,len(no))); T={f:gzip.open(f,'rt').read() for f in glob.glob(sys.argv[2]+'/*')}
for x in S:
  k='('+x[0]+')'; h=[(f[-11:-7],t.find('\n'+k)) for f,t in T.items() if k in t]; print('NO',x[0],x[2],h[:3])
  for f,p in h[:1]:
    t=T[sys.argv[2]+'/'+f+'.txt.gz']; p=t.find(k); print('   ',re.sub(r'\s+',' ',t[max(0,p-700):p+15]))
