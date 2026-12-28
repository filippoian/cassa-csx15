import numpy as np
rho,c=1.204,343.4
class Drv: # insieme coerente: Fs,Re,Mms,Bl,Qms,Xmax da scheda; Sd da foto; Le da altoparlante equivalente
    def __init__(s,Fs=57.,Re=6.2,Mms=.087,Bl=18.,Qms=5.8,Sd=.0876,Le=.95e-3,Xmax=3.5e-3):
        s.__dict__.update({k:v for k,v in locals().items() if k!='s'}); w=2*np.pi*Fs; s.Cms=1/(w*w*Mms); s.Rms=w*Mms/Qms; s.Vas=rho*c*c*Sd**2*s.Cms; s.Qes=w*Mms*Re/Bl**2; s.Qts=s.Qes*Qms/(s.Qes+Qms)
        s.eta=112.1+10*np.log10(4*np.pi**2/c**3*Fs**3*s.Vas/s.Qes); s.sens=s.eta+10*np.log10(8/Re)
    def Ze(s,w): return s.Re+1/(1/(1j*w*s.Le)+1/(12.*(w/6283)**.5)) # semi-induttanza semplificata
def box(d,f,Vb,Fb,V=2.83,S=.022,QL=12.,K=1.2,H=1.,iters=25,Tc=0.):
    """V efficace (scalare o vettore); perdita turbolenta nel condotto; Tc: aumento temperatura bobina"""
    w=2*np.pi*f; s=1j*w; Cab=Vb/(rho*c*c); wb=2*np.pi*Fb; Map=1/(wb*wb*Cab); Ze=d.Ze(w)+d.Re*.0039*Tc; up=0*f
    for _ in range(iters):
        R=.5*rho*K*up*.85/S; Zp=s*Map+R; Y=s*Cab+1/Zp+wb*Cab/QL; Zab=1/Y; Zm=d.Rms+s*d.Mms+1/(s*d.Cms)+d.Sd**2*Zab
        v=V*H*d.Bl/(Ze*Zm+d.Bl**2); P=d.Sd*v*Zab; Up=P/Zp; up=.5*up+.5*abs(Up)*2**.5/S
    Q=d.Sd*v-Up-P*wb*Cab/QL; I=V*H/(Ze+d.Bl**2/Zm)
    return dict(spl=20*np.log10(abs(rho*s*Q/2/np.pi)/2e-5+1e-9),x=abs(v/s)*2**.5,u=up,Z=abs(Ze+d.Bl**2/Zm),I=abs(I),P=abs(I)**2*(d.Re*(1+.0039*Tc)))
def maxspl(d,f,Vb,Fb,S=.022,Vmax=56.6,**k):
    Vv=np.full(len(f),Vmax)
    for _ in range(12):
        r=box(d,f,Vb,Fb,V=Vv,S=S,**k); Vv=np.minimum(Vmax,Vv*np.minimum(1.5,(d.Xmax/r['x'])))
    return r['spl'],Vv,r['u']
