import base64,re
v=open("../gem/ui.html").read(); top=open("ui_top.html").read()
sti=re.search(r"<style>\n(.*?)</style>",v,re.S)[1]; mis=re.search(r'<section class="g2" id="mis">.*?</section>',v,re.S)[0]
js=v[v.index('"use strict";\nconst $='):v.rindex("disegna();")]
def r(a,b,c=1):
    global js; assert js.count(a)==c,(js.count(a),a[:70]); js=js.replace(a,b)
r('[["vol","Volume netto","L",45,110,1]','[["vol","Volume netto","L",55,110,1]')
r('$("gr").append(c)}','$(o.dove||"gr").append(c)}'); r("Math.log(f/25)/Math.log(12)","Math.log(f/25)/Math.log(FM/25)"); r("const X=f=>","const FM=o.fm||300,X=f=>"); r("25*12**(","25*(FM/25)**(")
r("for(const f of TK)sv","for(const f of TK)if(f<=FM)sv"); r("q[0]<=310","q[0]<=FM*1.03"); r("Math.min(300,Math.max(25,f))","Math.min(FM,Math.max(25,f))")
r('  const hl=S("line"','  if(FS<=FM)sv.append(S("line",{x1:X(FS),x2:X(FS),y1:t,y2:H-b,stroke:"var(--t2)","stroke-dasharray":"2 3"}));\n  const hl=S("line"')
r('sv.addEventListener("pointerleave",via)','sv.addEventListener("click",e=>{const q=sv.getBoundingClientRect();freq(Math.min(FM,25*(FM/25)**(((e.clientX-q.left)/q.width*W-l)/(W-l-r))))});sv.addEventListener("pointerleave",via)')
r("const o=calcola(P,FQ,K),s=sintesi(o,P),","storia();const o=calcola(P,FQ,K),s=sintesi(o,P);leggiFreq();if(tabAtt===\"confronta\")confronta(o,s);if(tabAtt===\"stanza\")stanza(o);if(AU.src&&(AU.ver===\"ora\"||AU.ver===\"stanza\")){clearTimeout(AU.t);AU.t=setTimeout(filtroA,200)}const ")
r('$("esito").scrollIntoView({behavior:"smooth",block:"center"})','scheda("esplora");$("esito").scrollIntoView({behavior:"smooth",block:"center"})',2)
r('localStorage.setItem("csx15",JSON.stringify({P,K,MIS}))','localStorage.setItem("csx15",JSON.stringify({P,K,MIS,PIN:PIN.map(({nome,P,K,MIS})=>({nome,P,K,MIS})),ST}))')
r('JSON.stringify({P,K,MIS},null,1)','JSON.stringify({P,K,MIS,PIN:PIN.map(({nome,P,K,MIS})=>({nome,P,K,MIS})),ST},null,1)')
r("MIS=!!(o&&o.MIS)}","MIS=!!(o&&o.MIS);if(o&&Array.isArray(o.PIN)){const b=[];for(const x of o.PIN.slice(0,3))if(/^[ABC]$/.test(x.nome)&&x.P&&Object.keys(BASE).every(k=>isFinite(x.P[k])))b.push({nome:x.nome,P:{...BASE,...x.P},K:x.K>.5&&x.K<2?x.K:1,MIS:!!x.MIS});PIN=b}if(o&&o.ST&&[\"L\",\"W\",\"H\",\"T\"].every(k=>o.ST[k]>0&&o.ST[k]<=15)&&[o.ST.s,o.ST.r].every(a=>Array.isArray(a)&&a.length===2&&a.every(isFinite))){ST={L:o.ST.L,W:o.ST.W,H:o.ST.H,T:o.ST.T,s:[...o.ST.s],r:[...o.ST.r]};dentro()}}")
r("W=520,H=250","W=o.w||520,H=250"); r('if(s.fb<47.5||s.fb>52.5){','if((s.fb<47.5||s.fb>52.5)&&!(s.fb>=44&&s.fb<50&&s.f6<=SR.f6&&dm>-1)){'); r('maximumFractionDigits:d}):"non calcolabile"','maximumFractionDigits:d}).replace("-","−"):"non calcolabile"')
i=js.index('try{const o=JSON.parse(localStorage'); fine=js[i:]; js=js[:i]
b=lambda p:base64.b64encode(open(p,"rb").read()).decode()
dati='const GLB="%s",GLBA="%s",GRI=%s,PRE=%s;'%(b("gemello.glb"),b("altop.glb"),open("griglia.json").read(),open("press.json").read())
h=top.replace("/*STILE1*/",sti).replace("/*MISURE*/",mis)
h+="<script>\n"+open("js/visore.min.js").read().replace("</script","<\\/script")+"\n</script>\n<script>\n"+dati+"\n</script>\n<script>\n"+open("modello.js").read()+"\n"+open("extra.js").read()+"\n</script>\n<script>\n"+js+open("ui_js.js").read()+"\n"+fine+"\nfreq(50);disegna();\n</script></body></html>"
open("gemello.html","w").write(h); print("MB",round(len(h)/1e6,2))
