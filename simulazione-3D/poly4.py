from final import *; from scipy.optimize import linprog
J=json.load(open("parts4.json")); R={}
for k,h in J["parts"].items():
    h=np.array(h); nn=np.linalg.norm(h[:,:3],axis=1); r=linprog([0,0,0,-1],A_ub=np.c_[h[:,:3],nn],b_ub=-h[:,3],bounds=[(None,None)]*4); q=poly(h,r.x[:3]); Z=q.points[q.vertices]
    n=h[0][:3]/nn[0] if k[:3]=="Gus" or (k[:3]=="Ass" and "schien" not in k) else np.array(J["bottom"][:3]) if k[:4]=="Mens" else np.array([0,1.,0]) if k!="Frontale" else np.array([0,-1.,0]); n=n/np.linalg.norm(n)
    u=np.array([1.,0,0]) if abs(n[1])>.9 or abs(n[0])<.1 else np.cross(n,[0,1,0]); u=u-(u@n)*n; u/=np.linalg.norm(u); w=np.cross(n,u); w=w if (w[1]>0 if abs(n[1])<.9 else w[2]>0) else -w
    o={}
    for nm,s in(("fuori",1),("dentro",-1)):
        t=(Z@n*s).max(); F=Z[abs(Z@n*s-t)<1e-5]; X=np.c_[F@u,F@w]*1e3; c0=X.mean(0); X=X[np.argsort(np.arctan2(*(X-c0).T[::-1]))]; o[nm]=X
    m=np.vstack(list(o.values())).min(0); R[k]={a:(b-m).round(1).tolist() for a,b in o.items()}
    if k=="Frontale": cc=np.array([0,YF,J["zc"]]); R[k]["cerchio"]=(np.array([cc@u,cc@w])*1e3-m).round(1).tolist()
    if k=="Schienale": cc=np.array([0,D4,J["zb"]+.11]); R[k]["cerchio"]=(np.array([cc@u,cc@w])*1e3-m).round(1).tolist()
    if "fianco_DX" in k:
        a=np.array(J["sides"]["DX"]); a=a/np.linalg.norm(a[:3]); y,z=.20,J["zc"]+.05; x=(-a[3]-a[1]*y-a[2]*z)/a[0]; w3,t=None,np.cross(np.cross(a[:3],[0,1,0]),a[:3]); t/=np.linalg.norm(t); t=t if t[1]>0 else -t
        R[k]["maniglia"]=[(np.array([p@u,p@w])*1e3-m).round(1).tolist() for p in(np.array([x,y,z])+t*e for e in(-.075,.075))]
    print(k,{a:b for a,b in R[k].items()})
json.dump(R,open("poly4.json","w"))
P,Pi,sl,zi,zc=geo(G4,D4); th=np.radians(-9); rot=lambda y,z:((y*np.cos(th)-z*np.sin(th))*1e3,(y*np.sin(th)+z*np.cos(th))*1e3)
print("sezione",[tuple(np.round(rot(y,z),1)) for y,z in((0,0),(0,.61),(D4,TILT*D4+.52),(D4,TILT*D4))],"zc",zc,"TILT",TILT,"zi0",zi(YF),zi(YB),zi(D4))
