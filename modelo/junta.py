s=open('/tmp/ac/app_base.js',encoding='utf-8').read()
def t(a,b,k=1):
    global s
    assert s.count(a)==k,(s.count(a),a[:120]); s=s.replace(a,b)
i=s.index('/* ---------- fluxo de potência estimado ---------- */'); fim=s.index('carregar().catch(',0) if False else None
# fim da seção: próximo bloco depois de fichaF
j=s.index('function fichaF(l)',i); k=s.index('${NOTAF()}`}',j)+len('${NOTAF()}`}')
resto=s[k:]; s=s[:i]+open('/tmp/abaf2.js',encoding='utf-8').read().strip()+resto
t("mf:'p'","mf:'v',pu:null,pb:0")
t("D={geo,L:lin,P:usi,E:sub,R:rsv,sis};","D={geo,L:lin,P:usi,E:sub,R:rsv,sis,pega};")
t("function raio(p){","function raio(p){if(p.tipo==='B')return raioB(p);")
t("if(v==='fluxo')return D.fl?achaL(x,y,tol,l=>l.fx):null;","if(v==='fluxo'){if(!D.fl)return null;tenta(visB());return m||achaL(x,y,tol,l=>l.fx)}")
t("function cartao(o){if(S.v==='fluxo'&&o.fx)return","function cartao(o){if(S.v==='fluxo'&&(o.fx||o.tipo==='B'))return")
a=s.index("if(v==='fluxo')h=D.fl?(S.mf==='ang'?"); b=s.index("  if(v==='precos')h=D.pr?`<h3>Valor da água",a); s=s[:a]+"if(v==='fluxo')h=D.fl?legF():'';\n"+s[b:]
t("o?.fx?fichaF(o):pFlu(),topo)","o?.fx||o?.tipo==='B'?fichaF(o):pFlu(),topo)")
t("if(!manter){const o=S.sel;if(o&&v==='blecautes')S.sel=null;","if(S.sel?.tipo==='B'&&v!=='fluxo')S.sel=null;if(!manter){const o=S.sel;if(o&&v==='blecautes')S.sel=null;else if(o?.tipo==='B');")
t("t==='R'?D.Rm.get(i):D.E.find","t==='R'?D.Rm.get(i):t==='B'?D.fl.N[+i]:D.E.find")
t("[data-mf],[data-lt]","[data-mf],[data-pu],[data-pb],[data-lt]")
t("else if(d.mf){S.mf=d.mf;legenda();desenhar();painelAtual()}","else if(d.mf){S.mf=d.mf;if(d.mf==='pv')pedePV();legenda();desenhar();painelAtual()}else if(d.pu){S.pu=d.pu;painelAtual(1)}else if(d.pb){S.pb=+d.pb;painelAtual()}")
t("const l=[...D.P.filter(ok)","const l=[...(S.v==='fluxo'&&D.fl?D.fl.N.filter(n=>n.vivo&&ok(n)).sort((a,b)=>pt(a)-pt(b)||b.kv-a.kv).slice(0,8):[]),...D.P.filter(ok)")
t("const nm={P:o=>","const nm={B:o=>`Barra · ${o.kb} kV · ${o.uf}${o.cod?' · '+o.cod:''}`,P:o=>")
t("esc(o.tipo==='L'?o.n.join(' – '):o.nome)}<small>","esc(o.tipo==='L'?o.n.join(' – '):o.tipo==='B'?nomB(o):o.nome)}<small>")
t("${o.tipo}:${esc(o.tipo==='L'?o.i:","${o.tipo}:${esc(o.tipo==='L'||o.tipo==='B'?o.i:")
t("function tudo(topo){","function tudo(topo){$('#q').placeholder=S.v==='fluxo'?'Buscar barra, linha ou usina':'Buscar linha ou usina';")
open('app.js','w',encoding='utf-8').write(s)
