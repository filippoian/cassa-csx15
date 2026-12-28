from final import *; from scipy.optimize import linprog
g,D_,yp=G4,D4,YP4; P,Pi,sl,zi,zc=geo(g,D_); hp=g["Hp"]; N=["fondo","spigolo_basso_DX","fianco_DX","spigolo_alto_DX","cielo","spigolo_alto_SX","fianco_SX","spigolo_basso_SX"]; X={}
nb=lambda i:((i-1)%8,(i+1)%8)
for i in range(8): X["Guscio_"+N[i]]=[list(P[i]),list(np.r_[-P[i,:3],-P[i,3]-T])]+sl(0,D_)+[list(P[j]-P[i]) for j in nb(i)]
H=[list(x) for x in Pi]; up=[*Pi[0,:3],Pi[0,3]+hp]; ua=[*Pi[0,:3],Pi[0,3]+hp+TB+.025]; y1=YB+.12
X["Frontale"]=H+[up]+sl(YF,YB); X["Schienale"]=H+sl(D_-T,D_); X["Mensola_reflex"]=H+[up]+lt(Pi,hp+TB)+sl(YB,yp)
X["Assorbente_schienale"]=H+[ua]+sl(D_-T-TA,D_-T)
for i in range(1,8): X["Assorbente_"+N[i]]=[list(Pi[i]),list(np.r_[-Pi[i,:3],-Pi[i,3]-TA]),ua]+sl(y1,D_-T-TA)+[list(Pi[j]-Pi[i]) for j in nb(i)]
tot=0; ab=0; out={}
for k,h in X.items():
    h=np.array(h); nn=np.linalg.norm(h[:,:3],axis=1); r=linprog([0,0,0,-1],A_ub=np.c_[h[:,:3],nn],b_ub=-h[:,3],bounds=[(None,None)]*4)
    if r.status or r.x[3]<.002: print("salto",k); continue
    q=poly(h,r.x[:3]); v=q.volume-(np.pi*.1755**2*T if k=="Frontale" else 0); A=k.startswith("Ass"); tot+=0 if A else v; ab+=v if A else 0
    n=h[0][:3]/np.linalg.norm(h[0][:3]) if k[:3]=="Gus" or (A and "schien" not in k) else P[0,:3] if "Mens" in k else np.array([0,1.,0]); Z=q.points[q.vertices]; o=Z[abs(Z@n-(Z@n).max())<1e-6]; u=np.cross(n,[0,1,0]) if abs(n[1])<.9 else np.array([1.,0,0]); u/=np.linalg.norm(u); w=np.cross(n,u); ang=""
    if k[:3]=="Gus": i=N.index(k[7:]); ang="lama %.1f / %.1f"%tuple(np.degrees(np.arccos(P[i,:3]@P[j,:3]))/2 for j in nb(i))
    s=np.sort((o@u)*1e3); f_=(o@w); wa=[np.ptp((o@u)[abs(f_-t)<1e-4])*1e3 for t in(f_.min(),f_.max())]; print(f"{k:28}{np.ptp(o@u)*1e3:5.0f} x {np.ptp(f_)*1e3:4.0f}  lati {wa[0]:.0f}/{wa[1]:.0f}  {v*1e3:.2f} L {ang}"); out[k]=h.tolist()
print("legno %.1f L %.1f kg | assorbente %.1f L"%(tot*1e3,tot*690,ab*1e3)); sd={k:P[i].tolist() for k,i in(("DX",2),("SX",6))}
json.dump(dict(parts=out,zc=float(zc),D=D_,sides=sd,bottom=P[0].tolist(),zb=float(zi(D_))),open("parts4.json","w"))
