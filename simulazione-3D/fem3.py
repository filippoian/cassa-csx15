from shape import *; from drv import Drv
import fem as F0
DR=Drv(); TA=.040
def jca(w,sig=4000.,phi=.97):
    r,eta,g,P0,Pr=1.204,1.84e-5,1.4,101325.,.71; L=np.sqrt(8*eta/(sig*phi)); L2=2*L
    rq=r/phi*(1+sig*phi/(1j*w*r)*np.sqrt(1+4j*eta*r*w/(sig*L*phi)**2)); Kq=g*P0/phi/(g-(g-1)/(1+8*eta/(1j*L2**2*Pr*w*r)*np.sqrt(1+1j*r*w*Pr*L2**2/16/eta))); return rq,Kq
HY,HZ,HL,HH,HDP=.201,.052,.1715,.112,.060 # maniglia: centro (y, z sopra asse), foro, profondita' totale
def cup(P,zc,s,d0,d1,e=0.): # parallelepipedo tra profondita' d0 e d1 sotto la faccia esterna del fianco
    n=P[2 if s>0 else 6]; t=np.array([-n[1]*s,n[0]*s,0.]); t=t if t[1]>0 else -t; z=zc+HZ; x=-(n[3]+n[1]*HY)/n[0]; c0=np.array([x,HY,z]); H=[[*n[:3],n[3]+d0],[*(-n[:3]),-n[3]-d1]]
    for v,L in((t,HL),(np.array([0,0,1.]),HH)): H+=[[*v,-(v@c0)-L/2-e],[*(-v),(v@c0)-L/2-e]]
    return H,c0-n[:3]*(d0+d1)/2
cupv=lambda P,zc,s,d0,d1,e=0.:occ_poly(poly(*cup(P,zc,s,d0,d1,e)))
def incup(X,P,zc,d0,d1,e=0.):
    q=np.c_[X,np.ones(len(X))]; return np.any([(q@np.array(cup(P,zc,s,d0,d1,e)[0]).T<1e-6).all(1) for s in(1,-1)],0)
CUPS=True
def setup(g,D_,yp,h,absorb=True):
    P,Pi,sl,zi,zc=geo(g,D_); H=[list(x) for x in Pi]; hp=g["Hp"]; y1=YB+.12; Hs=[[*p[:3],p[3]+(TA if i else 0)] for i,p in enumerate(Pi)]
    ym=(YB+D_-T)/2; up=[*Pi[0,:3],Pi[0,3]+hp+TB+.025]
    def build():
        o=gmsh.model.occ; A=occ_poly(poly(H+sl(YB,D_-T),[g["xo"]*.5,ym,zi(ym)+.2])); bd=[[*(Pi[0,:3]),Pi[0,3]+hp]]+lt(Pi,hp+TB); y=(YB+yp)/2
        tool=driver(0,zc,YB)+([cupv(P,zc,s,.0175,HDP) for s in(1,-1)] if CUPS else [])+[occ_poly(poly(H+bd+sl(YB-.0005,yp),[0,y,zi(y)+(hp+TB/2)/abs(Pi[0,2])]))]
        a=o.cut([A],tool)[0]; y=YF+.009; a=o.fuse(a,[occ_poly(poly(H+lt(Pi,hp)+sl(YF,YB),[0,y,zi(y)+hp/2]))])[0]
        if absorb:
            y2=(y1+D_)/2; q=[0,y2,zi(y2)+.25]; Q=occ_poly(poly(H+[up]+sl(y1,D_-T),q)); C=occ_poly(poly(Hs+[up]+sl(y1-.01,D_-T-TA),q)); C2=o.cut([Q],[C]+([cupv(P,zc,s,.0175,HDP) for s in(1,-1)] if CUPS else []))[0]; o.fragment(a,C2)
    def isp(x):
        X=np.c_[x.T,np.ones(x.shape[1])]@Pi.T; return (x[1]>y1)&(X[:,0]<-hp-TB-.025)&((X[:,1:]>-TA).any(1)|(x[1]>D_-T-TA)) if absorb else 0*x[0]>1
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal",0); gmsh.model.add("a")
    try:
        build(); gmsh.model.occ.synchronize(); 
        for k,v in(("MeshSizeMax",h),("MeshSizeMin",h*.35),("MeshSizeFromCurvature",10)): gmsh.option.setNumber("Mesh."+k,v)
        gmsh.model.mesh.generate(3); t,x,_=gmsh.model.mesh.getNodes(); el=gmsh.model.mesh.getElementsByType(4)[1]
        ix=np.zeros(int(t.max())+1,int); ix[t.astype(int)]=np.arange(len(t)); TT=ix[el.astype(int)].reshape(-1,4); X=x.reshape(-1,3); us=np.unique(TT); m=-np.ones(len(X),int); m[us]=np.arange(len(us)); M=fe.MeshTet(np.ascontiguousarray(X[us].T),np.ascontiguousarray(m[TT].T))
    finally: gmsh.finalize()
    return M,isp(M.p[:,M.t].mean(1)),zc,Pi
