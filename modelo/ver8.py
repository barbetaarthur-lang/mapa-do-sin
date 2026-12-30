import asyncio
from playwright.async_api import async_playwright
U='http://localhost:8105/'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); er=[]
    async def abre(n,h='fluxo',**k):
      c=await b.new_context(**k); pg=await c.new_page(); pg.on('pageerror',lambda e:er.append(str(e)[:300])); await pg.goto(U+'?'+n+'#'+h); await pg.wait_for_function("window.X&&X('!!(D&&D.ok&&D.B&&D.pr&&D.fl)')",timeout=30000); await pg.wait_for_timeout(600); return pg
    pg=await abre('a',viewport={'width':1360,'height':900}); X=lambda c:pg.evaluate("c=>X(c)",c)
    print((await pg.inner_text('#tcab')).replace('\n',' '))
    await pg.screenshot(path='/tmp/a1.png'); print((await pg.inner_text('#pan'))[:900].replace('\n',' | '))
    for i,n in((2,'Ângulo'),(3,'Linhas'),(4,'Curva PV')):
      await pg.click(f'.seg >> text="{n}"'); await pg.wait_for_timeout(900 if i<4 else 1500); await pg.screenshot(path=f'/tmp/a{i}.png'); print(n,(await pg.inner_text('#pan'))[:700].replace('\n',' | '))
    await X("seleciona(D.fl.N.find(n=>n.n==='Xingu'&&n.kv===500))"); await pg.wait_for_timeout(1000); await pg.screenshot(path='/tmp/a5.png'); print('XINGU',(await pg.inner_text('#pan'))[:1500].replace('\n',' | '))
    await pg.evaluate("document.querySelector('#pan').scrollTop=520"); await pg.wait_for_timeout(200); await pg.screenshot(path='/tmp/a6.png',clip={'x':968,'y':64,'width':392,'height':836})
    if await X("!!D.pv.barra[D.fl.N.find(n=>n.n==='Xingu'&&n.kv===500).i]"):
      await pg.evaluate("document.querySelector('#pan').scrollTop=0"); await pg.click('text="Carga só nesta barra"'); await pg.wait_for_timeout(300); await pg.screenshot(path='/tmp/a7.png',clip={'x':968,'y':64,'width':392,'height':836})
    await X("seleciona(D.L.find(l=>l.n.join().includes('Serra da Mesa')&&l.n.join().includes('Gurupi')))"); await pg.wait_for_timeout(1000); await pg.screenshot(path='/tmp/a8.png')
    await pg.fill('#q','xingu'); await pg.wait_for_timeout(200); print('BUSCA',(await pg.inner_text('#res')).replace('\n',' | ')[:500]); await pg.fill('#q','')
    print('ruins:',await X("(()=>{let k=[];const v=()=>{const m=(pan.innerHTML+$('#tcab').innerText).match(/.{30}(NaN|undefined|Infinity|null).{20}/);if(m)k.push(S.mf+S.fh+(S.sel?.tipo??'')+(S.sel?.i??'')+m[0])};S.sel=null;for(const m of ['v','ang','p','pv'])for(let h=0;h<24;h++){S.mf=m;S.fh=h;tempo();painelAtual();v()}S.fh=19;for(const o of [...D.L.filter(l=>l.fx),...D.fl.N.filter(n=>n.vivo)]){S.sel=o;painelAtual();v();if(/NaN|undefined/.test(cartaoF(o)))k.push('c'+o.i)}S.pb=1;for(const o of D.fl.N.filter(n=>n.vivo)){S.sel=o;painelAtual();v()}S.pb=0;S.sel=null;S.mf='v';tudo(1);return k.length+' '+k.slice(0,6).join(' ## ')})()"))
    print('soma nas barras:',await X("(()=>{let r=[];for(const n of D.fl.N.filter(n=>n.vivo&&vB(n)!=null)){const h=19;let s=0;for(const l of n.L)s+=l.fx.a===n.i?l.fx.p[h]:l.fx.d[h]-l.fx.p[h];r.push([Math.abs(D.fl.P[h][n.i]-s),n.n+n.kv])}r.sort((a,b)=>b[0]-a[0]);return r.filter(x=>x[0]>5).length+' '+r.slice(0,8).map(x=>x[1]+':'+Math.round(x[0])).join(', ')})()"))
    for v in('rede','geracao','reservatorios','cascatas','precos','historico','blecautes','fluxo'):
      await pg.click(f'nav button[data-v={v}]'); await pg.wait_for_timeout(300); print(v,[w for w in('undefined','NaN') if w in await pg.inner_text('body')],end=' ')
    await X("seleciona(D.fl.N[10])"); await pg.click('nav button[data-v=rede]'); await pg.wait_for_timeout(300); await pg.click('nav button[data-v=fluxo]')
    m=await abre('m',viewport={'width':390,'height':760},is_mobile=True,has_touch=True,device_scale_factor=2,color_scheme='dark'); await m.screenshot(path='/tmp/b1.png'); await m.tap('text="Curva PV"'); await m.wait_for_timeout(1200); await m.screenshot(path='/tmp/b2.png'); await m.evaluate("document.querySelector('#pan').scrollTop=260"); await m.wait_for_timeout(200); await m.screenshot(path='/tmp/b3.png'); print('\nlargura',await m.evaluate("document.querySelector('#pan').scrollWidth-document.querySelector('#pan').clientWidth"))
    print('erros',er); await b.close()
asyncio.run(main())
