import sys; sys.path.insert(0,"..")
from sim import *
r=np.random.default_rng(0); N=600; o=[]
for _ in range(N):
    n=lambda s:1+r.normal()*s
    Fs=57*n(.07); Vas=.122*n(.12); Qes=.52*n(.08); d=dict(BASE,Fs=Fs,Vas=Vas,Qes=Qes,Sd=r.uniform(.086,.1007)); Vb=.065*n(.015); Fb=50*n(.025)
    s=sim(Vb,Fb,d,Le=.001); q=sim(Vb,Fb,d,V=32,hp=45,Le=.001); k=(f>45)&(f<200); o.append((fx(s,3)[0],fx(s,6)[0],s['spl'][abs(f-50).argmin()]-s['spl'][abs(f-200).argmin()],q['x'][k].max()))
o=np.array(o); 
for n,c in zip(("F3","F6","50Hz rispetto a 200Hz dB","escursione a 32V mm (senza EQ)"),o.T): print(n,"5%%/50%%/95%%: %.1f %.1f %.1f"%tuple(np.percentile(c,[5,50,95])))
