from final5 import *; import time
a=np.load("ac5.npz"); zc=float(a["zc"]); P,Pi,sl,zi,_=geo(G4,D4)
def surf(h):
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal",0); gmsh.model.add("b"); o=gmsh.model.occ; c0=[0,.2,.3]
    A=occ_poly(poly([list(x) for x in P]+sl(0,D4),c0)); B=occ_poly(poly([list(x) for x in Pi]+sl(-.01,YF),[0,.005,.3])); s=o.cut([A],[B,cupv(P,zc,1,-.01,HDP)])[0]; X=o.addBox(-1,-1,-1,1,3,3); o.cut(s,[(3,X)])
    # impronta di cono e bocca sul frontale
    o.synchronize(); d=[(2,o.addDisk(0,YF,zc,.167,.167,zAxis=[0,1,0])),(2,o.addDisk(0,YF,zc,.091,.091,zAxis=[0,1,0]))]; o.synchronize(); o.fragment(gmsh.model.getEntities(3),d); o.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax",h); gmsh.option.setNumber("Mesh.MeshSizeMin",h*.5); gmsh.model.mesh.generate(2); V=[]
    vol=gmsh.model.getEntities(3)[0]; F=[t for _,t in gmsh.model.getBoundary([vol],oriented=False)]
    tg,x,_=gmsh.model.mesh.getNodes(); ix=np.zeros(int(tg.max())+1,int); ix[tg.astype(int)]=np.arange(len(tg)); X=x.reshape(-1,3)
    for f in F: e=gmsh.model.mesh.getElementsByType(2,f)[1]; V.append(ix[e.astype(int)].reshape(-1,3))
    gmsh.finalize(); return X[np.vstack(V)]
def prep(h):
    t=surf(h); C=t.mean(1); keep=(C[:,0]>1e-6)&(abs(np.c_[C,np.ones(len(C))]@P[0])>1e-6); t=t[keep]; C=t.mean(1); n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); A=np.linalg.norm(n,axis=1)/2; n/=2*A[:,None]
    ins=(((np.c_[C+n*1e-4,np.ones(len(C))]@P.T)<0).all(1))&(C[:,1]+n[:,1]*1e-4>0)&(C[:,1]+n[:,1]*1e-4<D4)&~(((np.c_[C+n*1e-4,np.ones(len(C))]@Pi.T)<0).all(1)&(C[:,1]+n[:,1]*1e-4<YF))&~incup(C+n*1e-4,P,zc,-.01,HDP); n[ins]*=-1; return t,C,n,A
ng=P[0,:3]; dg=P[0,3]
def mirr(X): return X-2*((X@ng)+dg)[:,None]*ng
def field(t,n,A,w,obs,near=None):
    """matrici G e dG/dn integrate su elementi, con immagini rispetto a piano di simmetria e pavimento"""
    k=w/c; b=np.array([[1/6,1/6,2/3],[1/6,2/3,1/6],[2/3,1/6,1/6]]); G=0;H=0
    for sx in(1,-1):
        for g in(0,1):
            tt=t*np.array([sx,1,1]); nn=n*np.array([sx,1,1])
            if g: tt=mirr(tt.reshape(-1,3)).reshape(tt.shape); nn=nn-2*(nn@ng)[:,None]*ng
            for q in b:
                d=np.einsum("k,ikj->ij",q,tt)[None]-obs[:,None]; r=np.sqrt((d*d).sum(2)); self_=(r<1e-9); r=np.where(self_,1,r); e=np.exp(-1j*k*r)/(4*np.pi*r)*A/3; G=G+e; H=H+e*(-1j*k-1/r)*((d*nn[None]).sum(2)/r)
    return G,H
def selfG(t,A,w):
    C=t.mean(1); s=0
    for i in range(3):
        a,b=t[:,i]-C,t[:,(i+1)%3]-C; e=b-a; L=np.linalg.norm(e,axis=1); u=e/L[:,None]; hh=np.linalg.norm(np.cross(a,u),axis=1); s=s+hh*(np.arcsinh((b*u).sum(1)/hh)-np.arcsinh((a*u).sum(1)/hh))
    return s/(4*np.pi)-1j*w/c*A/(4*np.pi)
def solveb(t,C,n,A,w,vn,obs):
    N=len(C); r=np.random.default_rng(1); I=np.c_[r.uniform(.02,.12,20),r.uniform(.06,.4,20),r.uniform(.15,.5,20)]; O=np.r_[C,I]; G,H=field(t,n,A,w,O); i=np.arange(N)
    # auto-elemento: togli la quadratura propria e metti l'integrale analitico
    k=w/c; b=np.array([[1/6,1/6,2/3],[1/6,2/3,1/6],[2/3,1/6,1/6]]); g=0
    for q in b: rr=np.linalg.norm(np.einsum("k,ikj->ij",q,t)-C,axis=1); g=g+np.exp(-1j*k*rr)/(4*np.pi*rr)*A/3
    G[i,i]+=selfG(t,A,w)-g; M=-H; M[i,i]+=.5; dp=-1j*w*rho*vn; rhs=-(G@dp); p=np.linalg.lstsq(M,rhs,rcond=None)[0] if N<300 else np.linalg.solve(M.conj().T@M,M.conj().T@rhs)
    Go,Ho=field(t,n,A,w,obs); return Ho@p-Go@dp
def obs_pts(R=2.):
    O=[];L=[]
    for h in(0,15,30,45,60,90): th=np.radians(h); O.append([R*np.sin(th),-R*np.cos(th),zc]); L.append(f"o{h}")
    for h in(-10,15,30): th=np.radians(h); O.append([0,-R*np.cos(th),zc+R*np.sin(th)]); L.append(f"v{h}")
    return np.array(O)+[0,YF,0],L
if __name__=="__main__":
    j,nj=int(sys.argv[1]),int(sys.argv[2]); h=float(sys.argv[3]); t,C,n,A=prep(h)
    F=np.array([40,60,80,100,130,160,200,240,280,320,360,400,440,480,520,560,600,650,700,750,800,900,1000,1100,1200,1350,1500.])[j::nj]
    rr=np.hypot(C[:,0],C[:,2]-zc); bf=abs(C[:,1]-YF)<1e-6; cone=bf&(rr<.167)&(rr>.091); d0=np.c_[C,np.ones(len(C))]@Pi[0]; mo=bf&(d0>-G4["Hp"]); 
    if j==0: print("N",len(C),"cono",2*A[cone].sum(),"bocca",2*A[mo].sum(),"flusso chiusura",(n*A[:,None]).sum(0))
    O,L=obs_pts(); out=[]
    for f in F:
        w=2*np.pi*f; vn=np.zeros(len(C),complex); vn[cone]=1/(2*A[cone].sum()); y1=solveb(t,C,n,A,w,vn,O); vn=np.zeros(len(C),complex); vn[mo]=1/(2*A[mo].sum()); y2=solveb(t,C,n,A,w,vn,O); out.append([f,y1,y2])
    np.save(f"bem{h}_{j}.npy",np.array([np.r_[o[0],o[1],o[2]] for o in out]))
