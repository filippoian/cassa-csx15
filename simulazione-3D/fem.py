"""Aria interna + condotti in 3D (Helmholtz, FEM P2), accoppiata al modello dell'altoparlante."""
import numpy as np, gmsh, sys
from scipy.spatial import HalfspaceIntersection, ConvexHull
from scipy.sparse.linalg import splu
from scipy.special import j1, struve
import skfem as fe
from skfem.helpers import dot, grad
rho,c=1.2,343.
D=dict(Fs=57.,Re=6.2,Qes=.52,Qms=5.8,Vas=.122,Sd=.1007)
ws=2*np.pi*D['Fs']; Cms=D['Vas']/(rho*c*c*D['Sd']**2); Mms=1/(ws**2*Cms); Bl=np.sqrt(ws*Mms*D['Re']/D['Qes']); Rms=ws*Mms/D['Qms']
def poly(H,inside):
    """H: righe [a,b,c,d] con a·x+d<=0 -> guscio convesso"""
    h=HalfspaceIntersection(np.array(H,float),np.array(inside,float)); return ConvexHull(np.unique(np.round(h.intersections,9),axis=0))
def occ_poly(hull):
    o=gmsh.model.occ; P=[o.addPoint(*p) for p in hull.points]; E={}; faces={}
    for s,q in zip(hull.simplices,hull.equations): faces.setdefault(tuple(np.round(q,5)),[]).append(s)
    def line(a,b):
        k=(min(a,b),max(a,b))
        if k not in E: E[k]=o.addLine(P[k[0]],P[k[1]])
        return E[k] if a==k[0] else -E[k]
    S=[]
    for q,ts in faces.items():
        ids=np.unique(np.concatenate(ts)); X=hull.points[ids]; n=np.array(q[:3]); m=X.mean(0)
        u=X[0]-m; u-=n*(u@n); u/=np.linalg.norm(u); v=np.cross(n,u); a=np.arctan2((X-m)@v,(X-m)@u); r=ids[np.argsort(a)]
        S.append(o.addPlaneSurface([o.addCurveLoop([line(r[i],r[(i+1)%len(r)]) for i in range(len(r))])]))
    return (3,o.addVolume([o.addSurfaceLoop(S)]))
def driver(xc,zc,yb):
    o=gmsh.model.occ; e=.0005
    a=[(3,o.addCone(xc,yb-e,zc,0,.07+e,0,.1755,.05)),(3,o.addCylinder(xc,yb+.0695,zc,0,.03,0,.05)),(3,o.addCylinder(xc,yb+.087,zc,0,.045,0,.097)),(3,o.addCylinder(xc,yb+.1315,zc,0,.0305,0,.067))]
    return o.fuse(a[:1],a[1:])[0]
def zrad(S,w):
    a=np.sqrt(S/np.pi); x=2*w/c*a; return rho*c*(1-2*j1(x)/x+1j*2*struve(1,x)/x)
def miki(w,d=.04,s=8000.):
    X=w/2/np.pi/s; Zc=rho*c*(1+.07*X**-.632-1j*.107*X**-.632); k=w/c*(1+.109*X**-.618-1j*.16*X**-.618); return 1/(-1j*Zc/np.tan(k*d))
def mesh(build,h):
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal",0); gmsh.model.add("a")
    try:
        build(); gmsh.model.occ.synchronize(); assert len(gmsh.model.getEntities(3))==1,gmsh.model.getEntities(3)
        gmsh.option.setNumber("Mesh.MeshSizeMax",h); gmsh.option.setNumber("Mesh.MeshSizeMin",h*.35); gmsh.option.setNumber("Mesh.MeshSizeFromCurvature",10); gmsh.model.mesh.generate(3)
        t,x,_=gmsh.model.mesh.getNodes(); el=gmsh.model.mesh.getElementsByType(4)[1]
        ix={int(k):i for i,k in enumerate(t)}; T=np.array([ix[int(k)] for k in el]).reshape(-1,4); X=x.reshape(-1,3)
        us=np.unique(T); m=-np.ones(len(X),int); m[us]=np.arange(len(us)); return fe.MeshTet(X[us].T,m[T].T)
    finally: gmsh.finalize()
def solve(m,mouth,cone,absorb,F,d=.04):
    e=fe.ElementTetP2(); ib=fe.Basis(m,e,intorder=4)
    K=fe.asm(fe.BilinearForm(lambda u,v,w:dot(grad(u),grad(v))),ib); M=fe.asm(fe.BilinearForm(lambda u,v,w:u*v),ib)
    bf=m.boundary_facets(); mid=m.p[:,m.facets[:,bf]].mean(1)
    fb=lambda sel:fe.FacetBasis(m,e,facets=bf[sel],intorder=4)
    mass=fe.BilinearForm(lambda u,v,w:u*v); one=fe.LinearForm(lambda v,w:v)
    sm,sc,sa=mouth(mid),cone(mid),absorb(mid); assert sm.any() and sc.any()
    Bm=fe.asm(mass,fb(sm)); bm=fe.asm(one,fb(sm)); S=bm.sum()
    Ba=fe.asm(mass,fb(sa)) if sa.any() else 0*M; Bw=fe.asm(mass,fb(~sm&~sc))
    wc=fe.asm(fe.LinearForm(lambda v,w:v*w.n[1]),fb(sc)); wc*=D['Sd']/abs(wc.sum()); assert wc.sum()<0
    R=[]
    for f in F:
        w=2*np.pi*f; k=w/c; Zr=zrad(S/mouth.n,w)
        A=K-k*k*(1-.006j)*M+1j*w*rho*(Bm/Zr+Bw*(.002/(rho*c))+(Ba*miki(w,d) if sa.any() else 0*M))
        p=splu(A.tocsc()).solve(-1j*w*rho*wc.astype(complex))
        ZL=-(wc@p); v=2.83*Bl/D['Re']/(Rms+1j*w*Mms+1/(1j*w*Cms)+Bl**2/D['Re']+ZL)
        Qp=(bm@p)/Zr*v; Qc=-v*D['Sd']; g=lambda Q:20*np.log10(abs(w*rho*Q/2/np.pi)/2e-5)
        R.append((g(Qp+Qc),g(Qp),g(Qc),abs(v/w)))
    return np.array(R),dict(S=S,V=fe.asm(fe.Functional(lambda w:1.+0*w.x[0]),ib),dof=K.shape[0])
class Mouth:
    def __init__(s,y,n): s.y,s.n=y,n
    def __call__(s,x): return abs(x[1]-s.y)<1e-6
def conesel(xc,zc,yb):
    def f(x):
        r=np.hypot(x[0]-xc,x[2]-zc); y=x[1]-yb; R=.1755-(.1255/.07)*y
        return (y>1e-5)&(y<.0699)&(abs(r-R)<.012)
    return f
