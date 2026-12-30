import urllib.request as u,re,sys,time
B='https://ons-aws-prod-opendata.s3.amazonaws.com/'
def g(url,n=None,h={}):
    r=u.Request(url,headers={'User-Agent':'mapa-do-sin',**h}); 
    with u.urlopen(r,timeout=60) as f: return f.read(n),dict(f.headers)
out=open('sonda.txt','w')
def p(*a): print(*a); print(*a,file=out)
try:
    x,_=g(B+'?list-type=2&prefix=dataset/&delimiter=/'); ds=re.findall(r'<Prefix>(dataset/[^<]+/)</Prefix>',x.decode()); p(len(ds),ds)
except Exception as e: p('lista',repr(e)); ds=[]
for d in ds:
    if not re.search(r'geracao_usina|balanco_energia_sub|ear_sub|ear_res|ena_sub|carga_energia_di|hidrologicos|intercambio|interrupcao',d): continue
    try:
        x,_=g(B+'?list-type=2&prefix='+d); K=re.findall(r'<Key>([^<]+)</Key><LastModified>([^<]+)</LastModified>.*?<Size>(\d+)</Size>',x.decode()); 
        K=[k for k in K if '2026' in k[0]] or K[-6:]
        p('##',d,len(K))
        for k in K[-10:]: p('  ',k)
        c=[k for k in K if k[0].endswith('.csv')]
        if c:
            t0=time.time(); b,h=g(B+c[-1][0],1500); L=b.decode('utf-8','replace').split('\n'); p('   >',c[-1][0]); [p('   |',l[:420]) for l in L[:3]]
            e,_=g(B+c[-1][0],None,{'Range':'bytes=-400'}); p('   fim|',e.decode('utf-8','replace').split('\n')[-2:][0][:300])
    except Exception as e: p(d,repr(e))
