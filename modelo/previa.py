import base64,os
s=open('app.js',encoding='utf-8').read(); h=open('index.html',encoding='utf-8').read()
b=s.replace('const r=await fetch(`data/${n}.json`,{cache:"no-cache"});if(!r.ok)throw Error(n);const j=await r.json();',"await new Promise(r=>setTimeout(r));const j=JSON.parse(document.getElementById('d-'+n).textContent);"); assert b!=s
b=b.replace("const S={v:'rede'","const S={v:'fluxo'").replace('</script','<\\/script')
dt=''.join(f'<script type="application/json" id="d-{f[:-5]}">'+open('data/'+f,encoding='utf-8').read().replace('<','\\u003c')+'</script>\n' for f in sorted(os.listdir('data')) if f.endswith('.json'))
g=h.replace('url(archivo.woff2)','url(data:font/woff2;base64,'+base64.b64encode(open('archivo.woff2','rb').read()).decode()+')')
mk=lambda x:g.replace('<script src="app.js"></script>',dt+'<script>'+x+'</script>')
open('/home/claude/saida/previa-aba-fluxos.html','w',encoding='utf-8').write(mk(b)); r=b.rstrip(); open('/tmp/teste.html','w',encoding='utf-8').write(mk(r[:-1]+"\nwindow.X=c=>eval(c);\n}\n"))
