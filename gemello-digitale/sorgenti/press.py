# sezione centrale (x=0) della pressione interna FEM -> griglia compatta
import sys,json,base64; sys.path.insert(0,"../v3"); import numpy as np
from scipy.interpolate import LinearNDInterpolator,NearestNDInterpolator
from drv import *
a=np.load("../v3/ac5.npz"); X=a["X"].T; P=a["P"]; F=a["F"]
zs=lambda y:.1055+.1584*(y-.04)+.006 # piano medio mensola (coordinate cassa)
low=(X[:,2]<zs(X[:,1]))&(X[:,1]<=.2701); up=~low|(abs(X[:,1]-.27)<.002); lo=low|(X[:,1]>.262)&(X[:,2]<zs(X[:,1])+.02)
print("nodi condotto",low.sum(),"cassa",up.sum())
ys=np.linspace(.022,.472,28); zz=np.linspace(0,1,34); zb=lambda y:.1584*y+.0182; zt=lambda y:.610-.025*y-.018
prof=np.array([(17.4,4),(15.5,5),(9.8,12.5),(9.7,17.2),(6.7,17.3),(6.7,20.2)])/100; zc=float(a["zc"])
def spk(y,z): r=abs(z-zc); return y<.202 and r<np.interp(y,prof[:,1],prof[:,0])-.004
G=np.array([[0,y,zb(y)+t*(zt(y)-zb(y))] for y in ys for t in zz]); ip=[]
sel=np.unique([abs(F-q).argmin() for q in np.geomspace(30,800,56)])
def mk(m): return LinearNDInterpolator(X[m],P[sel][:,m].T),NearestNDInterpolator(X[m],P[sel][:,m].T)
U,Un=mk(up); L,Ln=mk(lo); port=(G[:,2]<zs(G[:,1]))&(G[:,1]<.27)
val=np.where(port[:,None],np.where(np.isnan(L(G)),Ln(G),L(G)),np.where(np.isnan(U(G)),Un(G),U(G)))
ok=np.array([(p or y>=.04) and not spk(y,z) for (_,y,z),p in zip(G,port)])
d=Drv(); g=.0
for q in(40.,50.,70.,100.):
    i=abs(F-q).argmin(); w=2*np.pi*F[i]; s=1j*w; Vb,Fb=.0784,50.; Cab=Vb/(rho*c*c); wb=2*np.pi*Fb; Y=s*Cab+1/(s/(wb*wb*Cab))+wb*Cab/12; Zm=d.Rms+s*d.Mms+1/(s*d.Cms)+d.Sd**2/Y; v=2.83*d.Bl/(d.Ze(w)*Zm+d.Bl**2); p=-d.Sd*v/Y; m=X[:,1]>.3
    print(q,"v FEM/lumped",np.round(a["v"][i]/v,2),"p FEM/lumped(fisica)",np.round(P[i][m].mean()/p,2),"Qp",np.round(a["Qp"][i],5))
val=val.T; sc=abs(val[:,ok]).max(1); q=np.stack([val.real,val.imag],-1)/sc[:,None,None]*127; q[:,~ok]=0
json.dump(dict(F=F[sel].tolist(),ny=28,nz=34,sc=(sc).round(3).tolist(),ok="".join("1" if k else "0" for k in ok),d=base64.b64encode(q.round().astype(np.int8).tobytes()).decode()),open("press.json","w")); print("byte",len(open("press.json").read()),ok.sum(),"scala Pa a 2.83V",sc[:3],sc[-3:])