def run(g,D_,yp,h=.07,absorb=True,sig=4000.,d=DR,F=FF,snap=SN,full=False,V=2.83):
    m,por,zc,Pi=setup(g,D_,yp,h,absorb); e=fe.ElementTetP2(); A=lambda el:fe.Basis(m,e,intorder=4,elements=el); ib=fe.Basis(m,e,intorder=4)
    k_=fe.BilinearForm(lambda u,v,w:dot(grad(u),grad(v))); m_=fe.BilinearForm(lambda u,v,w:u*v); n=ib.N; ia=np.where(~por)[0]; ip=np.where(por)[0]
    Ka,Ma=fe.asm(k_,A(ia)),fe.asm(m_,A(ia)); Kp,Mp=(fe.asm(k_,A(ip)),fe.asm(m_,A(ip))) if len(ip) else (0*Ka,0*Ma)
    bf=m.boundary_facets(); mid=m.p[:,m.facets[:,bf]].mean(1); mo=Mouth(YF,1); sm,sc=mo(mid),conesel(0,zc,YB)(mid); fb=lambda s:fe.FacetBasis(m,e,facets=bf[s],intorder=4); one=fe.LinearForm(lambda v,w:v)
    Bm=fe.asm(m_,fb(sm)); bm=fe.asm(one,fb(sm)); S=bm.sum(); Bw=fe.asm(m_,fb(~sm&~sc)); wc=fe.asm(fe.LinearForm(lambda v,w:v*w.n[1]),fb(sc)); wc*=d.Sd/abs(wc.sum()); assert wc.sum()<0
    def co(w):
        r1=rho*(1-.004j); Ka_=rho*c*c*(1+.004j); rq,Kq=jca(w,sig); return (1/r1,-w*w/Ka_,1/rq,-w*w/Kq,1j*w/zrad(S,w),1j*w*.0015/(rho*c))
    MM=(Ka,Ma,Kp,Mp,Bm,Bw); X=[]
    for f in snap:
        w=2*np.pi*f; q=co(w); p=splu(sum(a*b for a,b in zip(q,MM)).tocsc()).solve(-1j*w*wc.astype(complex)); X+=[p.real/abs(p).max(),p.imag/abs(p).max()]
    U,s,_=np.linalg.svd(np.array(X).T,full_matrices=False); U=U[:,s>s[0]*1e-9]; r=[U.T@(Z@U) for Z in MM]; g0,b0=U.T@wc,U.T@bm; R=[]; PP=[]
    for f in F:
        w=2*np.pi*f; q=co(w); p=np.linalg.solve(sum(a*b for a,b in zip(q,r)),-1j*w*g0); ZL=-(g0@p); Ze=d.Ze(w); v=V*d.Bl/(Ze*(d.Rms+1j*w*d.Mms+1/(1j*w*d.Cms)+ZL)+d.Bl**2)
        R.append((v,(b0@p)/zrad(S,w)*v)); 
        if full: PP.append(U@p*v)
    R=np.array(R); w=2*np.pi*F; L=lambda Q:20*np.log10(abs(w*rho*Q/2/np.pi)/2e-5); Qc=-R[:,0]*d.Sd; Qp=R[:,1]
    o=dict(tot=L(Qc+Qp),port=L(Qp),cone=L(Qc),x=abs(R[:,0]/w),v=R[:,0],Qp=Qp,S=S,Vair=fe.asm(fe.Functional(lambda w:1.+0*w.x[0]),ib),Vpor=fe.asm(fe.Functional(lambda w:1.+0*w.x[0]),A(ip)) if len(ip) else 0,dof=n)
    if full: o.update(P=np.array(PP),m=m,ib=ib,Pi=Pi,zc=zc)
    return o
def sc2(o,F=FF):
    k=(F>=110)&(F<=750); l=np.log(F[k]); y=o["tot"][k]; y=y-np.polyval(np.polyfit(l,y,2),l); j=(F>=150)&(F<=750); fb=F[(F>42)&(F<66)][o["x"][(F>42)&(F<66)].argmin()]
    return dict(std=float(y.std()),pp=float(np.ptp(y)),port=float((o["port"]-o["cone"])[j].max()),fb=float(fb))
