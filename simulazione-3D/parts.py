from fin3 import *
yp=float(sys.argv[1]); P,Pi,sl,zi,zc=geo(g,D_); hp=g["Hp"]; N=["fondo","spigolo_basso_DX","fianco_DX","spigolo_alto_DX","cielo","spigolo_alto_SX","fianco_SX","spigolo_basso_SX"]
X={}
for i in range(8): X["Guscio_"+N[i]]=[list(P[i]),list(np.r_[-P[i,:3],-P[i,3]-T])]+sl(0,D_)+[list(P[j]-P[i]) for j in((i-1)%8,(i+1)%8)]
H=[list(x) for x in Pi]; up=[*Pi[0,:3],Pi[0,3]+hp]
X["Frontale"]=H+[up]+sl(YF,YB); X["Schienale"]=H+sl(D_-T,D_); X["Mensola_reflex"]=H+[up]+lt(Pi,hp+TB)+sl(YB,yp)
from scipy.optimize import linprog
tot=0; out={}
for k,h in X.items():
    h=np.array(h); nn=np.linalg.norm(h[:,:3],axis=1); r=linprog([0,0,0,-1],A_ub=np.c_[h[:,:3],nn],b_ub=-h[:,3],bounds=[(None,None)]*4); q=poly(h,r.x[:3]); v=q.volume
    if k=="Frontale": v-=np.pi*.1755**2*T
    tot+=v; n=np.array(h[0][:3]) if k.startswith("Gus") else np.array([0,1,0]) if k!="Mensola_reflex" else P[0,:3]
    Z=q.points[q.vertices]; o=Z[abs(Z@n-(Z@n).max())<1e-6]; u=np.cross(n,[0,1,0]) if abs(n[1])<.9 else np.array([1.,0,0]); u/=np.linalg.norm(u); w=np.cross(n,u)
    a=np.ptp(o@u)*1e3; b=np.ptp(o@w)*1e3; ang=""
    if k.startswith("Gus"): i=N.index(k[7:]); ang="mezzo angolo giunti %.1f / %.1f"%tuple(np.degrees(np.arccos(P[i,:3]@P[j,:3]))/2 for j in((i-1)%8,(i+1)%8))
    print(f"{k:26} faccia esterna {a:4.0f} x {b:4.0f} mm  {v*1e3:5.2f} L {ang}"); out[k]=h.tolist()
print("legno L",tot*1e3,"kg",tot*680,"zc",zc,"assi:",zc-0)
json.dump(dict(parts=out,zc=float(zc),D=D_,yp=yp),open("parts.json","w"))
