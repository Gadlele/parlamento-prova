import subprocess,time,gzip,os,urllib.request,urllib.error
B='https://documenti.camera.it/leg19/resoconti/assemblea/html/sed%04d/leg.19.sed%04d.allegato_b.pdf'
os.makedirs('testi',exist_ok=True); vuote=0; n=0; manca=[]
while vuote<12 and n<1200:
    n+=1
    for t in range(3):
        try:
            d=urllib.request.urlopen(urllib.request.Request(B%(n,n),headers={'User-Agent':'parlamento-prova/1.0'}),timeout=90).read(); break
        except urllib.error.HTTPError as e:
            d=None
            if e.code==404: break
            time.sleep(20)
        except Exception: d=None; time.sleep(20)
    if d and d[:4]==b'%PDF':
        open('x.pdf','wb').write(d); subprocess.run(['pdftotext','x.pdf','x.txt'],check=True)
        gzip.open('testi/%04d.txt.gz'%n,'wb').write(open('x.txt','rb').read()); vuote=0
    else: manca.append(n); vuote+=1
    time.sleep(1.5)
print('ultima',n,'mancanti',manca)
