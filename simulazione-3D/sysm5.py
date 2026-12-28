from bem25 import *; from drv import *; from scipy.optimize import least_squares
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
a=np.load("ac5.npz"); B=np.vstack([np.load(f"b5_{j}.npy") for j in range(4)]); B=B[B[:,0].real.argsort()]; fb=B[:,0].real; n=(B.shape[1]-1)//2; F=np.unique(np.r_[FF[FF>=40],np.arange(800,1201,10.)])
# sorgenti FEM estese oltre 800 Hz: solo cono, massa controllata
d=Drv(); w=2*np.pi*F; vi=lambda y:np.interp(F,a["F"],y.real)+1j*np.interp(F,a["F"],y.imag); v=vi(a["v"]); Qp=vi(a["Qp"]); hi=F>800
if hi.any(): v8=a["v"][-1]; g=lambda q:d.Bl/(d.Ze(q)*(d.Rms+1j*q*d.Mms+1/(1j*q*d.Cms))+d.Bl**2); v[hi]=v8*g(w[hi])/g(2*np.pi*800.); Qp[hi]=0
ph=1.
def T(k): y=B[:,k]*ph/fb; return (np.interp(F,fb,y.real)+1j*np.interp(F,fb,y.imag))*F
P=np.array([-v*d.Sd*T(1+i)+Qp*T(1+n+i) for i in range(n)])
L=20*np.log10(abs(P)/2e-5); LW=10*np.log10(np.mean(10**(L/10),0)) # finestra d'ascolto: 0,15,30 orizz. e 15 sopra
s=1j*w
def hp(f0): x=s/2/np.pi/f0; return x**4/((x*x+.7654*x+1)*(x*x+1.8478*x+1))
def pq(f0,g,Q): A=10**(g/40); x=s/2/np.pi/f0; return (x*x+x*A/Q+1)/(x*x+x/A/Q+1)
db=lambda z:20*np.log10(abs(z)); k=(F>=55)&(F<=1000); Lw=np.gradient(np.log(F))
def eq(p): return pq(p[0],p[1],p[2])*pq(p[3],p[4],p[5])*pq(p[6],p[7],p[8])
H0=hp(42.); q=least_squares(lambda p:((LW+db(H0*eq(p))-p[9])*np.sqrt(Lw))[k],[58,3,1.,300,-3,.8,420,-2,2,98],bounds=([50,0,.5,130,-6,.4,350,-5,1.,85],[80,6,2.,340,0,2.5,600,3,5.,105])).x
q=np.r_[round(q[0]),round(q[1]*2)/2,round(q[2],1),round(q[3]/5)*5,round(q[4]*2)/2,round(q[5],1),round(q[6]/5)*5,round(q[7]*2)/2,round(q[8],1),q[9]]; E=H0*eq(q); Y=LW+db(E)
r=(Y-q[9])[k]; y=Y-q[9]; print("EQ",q.round(2),"scarto 55-1000: %.1f/%+.1f dB"%(r.min(),r.max()),"F-3",F[y>-3][0],"F-6",F[y>-6][0],"livello medio a 2.83V con EQ",round(q[9],1))
x=abs(v/w)*2**.5*abs(E)/2.83 # m per V al filtro
for Va in(17.,24.,32.):
    lx=d.Xmax/x; VV=np.minimum(lx,Va/abs(E)); k2=(F>=50)&(F<=1000); Vf=VV[k2].min(); print("amp %d Vrms: livello uniforme max %.1f dB a 1 m (limite a %d Hz, %s)"%(Va,q[9]+20*np.log10(Vf/2.83),F[k2][VV[k2].argmin()],"escursione" if lx[k2][VV[k2].argmin()]<Va/abs(E[k2][VV[k2].argmin()]) else "tensione"),"sopra 100Hz: %.1f"%(q[9]+20*np.log10(VV[(F>=100)&(F<=1000)].min()/2.83)))
fd=np.geomspace(30,300,200); Vv=32.*1; rr=box(d,fd,.0784,50.,V=32.,S=.0303); print("aria nel condotto a 32 V: %.1f m/s"%rr['u'].max(),"limite uscita woofer (V) per Xmax con passa-alto:",round((d.Xmax/(abs(v/w)*2**.5*abs(H0)/2.83))[F>=45].min(),1),"a",F[F>=45][(d.Xmax/(abs(v/w)*2**.5*abs(H0)/2.83))[F>=45].argmin()])
for tc in(50,100): u=box(d,fd,.0784,50.,Tc=tc); o=box(d,fd,.0784,50.); print("bobina +%d K: compressione %.1f dB"%(tc,(o['spl']-u['spl'])[(fd>90)].mean()))
fig,ax=plt.subplots(1,2,figsize=(13,4.8)); A=ax[0]; A.semilogx(F,LW,color="#777",lw=1.5,label="senza equalizzazione"); A.semilogx(F,Y,color="#d9541e",lw=2.3,label="con filtri DSP"); A.legend(frameon=False,loc="lower right"); A.set_title("Risposta in ascolto (media, riportata a 1 m)"); A.set_ylabel("dB (2,83 V)")
A=ax[1]; [A.semilogx(F,l+db(E),color="#bbb",lw=.7) for l in L]; A.semilogx(F,Y,color="#d9541e",lw=2.3,label="media"); A.set_title("Le 18 posizioni d'ascolto, con filtri"); A.legend(frameon=False,loc="lower right"); A.set_ylim(80,108)
for A in ax: A.set_xlim(40,1200); A.set_xticks([50,100,200,400,800]); A.set_xticklabels([50,100,200,400,800]); A.minorticks_off(); A.grid(alpha=.3); A.set_xlabel("Hz")
ax[0].set_ylim(80,108); fig.tight_layout(); fig.savefig("sys5.png",dpi=85); np.savez("sys5.npz",F=F,LW=LW,Y=Y,q=q,L=L,E=db(E))
