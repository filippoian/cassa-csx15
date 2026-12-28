# stanza: confronto con sorgenti immagine (metodo indipendente); FIR; JS contro Python
import subprocess,json,numpy as np
js=open("modello.js").read()+open("extra.js").read()+'''
const R={L:5,W:4,H:2.7,T:.5},F=griglia(30,200,60),s=[.6,1.0,.25],r=[3.6,2,1.2];
const h=fir(f=>f<300?(f/300)**2:1,48000),mis=[40,60,100,200,1000,8000].map(f=>{let x=0,y=0;h.forEach((v,i)=>{x+=v*Math.cos(2*Math.PI*f*i/48000);y+=v*Math.sin(2*Math.PI*f*i/48000)});return[f,Math.hypot(x,y),f<300?(f/300)**2:1]});
console.log(JSON.stringify({F,G:guadagno(R,modi(R,900),s,r,F),G2:guadagno(R,modi(R),s,r,F),mis}))'''
open("t2.js","w").write(js); o=json.loads(subprocess.check_output(["node","t2.js"])); F=np.array(o["F"]); G=np.array(o["G"]); G2=np.array(o["G2"])
L=np.array([5,4,2.7]); s=np.array([.6,1.,.25]); r=np.array([3.6,2.,1.2]); c=343.4; T=.5; n=[np.arange(-int(c*.9/2/l)-1,int(c*.9/2/l)+2) for l in L]
P=np.zeros(len(F),complex)
ax=[np.concatenate([2*n[i]*L[i]+q*s[i]-r[i] for q in(1,-1)]) for i in range(3)]
dyz=(ax[1][:,None]**2+ax[2][None]**2).ravel()
for x in ax[0]:
    d=np.sqrt(x*x+dyz); d=d[d<c*.9]; a=np.exp(-6.91*d/c/T)/d
    for i,f in enumerate(F): P[i]+=(a*np.exp(-2j*np.pi*f/c*d)).sum()
Gi=20*np.log10(abs(P)/2) # rif: stessa sorgente a 1 m con pavimento = 2 volte il campo libero
print("modi vs immagini: scarto medio %.2f dB, rms %.2f, max %.1f"%((G-Gi).mean(),(G-Gi).std(),abs(G-Gi).max())); print("modi fino a 420 contro 900 Hz: rms %.2f"%((G2-G).std())); print("FIR",[(f,round(a,4),round(b,4)) for f,a,b in o["mis"]])
