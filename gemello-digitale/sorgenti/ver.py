import subprocess,json,sys,os; js=open("modello.js").read()+r'''
const casi=[[{},1],[{vol:60,mens:200},1],[{Fs:63,Bl:16.5,Mms:92,vol:85,mens:260,tc:60},1]];
const R=casi.map(([m])=>{const p={...BASE,...m},F=griglia(30,300,40),d=driver(p),Vb=p.vol*VEQ,Fb=accordo(p.vol,p.mens);return{p,Vb,Fb,F,q:F.map(f=>punto(d,f,Vb,Fb,28,p.tc)),mx:F.map(f=>massimo(d,f,Vb,Fb,28,p.tc).spl-corr(f))}});
const b=sintesi(calcola(BASE),BASE); 
// misura simulata in aria libera
const dd=driver(BASE),aria=m=>{const e={...dd,Mms:dd.Mms+m/1000};return griglia(15,400,500).map(f=>{const w=2*Math.PI*f;return[f,abs(add(Ze(e,w),div([e.Bl**2,0],[e.Rms,w*e.Mms-1/(w*e.Cms)])))]})};
const A=ariaLibera(aria(0),6.2),B=ariaLibera(aria(40),6.2),T=daImpedenza({Re:6.2,...A,M:40,FsM:B.Fs});
const box=calcola(BASE,griglia(15,300,400)),mr=minimoReflex(box.F.map((f,i)=>[f,box.Z[i]]));
const t0=Date.now();for(let i=0;i<5;i++)sintesi(calcola(BASE),BASE);
console.log(JSON.stringify({R,b,A,T,mr,ms:(Date.now()-t0)/5,mens:[mensPer(73,50),mensPer(73,47)],fb:[160,200,233,263,304].map(m=>accordo(73,m))}))'''
open("t.js","w").write(js); o=json.loads(subprocess.check_output(["node","t.js"]))
sys.path.insert(0,"../v3"); from drv import *
for r in o["R"]:
    p=r["p"]; d=Drv(Fs=p["Fs"],Re=p["Re"],Mms=p["Mms"]/1e3,Bl=p["Bl"],Qms=p["Qms"],Sd=p["Sd"]/1e4,Le=p["Le"]/1e3); f=np.array(r["F"]); y=box(d,f,r["Vb"],r["Fb"],V=28.,S=.0303,Tc=p["tc"]); m=maxspl(d,f,r["Vb"],r["Fb"],S=.0303,Vmax=28.,Tc=p["tc"])[0]; g=lambda k:np.array([q[k] for q in r["q"]])
    print("Fb %.1f  scarto max: spl %.4f dB, corsa %.3f%%, aria %.3f%%, Z %.4f%%, livello max %.3f dB"%(r["Fb"],abs(g("spl")-y["spl"]).max(),100*abs(g("x")/y["x"]-1).max(),100*abs(g("u")/y["u"]-1).max(),100*abs(g("Z")/y["Z"]-1).max(),abs(np.array(r["mx"])-m).max()))
for k in("b","A","T","mr","ms","mens","fb"): print(k,o[k])
